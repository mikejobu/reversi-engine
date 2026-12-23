# Reversi Engine

A compact, dependency-free Reversi (Othello) engine in Python: alpha-beta
search with iterative deepening, positional + mobility evaluation, and an
exact endgame solver.

## How it works

- **Search:** negamax alpha-beta with move ordering (corners/edges first) and
  iterative deepening under a time budget; the last completed depth is kept,
  with a 1-ply fallback if time expires immediately.
- **Evaluation:** classic positional weight table (corners dominant, C/X
  squares penalized — penalty softened once the adjacent corner is taken),
  mobility and potential-mobility terms weighted by game phase, and disc
  count only in the late game.
- **Endgame:** at 14 or fewer empty squares the engine searches to terminal
  positions, i.e. it solves the endgame exactly rather than estimating it.
- **Passes** are handled correctly: a side with no legal move passes, and the
  game ends only when neither side can move.

## Usage

```bash
python3 reversi.py --board <64 chars B/W/. row-major A1..H8> --side B|W [--depth 7] [--time 5]
```

Example (opening position, Black to move):

```bash
python3 reversi.py --side B --depth 7 --time 5 \
  --board ...........................WB......BW...........................
# BEST D3 score=...
# TOP D3:..., C4:..., F5:..., E6:...
```

Output is the best move in algebraic notation, its score, and the top
candidate moves with scores.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Tests cover move generation/flipping, pass handling, evaluation sanity
(corners), exact endgame solving on a near-terminal board, and a short
self-play game that must terminate with a consistent disc count.

## License

MIT — see [LICENSE](LICENSE).
