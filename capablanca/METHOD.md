# How we measured move quality

[Back to the study](README.md) · Data frozen on 20 December 2026

## Game selection

We started with the matches in which Capablanca and Carlsen won their first world titles. We added two contrasting events from Capablanca’s 1927 season and a recent classical tournament with Carlsen. These were deliberate editorial choices. We did not draw a random sample of either player’s career.

| Event and game record | Games | Scope |
| --- | ---: | --- |
| [Havana 1921](https://www.olimpbase.org/ind-wcc/wc1921-wch.html) | 14 | Lasker vs. Capablanca |
| [New York 1927](https://www.olimpbase.org/ind-varia/it-newyork1927.html) | 60 | All six players, including Capablanca and Alekhine |
| [Buenos Aires 1927](https://www.olimpbase.org/ind-wcc/wc1927-wch.html) | 34 | Capablanca vs. Alekhine |
| [Chennai 2013](https://classicchess.com/events/wcc-2013-carlsen-anand/games/) | 10 | Anand vs. Carlsen |
| [Oslo 2026](https://en.chessbase.com/post/norway-chess-2026-10) | 30 | Classical games only, excluding Armageddon |

For Oslo we removed an incomplete duplicate of round 3, board 3, and compared the game scores with the [Lichess broadcast archive](https://database.lichess.org/) for May and June 2026. All results agreed. In 27 games the entire sequence matched. In the other three we kept the moves both records shared, through ply 231 in round 2 board 3, ply 63 in round 4 board 1 and ply 80 in round 7 board 3. Those three sequences may end before the actual game did. The original result is recorded separately.

[games.csv](data/games.csv) contains factual move sequences in UCI coordinate notation, with player names, dates, rounds and results. It omits source commentary, variations, images and broadcast metadata. Each game ID ends with a sequence number within the source event. Use the separate round field to identify the pairing.

## Calculations

1. Replay from the initial position. Begin scoring at White’s 16th move, retaining the preceding move history. Exclude decisions with exactly one legal move. This leaves 8,235 decisions across both colors.
2. Analyze each position with [Stockfish 17.1](https://github.com/official-stockfish/Stockfish/releases/tag/sf_17.1), one thread, 16 MiB hash, default network, no external tablebases. Start a fresh search for each position at a limit of 80,000 nodes. Reuse the score after one move as the score before the next. Repeat at 20,000 nodes.
3. Read the centipawn evaluation from White’s perspective. Clamp each evaluation to the interval from −1,000 to +1,000, assigning the corresponding bound to a forced mate. A terminal draw scores zero. A position where a player resigns keeps its engine evaluation.
4. For White use `max(0, before − after)`. For Black use `max(0, after − before)`. ACPL is the arithmetic mean of those losses across decisions in each player-event sample. We retain all unrounded losses before averaging.
5. Compute first-choice agreement separately, as the percentage of played moves matching the engine’s first choice at the same search budget.

The [primary decisions](data/decisions-80000.csv) and [second run](data/decisions-20000.csv) use one row per decision. Odd plies are White moves. Both played and best moves use standard algebraic notation. Depth and the number of legal replies refer to the position before the move.

### Worked example

In [game 27](https://www.365chess.com/game.php?gid=2648509), look up `buenosaires1927-27` at ply 75. Before White’s 38th move, the 80,000-node evaluation was +441. After Kf2 it was 0. The loss of 441 centipawns contributes to Capablanca’s total of 12,584 over 871 decisions in Buenos Aires. Dividing gives 14.45 ACPL.

A deeper check of all three replies in each featured position used depth 24, MultiPV 3, three threads and 128 MiB hash. The [saved variations](data/king-moves.json) are from this separate check. In that file, signed integers are centipawns from White’s perspective and a negative mate score means White gets mated. The deeper evaluations do not replace the fixed-budget scores. Parallel searches may return different lines or slightly different evaluations.

## Sensitivity and limits

The [summary](data/summary.csv) has rows for three windows at each search budget. Each window starts at move 16. The first keeps all decisions, the second ends after Black’s 35th move and the third keeps positions with a starting evaluation within 200 centipawns of equality. That last filter is a crude measure of balance. It does not measure difficulty.

* **Search noise.** Separate searches can assign a loss even to the best move. The column `zero_if_best_acpl` sets those losses to zero. At 20,000 nodes New York Capablanca scores 12.75 against Chennai Carlsen’s 13.49. At 80,000 nodes their order reverses, with 10.16 and 9.48 respectively.
* **Game length.** A long game contributes more decisions. The column `equal_game_acpl` first averages within each eligible game and then gives each game equal weight.
* **Extreme losses.** The evaluation cap affects the cost of large blunders and forced mates. Removing late moves changes the comparison. From moves 16 to 35 the scores for New York Capablanca and Oslo Carlsen are 10.96 and 10.94.
* **Selection.** We found the shared king move after inspecting the data. The two games illustrate a coincidence. We have no estimate of its probability. The 8,235 moves are clustered within games and players, and the two champions faced different conditions. These data cannot establish a modern Elo rating or a top-20 place.

## Reproduction

From the capablanca directory, Python 3.10+ can verify the published scores and rebuild the summary without network access or dependencies. Run with assertions enabled.

```sh
python3 study.py
```

Use `python3 study.py --write` only to replace the summary from the two supplied decision files. To validate the legal moves, FENs and all six saved lines, install the pinned chess package in a virtual environment. We tested with Python 3.12.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python replay.py
```

To run fresh searches, install Stockfish 17.1 separately and put the executable on PATH or pass `--engine /path/to/stockfish`. These optional commands run locally. A full pass can take a while.

```sh
.venv/bin/python replay.py --kings
.venv/bin/python replay.py --nodes 80000 --game buenosaires1927-27
.venv/bin/python replay.py --nodes 80000 > rerun-80000.csv
.venv/bin/python replay.py --nodes 20000 > rerun-20000.csv
diff -u data/decisions-80000.csv rerun-80000.csv
diff -u data/decisions-20000.csv rerun-20000.csv
```

Different engines, builds, networks or search settings may change scores. The CSVs preserve the exact inputs to our summary so readers can separate arithmetic checks from new searches.
