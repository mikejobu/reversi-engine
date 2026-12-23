#!/usr/bin/env python3
"""Reversi engine: alpha-beta search with positional + mobility eval.

Usage:
  reversi.py --board <64 chars: B/W/. row-major A1..H8> --side B|W [--depth 7] [--time 5]
Prints best move (e.g. D3), score, and top candidate moves.
Endgame (<=14 empties) solves exactly by default.
"""
import argparse, sys, time

DIRS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
# Classic positional weights; corners huge, C/X squares dangerous.
WEIGHTS = [
 [120,-20, 20,  5,  5, 20,-20,120],
 [-20,-40, -5, -5, -5, -5,-40,-20],
 [ 20, -5, 15,  3,  3, 15, -5, 20],
 [  5, -5,  3,  3,  3,  3, -5,  5],
 [  5, -5,  3,  3,  3,  3, -5,  5],
 [ 20, -5, 15,  3,  3, 15, -5, 20],
 [-20,-40, -5, -5, -5, -5,-40,-20],
 [120,-20, 20,  5,  5, 20,-20,120],
]
CORNERS = [(0,0),(0,7),(7,0),(7,7)]
# squares adjacent to each corner
CORNER_ADJ = {(0,0):[(0,1),(1,0),(1,1)],(0,7):[(0,6),(1,7),(1,6)],
              (7,0):[(6,0),(7,1),(6,1)],(7,7):[(7,6),(6,7),(6,6)]}

def opp(s): return 'W' if s=='B' else 'B'
def inside(r,c): return 0<=r<8 and 0<=c<8

def flips(board, r, c, side):
    if board[r][c] != '.': return []
    out=[]
    for dr,dc in DIRS:
        line=[]; nr,nc=r+dr,c+dc
        while inside(nr,nc) and board[nr][nc]==opp(side):
            line.append((nr,nc)); nr+=dr; nc+=dc
        if line and inside(nr,nc) and board[nr][nc]==side:
            out.extend(line)
    return out

def legal(board, side):
    return [(r,c) for r in range(8) for c in range(8) if flips(board,r,c,side)]

def apply(board, move, side):
    r,c=move; nb=[row[:] for row in board]; nb[r][c]=side
    for fr,fc in flips(board,r,c,side): nb[fr][fc]=side
    return nb

def evaluate(board, side):
    """Score from `side` perspective."""
    o=opp(side); empties=sum(row.count('.') for row in board)
    if empties==0 or (not legal(board,side) and not legal(board,o)):
        diff=sum(row.count(side)-row.count(o) for row in board)
        return diff*1000 + (100000 if diff>0 else -100000 if diff<0 else 0)
    score=0
    for r in range(8):
        for c in range(8):
            if board[r][c]==side: score+=WEIGHTS[r][c]
            elif board[r][c]==o: score-=WEIGHTS[r][c]
    # Corner occupancy already in weights; soften C/X penalty once corner taken.
    for (cr,cc),adjs in CORNER_ADJ.items():
        if board[cr][cc]!='.':
            for r,c in adjs:
                w=WEIGHTS[r][c]
                if board[r][c]==side: score-=w  # remove penalty (w negative)
                elif board[r][c]==o: score+=w
    # Mobility + potential mobility, weighted down in late game.
    my_mob=len(legal(board,side)); op_mob=len(legal(board,o))
    mob_w = 12 if empties>20 else 8 if empties>10 else 4
    score += mob_w*(my_mob-op_mob)
    if op_mob==0: score+=80
    if my_mob==0: score-=80
    # Disc count only matters late.
    if empties<=10:
        score += 10*sum(row.count(side)-row.count(o) for row in board)
    return score

class Timeout(Exception): pass

def search(board, side, depth, alpha, beta, deadline):
    if time.time()>deadline: raise Timeout()
    moves=legal(board,side)
    if depth==0 or (not moves and not legal(board,opp(side))):
        return evaluate(board,side), None
    if not moves:
        val,_=search(board,opp(side),depth-1,-beta,-alpha,deadline)
        return -val, None
    # Order: corners/edges first for better pruning.
    moves.sort(key=lambda m:-WEIGHTS[m[0]][m[1]])
    best=-10**9; best_move=moves[0]
    for m in moves:
        val,_=search(apply(board,m,side),opp(side),depth-1,-beta,-alpha,deadline)
        val=-val
        if val>best: best,best_move=val,m
        alpha=max(alpha,best)
        if alpha>=beta: break
    return best,best_move

def best_move(board, side, max_depth=7, time_limit=5.0):
    empties=sum(row.count('.') for row in board)
    if empties<=14: max_depth=empties  # exact solve
    deadline=time.time()+time_limit
    moves=legal(board,side)
    if not moves: return None, evaluate(board,side), []
    results=[]
    # Iterative deepening; keep last completed depth.
    completed=None
    for depth in range(1, max_depth+1):
        try:
            scored=[]
            for m in moves:
                val,_=search(apply(board,m,side),opp(side),depth-1,-10**9,10**9,deadline)
                scored.append((-val,m))
            scored.sort(reverse=True)
            completed=scored
            if depth>=empties: break
        except Timeout:
            break
    if completed is None:  # fall back to 1-ply
        completed=sorted(((evaluate(apply(board,m,side),side),m) for m in moves),reverse=True)
    return completed[0][1], completed[0][0], completed

def sq(m): return f"{chr(ord('A')+m[1])}{m[0]+1}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--board',required=True,help='64 chars B/W/. row-major')
    ap.add_argument('--side',required=True,choices=['B','W'])
    ap.add_argument('--depth',type=int,default=7)
    ap.add_argument('--time',type=float,default=5.0)
    a=ap.parse_args()
    s=a.board.strip().upper().replace('X','B').replace('O','W')
    if len(s)!=64 or any(ch not in 'BW.' for ch in s):
        sys.exit('board must be 64 chars of B/W/.')
    board=[list(s[i*8:(i+1)*8]) for i in range(8)]
    move,score,ranked=best_move(board,a.side,a.depth,a.time)
    if move is None:
        print('PASS (no legal moves)'); return
    print(f"BEST {sq(move)} score={score}")
    print('TOP ' + ', '.join(f"{sq(m)}:{v}" for v,m in ranked[:5]))

if __name__=='__main__':
    main()
