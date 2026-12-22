"""Rebuild all nodes from the game. Check every move, with an optional live re-probe."""
import argparse
import csv
import json
from pathlib import Path
import ssl
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import chess.pgn

HERE = Path(__file__).resolve().parent
FLIP = {"loss": "win", "draw": "draw", "win": "loss"}
FORKS = {
    107: ["Qd5 g6 b4 Qxb4", "Qd5 g6 b4 g7 b3"],
    115: ["Qf5 Qg1+"],
    123: ["d3 g8=Q d2 Qgg1+", "Qc6+ Ke7"],
}


def positions():
    with (HERE / "game.pgn").open() as source:
        game = chess.pgn.read_game(source)
    assert not game.errors and game.end().ply() == 123 and game.headers["Result"] == "1-0"
    nodes = {}
    for pos in game.mainline():
        ply = pos.ply()
        if ply < 100:
            continue
        nodes[str(ply)] = (pos.board(), pos.next().san() if pos.next() else "")
        for line in FORKS.get(ply, []):
            board, key = pos.board(), f"v{ply}"
            for san in line.split():
                board.push_san(san)
                key += "-" + san
                nodes[key] = (board.copy(), "")
    return nodes


def live(board):
    import certifi
    url = "https://tablebase.lichess.ovh/standard?" + urlencode({"fen": board.fen()})
    req = Request(url, headers={"User-Agent": "ChessFiles/1.0 (published game verification)"})
    with urlopen(req, timeout=40, context=ssl.create_default_context(cafile=certifi.where())) as resp:
        data = json.load(resp)
    time.sleep(1.2)
    return dict(fen=board.fen(), category=data["category"], precise_dtz=data["precise_dtz"],
                moves={m["uci"]: [m["san"], m["category"], m["precise_dtz"]] for m in data["moves"]})


def analyze(refresh=False):
    tables = json.loads((HERE / "probes.json").read_text())
    nodes = positions()
    assert tables.keys() == nodes.keys()
    summary, details, results = [], [], {}
    for key, (board, played) in nodes.items():
        row = tables[key]
        assert board.is_valid() and board.fen() == row["fen"]
        if refresh:
            print("Checking", key, flush=True)
            assert live(board) == row, key
        assert set(row["moves"]) == {m.uci() for m in board.legal_moves}
        by_san = {}
        for uci, (san, next_result, distance) in sorted(row["moves"].items()):
            assert san == board.san(chess.Move.from_uci(uci))
            # Lichess evaluates each child from the next player's side.
            by_san[san] = FLIP[next_result]
            details.append([key, uci, san, int(san == played), FLIP[next_result], distance])
        buckets = {k: sorted(move for move, value in by_san.items() if value == k) for k in FLIP}
        best = next(k for k in ("win", "draw", "loss") if buckets[k])
        assert best == row["category"]
        results[key] = by_san
        summary.append([key, board.fullmove_number, "White" if board.turn else "Black", best,
                        played, by_san[played] if played else "", len(by_san), len(buckets["win"]),
                        len(buckets["draw"]), " ".join(buckets["win"]), " ".join(buckets["draw"]),
                        row["precise_dtz"], board.fen()])

    def solutions(node, result="draw"):
        return {m for m, v in results[str(node)].items() if v == result}

    assert solutions(105) == {"Ka1"}
    assert len(results["107"]) == 22 and solutions(107) == {"Qd3", "Qd5"}
    assert results["107"]["b4"] == "loss" and results["108"]["g6"] == "draw"
    assert solutions("v107-Qd5-g6") == {"b4"}
    assert solutions("v107-Qd5-g6-b4-Qxb4") == {"Qe5+"}
    for k, n, move in [(108, 24, "Qxb4"), (110, 5, "Kg7"), (112, 29, "Qd4+"), (114, 28, "g6")]:
        assert len(results[str(k)]) == n and solutions(k, "win") == {move}
    assert len(results["115"]) == 24 and set(results["115"].values()) == {"loss"}
    for k, dtz in [("116", 7), ("v115-Qf5", 65)]:
        assert tables[k]["precise_dtz"] == dtz and tables[k]["category"] == "win"
    for k in range(100, 124):
        assert tables[str(k)]["category"] == ("draw" if k < 108 else "loss" if k % 2 else "win")
    assert all(tables[k]["category"] == ("win" if b.turn else "loss")
               for k, (b, _) in nodes.items() if k.startswith("v123"))
    return summary, details


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="compare the included snapshot with Lichess")
    options = parser.parse_args()
    summary, details = analyze(options.live)
    for name, fields, rows in [
        ("positions", "node move side best played played_result legal wins draws winning_moves drawing_moves precise_dtz fen", summary),
        ("choices", "node uci san played mover_result child_precise_dtz", details),
    ]:
        with (HERE / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(fields.split())
            writer.writerows(rows)
    print(f"Verified {len(summary)} nodes and {len(details)} choices.")
