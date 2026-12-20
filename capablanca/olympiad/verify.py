"""Verify the comparison in the film with the Python standard library."""
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

folder = Path(__file__).resolve().parent
totals = defaultdict(list)
names, games, seen = {}, defaultdict(set), set()
with (folder / "index.csv").open(encoding="utf-8") as file:
    links = {r["game"]: r["broadcast"] for r in csv.DictReader(file)}
with (folder / "moves.csv").open(encoding="utf-8") as file:
    for r in csv.DictReader(file):
        rank = int(r["rank"])
        game, side, move = r["game"], r["side"], int(r["move"])
        assert 1 <= rank <= 40 and move >= 16 and int(r["opponent_rating"]) >= 2500
        assert game in links and (game, side, move) not in seen and side in ("w", "b")
        seen.add((game, side, move))
        assert names.setdefault(rank, r["player"]) == r["player"]
        delta = int(r["white_before"]) - int(r["white_after"])
        loss = max(0, delta if side == "w" else -delta)
        assert loss == int(r["loss"])
        totals[rank].append(loss)
        games[rank].add(game)

assert len(links) == len(set(links.values())) == 177 and len(seen) == 6833
assert set(links) == set.union(*games.values()) and min(map(len, games.values())) >= 4
scores = {k: Fraction(sum(v), len(v)) for k, v in totals.items()}
a, b = [[scores[k] for k in sorted(scores) if (k <= 20) == top] for top in (True, False)]
assert (len(a), len(b)) == (13, 12)
assert all(x != y for x in a for y in b)
right = sum(x < y for x in a for y in b)
assert right == 61
for rank in sorted(scores):
    print(rank, names[rank], len(games[rank]), len(totals[rank]), round(float(scores[rank]), 3))
print("Group medians", round(float(median(a)), 2), round(float(median(b)), 2))
print("Correct pairs", right, "of", len(a) * len(b))
