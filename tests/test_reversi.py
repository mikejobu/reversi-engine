import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reversi as R

def board(s): return [list(s[i*8:(i+1)*8]) for i in range(8)]
OPEN = board("."*27 + "WB" + "."*6 + "BW" + "."*27)

class TestReversi(unittest.TestCase):
    def test_opening_moves(self):
        self.assertEqual(sorted(R.legal(OPEN, "B")), [(2,3),(3,2),(4,5),(5,4)])
    def test_apply_flips(self):
        nb = R.apply(OPEN, (2,3), "B")
        self.assertEqual(nb[2][3], "B"); self.assertEqual(nb[3][3], "B")
        self.assertEqual(OPEN[3][3], "W")  # original untouched
    def test_illegal_no_flips(self):
        self.assertEqual(R.flips(OPEN, 0, 0, "B"), [])
    def test_best_move_legal(self):
        move, score, ranked = R.best_move(OPEN, "B", max_depth=4, time_limit=5)
        self.assertIn(move, R.legal(OPEN, "B")); self.assertTrue(ranked)
    def test_exact_endgame(self):
        # One empty square; Black plays A1, flips B1, fills board.
        b = board(".WB" + "W"*5 + "B"*56)
        move, score, _ = R.best_move(b, "B", time_limit=5)
        self.assertEqual(move, (0,0)); self.assertGreater(score, 0)
    def test_pass_position(self):
        b = board("W" + "."*63)  # Black has no move, White also none adjacent flip
        self.assertEqual(R.legal(b, "B"), [])
        move, _, ranked = R.best_move(b, "B", time_limit=2)
        self.assertIsNone(move); self.assertEqual(ranked, [])
    def test_self_play_terminates(self):
        b = [row[:] for row in OPEN]; side = "B"; passes = 0
        for _ in range(200):
            move, _, _ = R.best_move(b, side, max_depth=3, time_limit=0.5)
            if move is None:
                passes += 1
                if passes >= 2: break
            else:
                passes = 0; b = R.apply(b, move, side)
            side = R.opp(side)
        total = sum(row.count("B") + row.count("W") for row in b)
        self.assertGreater(total, 4); self.assertLessEqual(total, 64)

if __name__ == "__main__":
    unittest.main()
