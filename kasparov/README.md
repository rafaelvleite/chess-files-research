# When Kasparov Took On the Internet

**Did Irina Krush’s delayed email cost the World Team a draw?** In the position she was analyzing, all 24 replies lose against perfect play. Her suggestion would have given Garry Kasparov a very different problem. We can measure that difference. We cannot say how the vote or the unplayed game would have turned out.

[Play through the score](game.pgn) · [Inspect each position](positions.csv) · [See every choice](choices.csv) · [Check the calculation](verify.py)

## Try it before you read the answer

1. [Black to move after 54.Qf4](https://lichess.org/analysis/standard/8/8/3p1K2/1p4P1/5Q2/8/8/k2q4_b_-_-_5_54). Do you give up the pawn on b5?
2. [White to move after the vote](https://lichess.org/analysis/standard/8/8/3p1K2/6P1/1p3Q2/8/8/k2q4_w_-_-_0_55). Grab the pawn or push your own?
3. [Black to move in a different line](https://lichess.org/analysis/standard/8/8/3p1KP1/1p1q4/5Q2/8/8/k7_b_-_-_0_55). Same black pawn. What has changed?

<details>
<summary>Show the three answers</summary>

**54...Qd3 or 54...Qd5** hold the draw. Those are the only two out of 22. Étienne Bacrot recommended the second one. Instead the voters played **54...b4**. White had just one winning choice, **55.Qxb4**. Pushing with 55.g6 would have allowed a draw.

Now try **54...Qd5 55.g6**. Of 26 legal replies, **55...b4!** is the only draw. If White takes with 56.Qxb4, Black has exactly one way to stay level, **56...Qe5+!**. The d6 pawn protects the queen. Compare this with the actual game. A queen still on d1 cannot give that check. The same pawn push loses on one turn and saves the game on the next in this specific line.

</details>

## Four consecutive decisions

After 50...d1=Q seven pieces remained. The World Team still had a draw after 51...b5 and 52...Kb2. On move 53 it found the sole drawing reply, 53...Ka1. After 54...b4, White needed four consecutive only moves to preserve the win against the actual replies.

| White to move | Legal choices | Winning choices | Played |
| --- | ---: | ---: | --- |
| 55 | 24 | 1 | Qxb4 |
| 56 | 5 | 1 | Kg7 |
| 57 | 29 | 1 | Qd4+ |
| 58 | 28 | 1 | g6 |

The counts describe the positions. Multiplying the fractions would make no sense as an estimate of the champion’s chances. Chess players evaluate moves.

## The missing recommendation

[After 58.g6](https://lichess.org/analysis/standard/8/6K1/6P1/3p4/3Q4/5q2/8/1k6_b_-_-_0_58), Black has no theoretical draw.

| Black reply | Source | White wins with | Precise DTZ for White |
| --- | --- | ---: | ---: |
| 58...Qe4 | Played | 2 of 26 moves | 7 plies |
| 58...Qf5 | Krush’s recommendation | 6 of 26 moves | 65 plies |

The second position gives White **more initial winning choices** and a much longer distance to the next pawn move or capture under optimal DTZ play. Those are separate properties. A ply is one side’s turn. In these positions the winning side minimizes that distance while preserving the win and the defender tries to prolong it. Neither figure measures distance to mate, time spent thinking or human difficulty. Both values come from the child position’s non-null `precise_dtz` field. [API fields](https://github.com/lichess-org/lila-tablebase) · [Syzygy guide](https://python-chess.readthedocs.io/en/latest/syzygy.html)

After **62.g7**, all 26 black replies lose. For example, 62...d3 63.g8=Q d2 64.Qgg1+ brings the new queen back with check. Even 62...Qc6+ 63.Ke7 keeps White’s win. The game ended by resignation before either continuation.

## Reproduce the checks

Run from this directory with Python 3.10 or newer, in a virtual environment. The first run below uses the included [normalized snapshot](probes.json). The optional last command makes 38 spaced requests to the public [Lichess tablebase](https://tablebase.lichess.ovh/) and compares every saved field. Run with assertions enabled.

```sh
python3 -m pip install -r requirements.txt
python3 verify.py
python3 verify.py --live
```

The sample comprises **24 game positions** after each half-move from 50...d1=Q to 62.g7, inclusive (486 legal choices), and **14 illustrative nodes** (312 choices). The latter share prefixes. Each position in a line appears once. Numeric IDs are elapsed plies in the game. For example, 107 means after 54.Qf4. IDs beginning with v give a starting ply and an unplayed sequence in standard algebraic notation. Blank choices at the end and in variations mean nobody played a move in that position.

The program checks move legality, SAN, position identity, best outcome and selected findings. Each snapshot entry stores UCI mapped to SAN, the next player's result and precise DTZ or null. The CSV flips each child's outcome to the mover's perspective. The signed child distance keeps the API’s orientation. All probes here are ordinary wins, draws or losses. The offline checks validate saved outputs. They do not independently generate the underlying endgame tables.

## Where the story comes from

- [The Week in Chess 259](https://theweekinchess.com/html/twic259.html) gives the finished game. The [preserved MSN download](https://web.zone.sat.do/portal/Kasparov/KasparovVtheWorld.pgn) agrees through 57.Qd4+ and stops there. Its date field differs by one day from the [June 21 launch](https://news.microsoft.com/source/1999/06/21/world-chess-champion-garry-kasparov-makes-first-move-against-world-team-on-msn-com/). We use the launch date. This was a daily online vote. There are no individual clock readings in our source.
- [Krush’s account](https://cse.buffalo.edu/faculty/regan/chess/K-W/KHR99i.html) describes the pocket set and the work behind the votes. [Krush, Regan and Hodges on move 54](https://cse.buffalo.edu/faculty/regan/chess/K-W/Move54.html) document Bacrot’s choice. Their contemporary doubts about Qd3 can now be checked directly. [Bacrot on sending moves by phone and fax](https://web.zone.sat.do/portal/Kasparov/ThanksE.asp).
- [MSN’s account of moves 58 and 59](https://web.zone.sat.do/portal/Kasparov/endgamefaq.asp) gives Pacific times of 6 a.m. for the analysts, noon for voting to start, roughly 12:20 p.m. for the outgoing email and after 4 p.m. for receipt. Her advice was missing from the official page. Players could still choose that move. MSN reported ballot stuffing on the following turn. The [contemporary report by Marko and Haworth](https://centaur.reading.ac.uk/4565/1/1999b_ICCA_J_MH_The_Kasparov-World_Match.pdf) describes the delay in getting the news to Krush, along with estimates of bulletin board participation.
- [Kasparov’s analysis](https://web.zone.sat.do/portal/Kasparov/move58.asp) and [Kenneth Regan’s archive](https://cse.buffalo.edu/~regan/chess/GK-ROW/) record what people knew then, including Peter Karrer’s work. This is a modern verification of a long-studied ending.
- [Microsoft’s final report](https://news.microsoft.com/source/1999/10/25/world-chess-champion-garry-kasparov-defeats-world-team-in-kasparov-vs-the-world-on-msn-com/) counts over 58,000 unique voters throughout the event. The number refers to the entire game. The resignation vote was 51%.

The game data and calculations here are for the English documentary by [Chess Files](https://www.youtube.com/@ChessFilesTV). Corrections are welcome with a position and a reproducible line.
