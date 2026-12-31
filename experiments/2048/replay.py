"""Check recorded games and inspect actual transitions against unspawned slides."""

import argparse
import json
from pathlib import Path

from environment import DIRECTIONS, Game, legal_moves, slide


ACTIONS = {direction[0].upper(): direction for direction in DIRECTIONS}


def show(index, before, direction, after, gain):
    def format_row(row):
        return " ".join(f"{x or '.':>5}" for x in row)

    print(f"move {index}  {direction}  +{gain}")
    print("before                     after spawn")
    for left, right in zip(before, after):
        print(format_row(left), "  ", format_row(right))
    print("legal slides before spawn")
    for option in legal_moves(before):
        board, points = slide(before, option)
        rows = [" ".join(str(x or ".") for x in row) for row in board]
        print(f"  {option:5} +{points:<5}", " / ".join(rows))


def replay(episode, moves=(), highlights=False):
    seed = episode["seed"]
    game = Game(seed)
    actions = episode["actions"]
    selected = {i if i >= 0 else len(actions) + i for i in moves}
    if any(i < 0 or i >= len(actions) for i in selected):
        raise ValueError(f"seed {seed} has {len(actions)} moves, index out of range")
    frames = {}
    best = last_choice = None
    for i, letter in enumerate(actions):
        before, score = game.board, game.score
        if letter not in ACTIONS or not game.step(ACTIONS[letter]):
            raise ValueError(f"seed {seed}, move {i}: illegal action {letter!r}")
        if highlights or i in selected:
            frame = i, before, ACTIONS[letter], game.board, game.score - score
            if i in selected:
                frames[i] = frame
            if highlights:
                if best is None or frame[-1] > best[-1]:
                    best = frame
                if len(legal_moves(before)) > 1:
                    last_choice = frame
    expected = episode["score"], episode["max_tile"], True
    actual = game.score, max(map(max, game.board)), game.done
    if actual != expected:
        raise ValueError(f"seed {seed}: (score, max tile, terminal) {actual} != {expected}")
    for frame in (best, last_choice):
        if frame:
            frames[frame[0]] = frame
    if frames:
        print(f"seed {seed}  score {game.score}  moves {len(actions)}")
        for i in sorted(frames):
            show(*frames[i])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path)
    parser.add_argument("--seed", type=int, help="verify only this seed")
    parser.add_argument("--move", type=int, nargs="+", default=[],
                        help="zero-based move indices, e.g. 0 -1 for first and last")
    parser.add_argument("--highlights", action="store_true",
                        help="inspect the largest gain and last move with alternatives")
    args = parser.parse_args()
    if (args.move or args.highlights) and args.seed is None:
        parser.error("specify --seed for inspection")
    episodes = json.loads(args.trial.read_text())["episodes"]
    if args.seed is not None:
        episodes = [ep for ep in episodes if ep["seed"] == args.seed]
    if not episodes:
        parser.error("no matching episodes")
    for episode in episodes:
        replay(episode, args.move, args.highlights)
    print(f"Verified {len(episodes)} complete games.")


if __name__ == "__main__":
    main()
