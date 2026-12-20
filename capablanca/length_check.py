"""Recompute the move-window and game-length tests. Python 3.10+, standard library."""
import csv
import io
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

from study import decisions, games

ROOT = Path(__file__).resolve().parent
# (first move, last move, longest allowed game, one vote per game)
VARIANTS = {
    "16+": (16, None, None, False),
    "21+": (21, None, None, False),
    "26+": (26, None, None, False),
    "16-35": (16, 35, None, False),
    "16-50": (16, 50, None, False),
    "16-60": (16, 60, None, False),
    "16-80": (16, 80, None, False),
    "21-60": (21, 60, None, False),
    "16+ equal": (16, None, None, True),
    "16-60 equal": (16, 60, None, True),
    "16+ games<=60": (16, None, 60, False),
    "16+ games<=80": (16, None, 80, False),
}
EVENTS = {"havana1921": "Capablanca", "newyork1927": "Capablanca",
          "buenosaires1927": "Capablanca", "chennai2013": "Carlsen",
          "oslo2026": "Carlsen"}


def load(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def samples():
    index = games()
    for r in decisions(80000, index):
        g = index[r["game"]]
        move = (int(r["ply"]) + 1) // 2
        yield (g["event"], r["player"], r["game"], int(g["plies"]), move,
               int(r["loss_cp"]), r["played"], r["best"])
    sizes = {r["game"]: int(r["plies"]) for r in load("olympiad/lengths.csv")}
    assert len(sizes) == 177 and set(sizes) == {r["game"] for r in load("olympiad/index.csv")}
    for r in load("olympiad/moves.csv"):
        move = int(r["move"])
        assert 31 <= 2 * move - (r["side"] == "w") <= sizes[r["game"]]
        yield ("olympiad", int(r["rank"]), r["game"], sizes[r["game"]], move,
               int(r["loss"]), r["played"], r["engine_first"])


def calc(rows, start, end, cap, equal):
    groups = defaultdict(lambda: defaultdict(list))
    maxima = {}
    all_games = set()
    for event, player, game, plies, move, loss, played, best in rows:
        if move < start or (end and move > end) or (cap and plies > 2 * cap):
            continue
        groups[event, player][game].append(loss)
        if event == "olympiad":
            continue
        all_games.add(game)
        if player in {"Capablanca", "Carlsen"}:
            if player not in maxima or maxima[player][0] < loss:
                maxima[player] = (loss, game, move, played, best)
    scores = {}
    counts = {}
    for key, bucket in groups.items():
        if key[0] == "olympiad" and len(bucket) < 4:
            continue
        n = sum(map(len, bucket.values()))
        if equal:
            scores[key] = mean(Fraction(sum(x), len(x)) for x in bucket.values())
        else:
            scores[key] = Fraction(sum(map(sum, bucket.values())), n)
        counts[key] = (len(bucket), n)
    olymp = {k: v for (ev, k), v in scores.items() if ev == "olympiad"}
    a = [v for k, v in olymp.items() if k <= 20]
    b = [v for k, v in olymp.items() if k > 20]
    wins = sum(x < y for x in a for y in b)
    ties = sum(x == y for x in a for y in b)
    pairs = len(a) * len(b)
    result = dict(games=len(all_games),
                  decisions=sum(n for (ev, _), (_, n) in counts.items() if ev != "olympiad"))
    for event, player in EVENTS.items():
        result[event] = f"{float(scores[event, player]):.4f}"
        result[event + "_games"], result[event + "_n"] = counts[event, player]
    for player, record in sorted(maxima.items()):
        per_game = [v for (_, p), bucket in groups.items() if p == player for v in bucket.values()]
        n = sum(map(len, per_game))
        pooled = (mean(Fraction(sum(v), len(v)) for v in per_game) if equal
                  else Fraction(sum(map(sum, per_game)), n))
        result[player + "_acpl"] = f"{float(pooled):.6f}"
        result[player + "_games"] = len(per_game)
        result[player + "_decisions"] = n
        result[player + "_max"] = " ".join(map(str, record[1:]))
    result.update(top20=len(a), next20=len(b), correct=wins, ties=ties, pairs=pairs,
                  correct_pct=round(wins * 100 / pairs, 2))
    return result


def main():
    rows = list(samples())
    assert len(rows) == 8235 + 6833
    results = [dict(rule=k, **calc(rows, *v)) for k, v in VARIANTS.items()]
    assert results[0]["correct"] == 61 and results[0]["pairs"] == 156
    reference = [r for r in load("data/summary.csv") if r["nodes"] == "80000"]
    for i, window, key in [(0, "16+", "acpl"), (3, "16-35", "acpl"), (8, "16+", "equal_game_acpl")]:
        for r in reference:
            if r["window"] == window and r["player"] == EVENTS[r["event"]]:
                assert float(results[i][r["event"]]) == float(r[key])
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=results[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
    path = ROOT / "data" / "length-check.csv"
    if sys.argv[1:] == ["--write"]:
        path.write_text(out.getvalue(), encoding="utf-8")
    assert path.read_text(encoding="utf-8") == out.getvalue()
    for r in results:
        print(f"{r['rule']:16}", r["games"], r["decisions"],
              *(r[k] for k in EVENTS), f"{r['correct']}/{r['pairs']}", r["ties"])


if __name__ == "__main__":
    main()
