# Do opening moves and long games change the comparison?

[Main study](README.md) · [Method](METHOD.md) · [Olympiad test](olympiad/README.md) · [Download the full table](data/length-check.csv)

**The order of the two averages changes.** Across the games we selected, Carlsen has slightly lower average centipawn loss (ACPL) with the original rule. Capablanca has lower ACPL if we stop after move 60. These small differences cannot establish a ranking. The opponents, events and number of games differ.

The documentary reports individual events, including a comparison of two first title matches. The table below instead pools each champion’s games across the selected events to show how the weighting works. Capablanca played 68 games in three events and Carlsen played 20 in two. The [CSV](data/length-check.csv) also provides the five event scores separately. The alternative rules are exploratory checks chosen after seeing the main results.

## Twelve ways to count

Every rule uses the same Stockfish 17.1 evaluations at 80,000 nodes per position. We exclude forced replies and the first 15 moves by each player throughout. A fixed starting move cannot separate all opening preparation from independent play. We also try starting on moves 21 and 26. A range includes both endpoints for both colors.

| Scoring rule | Capablanca ACPL | Carlsen ACPL | Games retained out of 148 | Decisions scored | Top-20 picks out of 156 |
|:--|--:|--:|--:|--:|--:|
| From 16 (film) | 12.66 | 12.58 | 148 | 8,235 | 61 |
| From 21 | 13.55 | 13.15 | 142 | 6,786 | 74 |
| From 26 | 14.17 | 13.92 | 125 | 5,445 | 76 |
| Moves 16–35 | 11.04 | 10.60 | 148 | 4,921 | 42 |
| Moves 16–50 | 12.04 | 13.58 | 148 | 6,859 | 53 |
| Moves 16–60 | 12.12 | 13.10 | 148 | 7,513 | 55 |
| Moves 16–80 | 12.69 | 12.66 | 148 | 7,964 | 61 |
| Moves 21–60 | 12.92 | 13.82 | 142 | 6,064 | 70 |
| From 16, equal weight per game | 11.54 | 12.94 | 148 | 8,235 | 60 |
| Moves 16–60, equal weight per game | 11.31 | 13.25 | 148 | 7,513 | 57 |
| From 16, discard games over 60 | 11.39 | 13.99 | 125 | 5,452 | 60 |
| From 16, discard games over 80 | 12.57 | 12.51 | 140 | 6,930 | 58 |

The two ACPL columns cover the featured players. The counts of games and decisions include **all** players in the five events. The last column uses an **independent sample** of 177 Olympiad games. It counts how often the player with lower ACPL was the one in the top 20. We reapply the four-game minimum after each filter. The same 13 and 12 players qualify under all twelve rules, with no ties. The same people recur in many comparisons. The results are descriptive.

## Why trimming and discarding differ

* **Stop after move 60.** Keep 7,513 of 8,235 decisions across all 148 games. The first 60 moves of a long battle can contain the most important decisions. Our usual first-15 and forced-move exclusions still apply.
* **Discard any game that reaches White’s 61st move.** This removes 23 games and 2,783 decisions. It costs Carlsen five of his 20 games and Capablanca seven of his 68. The decision to include a move now depends on how much longer the game lasted.
* **Give games equal weight.** Calculate each player’s mean loss within each game, then average those means. This limits the influence of long games. A short game with very few eligible decisions gains influence too.

Late moves can move the average in either direction. For Capablanca in game 11 of the 1927 title match the decisions after move 60 averaged 158.40 centipawns lost. In game 22 they averaged 2.46. The longer game alone tells us little about its difficulty.

The largest individual loss in each champion’s sample still points to the same two positions under every variant that includes moves 38 and 48. The 16–35 window excludes both positions by construction. This is a check on one observation discovered after looking at the data.

## Reproduce

Run the following commands from this folder with Python 3.10 or newer. No downloads or additional packages are required.

```sh
python study.py
python olympiad/verify.py
python length_check.py
```

The last command rebuilds the results in memory and checks them against the saved CSV. Add `--write` to regenerate the file. Each maximum-loss field contains a game ID, move number, played move and engine choice. Search budgets, position scores and original eligibility rules are unchanged.

Lengths use the number of recorded half-moves in [the five events](data/games.csv) and [the Olympiad](olympiad/lengths.csv). For Oslo we use the common scores described in [the method](METHOD.md). For the Olympiad we matched each [broadcast link](olympiad/index.csv) to its GameURL in the September Lichess archive, replayed the main line up to the first terminal position or the end of the record, and checked the recorded moves against the scored decisions. Game 37 ends at ply 135.
