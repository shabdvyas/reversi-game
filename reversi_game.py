#!/usr/bin/env python3
"""Reversi (Othello) — outflank your opponent and own the most disks.

Features: full 8x8 Reversi rules (valid-move detection, flipping in all
8 directions, pass when no move), play against a simple greedy computer
opponent, score tracking, game-end detection.
Run:  python3 reversi_game.py
"""
import argparse
import random
import sys

SIZE = 8
EMPTY, BLACK, WHITE = ".", "●", "○"
DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]


def opponent(p):
    return WHITE if p == BLACK else BLACK


def new_board():
    board = [[EMPTY] * SIZE for _ in range(SIZE)]
    board[3][3], board[4][4] = WHITE, WHITE
    board[3][4], board[4][3] = BLACK, BLACK
    return board


def flips(board, r, c, player):
    if board[r][c] != EMPTY:
        return []
    opp = opponent(player)
    result = []
    for dr, dc in DIRS:
        line, nr, nc = [], r + dr, c + dc
        while 0 <= nr < SIZE and 0 <= nc < SIZE and board[nr][nc] == opp:
            line.append((nr, nc))
            nr, nc = nr + dr, nc + dc
        if line and 0 <= nr < SIZE and 0 <= nc < SIZE and board[nr][nc] == player:
            result.extend(line)
    return result


def valid_moves(board, player):
    return {(r, c): flips(board, r, c, player)
            for r in range(SIZE) for c in range(SIZE)
            if flips(board, r, c, player)}


def apply(board, move, player, to_flip):
    board[move[0]][move[1]] = player
    for r, c in to_flip:
        board[r][c] = player


def render(board, moves=None):
    print("   " + " ".join(str(i + 1) for i in range(SIZE)))
    for r in range(SIZE):
        cells = []
        for c in range(SIZE):
            if moves and (r, c) in moves:
                cells.append("*")
            else:
                cells.append(board[r][c])
        print(f"{chr(ord('A') + r)}  " + " ".join(cells))
    black = sum(row.count(BLACK) for row in board)
    white = sum(row.count(WHITE) for row in board)
    print(f"Score — You (●): {black}   Computer (○): {white}   (* = your valid moves)")


def parse(coord):
    coord = coord.strip().upper()
    if len(coord) < 2 or not coord[0].isalpha():
        return None
    r = ord(coord[0]) - ord("A")
    try:
        c = int(coord[1:]) - 1
    except ValueError:
        return None
    return (r, c) if 0 <= r < SIZE and 0 <= c < SIZE else None


def main():
    parser = argparse.ArgumentParser(description="Reversi — outflank the computer and own the most disks.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for computer tie-breaks")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    board = new_board()
    print("=== REVERSI (OTHELLO) ===")
    print("You are ● (Black) and move first. Enter a coordinate like D3 (q to quit).")
    while True:
        moves = valid_moves(board, BLACK)
        comp_moves = valid_moves(board, WHITE)
        if not moves and not comp_moves:
            break
        if moves:
            render(board, moves)
            while True:
                try:
                    raw = input("Your move: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nGame aborted.")
                    return
                if raw.lower() in ("q", "quit"):
                    print("Thanks for playing!")
                    return
                move = parse(raw)
                if move in moves:
                    apply(board, move, BLACK, moves[move])
                    break
                print("Not a valid move — pick a '*' square, e.g. D3.")
        else:
            print("You have no valid moves — turn passes.")
        comp_moves = valid_moves(board, WHITE)
        if comp_moves:
            # Greedy computer: take the move that flips the most disks.
            move = max(comp_moves, key=lambda m: (len(comp_moves[m]), random.random()))
            apply(board, move, WHITE, comp_moves[move])
            print(f"Computer plays {chr(ord('A') + move[0])}{move[1] + 1}, flipping {len(comp_moves[move])} disk(s).")
    render(board)
    black = sum(row.count(BLACK) for row in board)
    white = sum(row.count(WHITE) for row in board)
    if black > white:
        print(f"\n🏆 You win {black}-{white}!")
    elif white > black:
        print(f"\n💻 Computer wins {white}-{black}. Better luck next time!")
    else:
        print(f"\n🤝 Draw! {black}-{white}.")


if __name__ == "__main__":
    main()
