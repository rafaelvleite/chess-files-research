# Could Capablanca survive modern chess?

**[Chess Files](https://www.youtube.com/@ChessFilesTV) · Study 01 · 148 classical games · 8,235 decisions**

José Raúl Capablanca won the 1927 New York tournament undefeated. Later that year he lost the world title to Alexander Alekhine. In both events he chose Stockfish’s first move about **59%** of the time. So what changed?

## Try it yourself

We took the single biggest drop in evaluation for each champion in our sample, spanning **68 games for Capablanca** and **20 for Carlsen**. In both positions White is in check and has exactly three legal moves.

| White to move | Open the position on Lichess | What is at stake? |
| --- | --- | --- |
| Capablanca vs. Alekhine | [Buenos Aires, 1927 · Move 38](https://lichess.org/analysis/standard/6r1/1p3r1k/p1p1R1Rp/8/P3QP2/6P1/1P4P1/2q2K2_w_-_-_2_38) | Can White keep a winning advantage? |
| Carlsen vs. Praggnanandhaa | [Oslo, 2026 · Move 48](https://lichess.org/analysis/standard/8/6k1/3Q2bp/3p3p/1p5P/1Bq1K1P1/P7/8_w_-_-_8_48) | Can White save a draw? |

<details>
<summary>Show both solutions and the last move of each game</summary>

**Both kings needed e2.** In the first position the king starts on f1. In the second it starts on e3.

* **1927.** After 38.Ke2! White can escape the checks. For example, 38…Qxb2+ 39.Kf3 Qc3+ 40.Kg4. Capablanca played 38.Kf2, allowing 38…Qd2+ and a draw. The queen could keep checking on d1 and d2.
* **2026.** After 48.Ke2! Qd3+ 49.Ke1, White can hold. Carlsen played 48.Kf4, allowing forced mate. The game ended after 48…Qd4+ 49.Kf3 Qd3+ 50.Kf2 Qd2+. White resigned. One possible finish is 51.Kf1 Bd3+ 52.Kg1 Qe1+ 53.Kg2 Be4+ 54.Kh2 Qh1#.

The last recorded move in both games was **…Qd2+**, with the white king on f2. The same missed square cost each player half a point relative to the engine’s assessment. We spotted the coincidence after examining the results. It says nothing about how often two champions should make similar mistakes.

[All six engine lines](data/king-moves.json) · [1927 game analysis](https://www.chess.com/blog/kahns/a-century-of-chess-alekhine-capablanca-1927-part-two) · [2026 game analysis](https://spectator.com/article/norway-chess/)

</details>

<details>
<summary>Copy either position into your own analysis board (FEN)</summary>

**Capablanca**

```
6r1/1p3r1k/p1p1R1Rp/8/P3QP2/6P1/1P4P1/2q2K2 w - - 2 38
```

**Carlsen**

```
8/6k1/3Q2bp/3p3p/1p5P/1Bq1K1P1/P7/8 w - - 8 48
```

</details>

## How costly were the mistakes?

Average centipawn loss (ACPL) measures the average drop in engine evaluation per decision. Lower values mean a player gave up less on average. In our primary run, Capablanca’s average loss rose about **42%** between New York and Buenos Aires even as his rate of matching the engine barely changed.

| Player | Event | Games | Decisions | ACPL ↓ | First choice |
| --- | --- | ---: | ---: | ---: | ---: |
| Capablanca | Havana 1921 | 14 | 363 | 11.05 | 52.1% |
| Capablanca | New York 1927 | 20 | 391 | 10.16 | 59.3% |
| Capablanca | Buenos Aires 1927 | 34 | 871 | 14.45 | 59.0% |
| Carlsen | Chennai 2013 | 10 | 287 | 9.48 | 61.3% |
| Carlsen | Oslo 2026 | 10 | 394 | 14.83 | 58.6% |

These five rows show the two featured players. The full sample covers both sides of all 148 games. At Norway Chess 2026, the six players ranged from 10.45 to 20.60 ACPL.

**Could he make today’s top 20?** These results show that Capablanca sometimes played with precision comparable to modern elite players in the selected games. They cannot identify his ranking. Even the comparison between his New York tournament and Carlsen’s first world title changes direction when we reduce the engine’s search budget. Position difficulty, preparation, time controls and opponents all matter.

[All players and sensitivity tests](data/summary.csv) · [Game records](data/games.csv) · [Every decision at 80,000 nodes](data/decisions-80000.csv) · [20,000 nodes](data/decisions-20000.csv)

## Could the same test spot a top-20 player?

In a separate check, we compared 25 modern players at the 2026 Olympiad. Lower ACPL identified the higher-ranked player in **61 of 156** cross-group pairs. [See all 177 games, the rules and the calculation](olympiad/README.md).

## Does the length of a game matter?

[Compare twelve ways of handling openings and long games](LENGTH.md). Stopping after move 60 keeps all 148 games and reverses the order of the two pooled averages. The two key positions survive that change.

## In the documentary

[Film sources, timestamps and credits](ARCHIVE.md) include the 1935 interview, the resignation letter and the clock for the decisive move in Oslo.

## Check our work

Open [the method and sources](METHOD.md) or run the following from this folder with Python 3.10 or later. The first check works offline with the standard library.

```sh
python3 study.py
```

The script verifies all 108 summary rows and finds the largest loss for each featured player at both search budgets. [Replay the games and rerun Stockfish](METHOD.md#reproduction) to check the underlying moves.
