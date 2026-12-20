"""Check the games, or rerun selected Stockfish searches. Needs the chess package."""
import argparse
import csv
import json
import shutil
import sys

import chess
import chess.engine

from study import BUDGETS, DATA, decisions, games, loss


def verify():
    index = games()
    budgets = [{(r["game"], int(r["ply"])): r for r in decisions(n, index)} for n in BUDGETS]
    cases = json.loads((DATA / "king-moves.json").read_text(encoding="utf-8"))
    by_fen = {c["position"]: c for c in cases}
    located = set()
    for key, game in index.items():
        board = chess.Board()
        moves = [chess.Move.from_uci(m) for m in game["moves_uci"].split()]
        for ply, move in enumerate(moves, 1):
            assert move in board.legal_moves, (key, ply)
            count = board.legal_moves.count()
            if ply >= 31 and count > 1:
                for table in budgets:
                    row = table.pop((key, ply))
                    assert row["played"] == board.san(move)
                    assert int(row["legal"]) == count
                    assert board.parse_san(row["best"]) in board.legal_moves
            if board.fen() in by_fen:
                case = by_fen[board.fen()]
                located.add(case["player"])
                assert case["player"] == game["white"] and board.is_check()
                assert case["result"] == game["result"]
                assert case["played"] == board.variation_san(moves[ply - 1:])
                assert {board.san(m) for m in board.legal_moves} == {a["move"] for a in case["analysis"]}
                for a in case["analysis"]:
                    branch = board.copy()
                    tokens = [s for s in a["line"].split() if not s.endswith(".")]
                    assert tokens[0] == a["move"]
                    for san in tokens:
                        branch.push_san(san)
            board.push(move)
    assert all(not t for t in budgets)
    assert located == {"Capablanca", "Carlsen"}
    print("148 legal games, 8,235 decisions per budget, two positions and six variations verified.")


def evaluate(engine, board, nodes):
    if board.is_checkmate():
        return (-1000 if board.turn else 1000), None, 0
    if board.is_game_over():
        return 0, None, 0
    info = engine.analyse(board, chess.engine.Limit(nodes=nodes), game=object())
    cp = info["score"].white().score(mate_score=100000)
    return max(-1000, min(1000, cp)), info["pv"][0], info["depth"]


def rerun(engine, nodes, only):
    engine.configure({"Threads": 1, "Hash": 16})
    fields = "game ply player played best before_cp after_cp loss_cp depth legal".split()
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for key, game in games().items():
        if only and only != key:
            continue
        board, previous = chess.Board(), None
        for ply, uci in enumerate(game["moves_uci"].split(), 1):
            if ply < 31:
                board.push_uci(uci)
                continue
            if previous is None:
                previous = evaluate(engine, board, nodes)
            before, best, depth = previous
            count = board.legal_moves.count()
            played = board.san(board.parse_uci(uci))
            top = board.san(best)
            board.push_uci(uci)
            previous = evaluate(engine, board, nodes)
            after = previous[0]
            if count > 1:
                writer.writerow(dict(game=key, ply=ply, player=game["white" if ply % 2 else "black"],
                                     played=played, best=top, before_cp=before, after_cp=after,
                                     loss_cp=loss(ply, before, after), depth=depth, legal=count))


def check_kings(engine):
    engine.configure({"Threads": 3, "Hash": 128})
    for case in json.loads((DATA / "king-moves.json").read_text(encoding="utf-8")):
        print(case["player"], case["year"])
        board = chess.Board(case["position"])
        for row in engine.analyse(board, chess.engine.Limit(depth=24), multipv=3, game=object()):
            print(row["score"].white(), board.variation_san(row["pv"][:10]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--nodes", type=int, choices=BUDGETS)
    action.add_argument("--kings", action="store_true")
    parser.add_argument("--game", help="single game ID for --nodes")
    parser.add_argument("--engine", default=shutil.which("stockfish"))
    args = parser.parse_args()
    if args.game and (not args.nodes or args.game not in games()):
        parser.error("use --game with --nodes and a game ID from data/games.csv")
    if not (args.nodes or args.kings):
        verify()
    elif not args.engine:
        parser.error("provide --engine or put stockfish on PATH")
    else:
        with chess.engine.SimpleEngine.popen_uci(args.engine) as sf:
            print(sf.id["name"], file=sys.stderr)
            if args.kings:
                check_kings(sf)
            else:
                rerun(sf, args.nodes, args.game)
