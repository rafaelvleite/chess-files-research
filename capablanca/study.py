"""Rebuild the published tables with Python 3.10+ and its standard library."""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parent / "data"
BUDGETS = (80000, 20000)
EVENTS = {"havana1921": 14, "newyork1927": 60, "buenosaires1927": 34,
          "chennai2013": 10, "oslo2026": 30}


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def games():
    items = read("games.csv")
    by_game = {row["game"]: row for row in items}
    assert len(items) == len(by_game) == 148
    assert Counter(g["event"] for g in items) == EVENTS
    for g in items:
        assert len(g["moves_uci"].split()) == int(g["plies"])
    return by_game


def loss(ply, before, after):
    """White moves at odd plies. The input scores are from White's point of view."""
    return max(0, before - after if ply % 2 else after - before)


def decisions(n, index):
    rows = read(f"decisions-{n}.csv")
    seen = set()
    for row in rows:
        game = index[row["game"]]
        ply = int(row["ply"])
        assert 31 <= ply <= int(game["plies"]) and int(row["legal"]) > 1
        assert row["player"] == game["white" if ply % 2 else "black"]
        before, after = int(row["before_cp"]), int(row["after_cp"])
        assert max(abs(before), abs(after)) <= 1000
        assert int(row["loss_cp"]) == loss(ply, before, after)
        seen.add((row["game"], ply))
    assert len(rows) == len(seen) == 8235
    assert {g for g, _ in seen} == set(index)
    return rows


def summarize(n, index, rows):
    by_player = defaultdict(list)
    for row in rows:
        event = index[row["game"]]["event"]
        by_player[event, row["player"]].append(row)
    for (event, player), group in sorted(by_player.items()):
        windows = [
            ("16+", group),
            ("16-35", [r for r in group if int(r["ply"]) <= 70]),
            ("within_200cp", [r for r in group if abs(int(r["before_cp"])) <= 200]),
        ]
        for window, subset in windows:
            by_game = defaultdict(list)
            losses, hits = [], []
            for r in subset:
                value = int(r["loss_cp"])
                by_game[r["game"]].append(value)
                losses.append(value)
                hits.append(r["played"] == r["best"])
            yield dict(nodes=n, event=event, player=player, window=window,
                       games=len(by_game), decisions=len(subset),
                       acpl=round(mean(losses), 4),
                       equal_game_acpl=round(mean(mean(v) for v in by_game.values()), 4),
                       first_choice_pct=round(100 * mean(hits), 4),
                       zero_if_best_acpl=round(mean(0 if hit else value
                                                  for hit, value in zip(hits, losses)), 4),
                       total_loss_cp=sum(losses))


def build():
    index = games()
    output, keys = [], None
    positions = json.loads((DATA / "king-moves.json").read_text(encoding="utf-8"))
    for n in BUDGETS:
        rows = decisions(n, index)
        sample = [(r["game"], r["ply"], r["played"]) for r in rows]
        if keys is not None:
            assert keys == sample
        keys = sample
        output.extend(summarize(n, index, rows))
        for case in positions:
            player = case["player"]
            player_rows = [r for r in rows if r["player"] == player]
            maximum = max(int(r["loss_cp"]) for r in player_rows)
            worst, = [r for r in player_rows if int(r["loss_cp"]) == maximum]
            game = index[worst["game"]]
            assert (game["round"], int(game["date"][:4])) == (case["round"], case["year"])
            assert worst["best"] == "Ke2" and int(worst["legal"]) == 3
            print(n, player, len(player_rows), "decisions. Largest loss:",
                  worst["game"], "ply", worst["ply"], worst["played"], "best", worst["best"])
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(output[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(output)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the summary CSV")
    args = parser.parse_args()
    summary = build()
    target = DATA / "summary.csv"
    if args.write:
        target.write_text(summary, encoding="utf-8")
    assert target.read_text(encoding="utf-8") == summary
    print("Verified both budgets and all summary rows for 148 games.")
