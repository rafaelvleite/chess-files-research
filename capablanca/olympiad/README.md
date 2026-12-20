# Can ACPL identify a top-20 player?

Before trying to assign a current rank to Capablanca, we tested the idea on players whose rankings we already know.

**61 of 156 comparisons** went to the higher-ranked player when we used lower average centipawn loss (ACPL) as our only clue. That is 39.1%. A fair coin would get 78 right in expectation. Many comparisons involve the same players and some even share games. Treat this as a descriptive check on one event. It is possible to find a different result in other events.

## How to check

[177 game links](index.csv) · [6,833 scored decisions](moves.csv) · [Calculation](verify.py) · [Back to Capablanca](../README.md)

Run `python3 verify.py` from this directory. It recalculates losses, computes each player's ACPL, checks for ties with exact fractions and counts all cross-group pairs. No dependencies are required.

1. Start with the open section of the [2026 Chess Olympiad](https://handbook.fide.com/files/handbook/Olympiad2026MainCompetition.pdf) in Samarkand, Uzbekistan, from the [September Lichess broadcast archive](https://database.lichess.org/broadcast/lichess_db_broadcast_2026-09.pgn.zst). Use the event name “Olymp 2026 Open”. The published index uses the original game IDs from our first selection with gaps for excluded games. The links let you check the moves against the broadcast.
2. Use the [FIDE open standard list](https://ratings.fide.com/a_top.php?list=open) for **December 2026**. This is a retrospective check. These ranks postdate the event. The current FIDE page changes monthly, so the rank used is recorded on every row. A player must be in the first 40 and face an opponent rated at least 2500 in the event records. Exclude unfinished games and games ending before White’s 16th move. Stop at the first terminal position, including the dead position at ply 135 of game 37.
3. Require at least four qualifying games per player. Ranks 35 and 40 had fewer. This left 13 players ranked 1–20 and 12 ranked 21–40. Count both sides only when both players qualify. There are 212 player performances across 177 games.
4. Use the [same 80,000-node method](../METHOD.md#calculations) as the original study. For each player, pool all scored decisions, then calculate the arithmetic mean loss. Group medians are **12.57** and **11.78** respectively.
5. Compare each of the 13 players with each of the other 12. Count a success when the player in the top 20 has a lower ACPL. There are no exact ties. The lowest and highest individual averages are 7.08 and 18.61. Each of Capablanca's three event averages falls between those extremes.

We added this check after analyzing the historical games. These 177 games are separate from the original 148. The sample excludes many modern players and does not control for opponent strength beyond the threshold, color, time pressure or position difficulty. Rank and ACPL measure different things.
