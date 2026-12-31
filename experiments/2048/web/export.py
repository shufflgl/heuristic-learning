"""Build the static experiment index and verified, per-game replay files."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from environment import Game
from replay import ACTIONS

FULL_TRIALS = {1, 2, 25, 26, 32, 33}
FIELDS = ("seed", "score", "max_tile", "moves", "timeouts")


def frame(game):
    return [game.score, *(tile for row in game.board for tile in row)]


def replay_data(episode):
    """Replay the recorded actions (including fallback moves), never the policy."""
    seed = episode["seed"]
    game = Game(seed)
    frames = [frame(game)]
    actions = episode["actions"]
    for index, code in enumerate(actions):
        if code not in ACTIONS or not game.step(ACTIONS[code]):
            raise ValueError(f"seed {seed}, move {index}: illegal action {code!r}")
        frames.append(frame(game))
    expected = episode["moves"], episode["score"], episode["max_tile"], True
    observed = len(actions), game.score, max(map(max, game.board)), game.done
    if observed != expected:
        raise ValueError(f"seed {seed}: {observed} != {expected}")
    return dict(actions=actions, frames=frames, incidents=episode["incidents"])


def write_json(path, obj):
    path.write_text(json.dumps(obj, separators=(",", ":")), encoding="utf-8")


def export(output):
    trials = ROOT / "trials"
    frozen = (trials / "frozen.sha256").read_text().split()[0]
    if hashlib.sha256((ROOT / "policy.py").read_bytes()).hexdigest() != frozen:
        raise ValueError("policy.py does not match the frozen SHA-256")

    # Select only archived inputs, so new local trials never change the site.
    archive = {}
    for line in (trials / "archive.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith("trials/") and name.endswith(".json"):
            archive[ROOT / name] = digest
    paths = sorted(archive)
    if [int(p.stem.split("_")[0]) for p in paths] != list(range(1, 35)):
        raise ValueError("expected archived trials 01 through 34")

    env_hash = hashlib.sha256((ROOT / "environment.py").read_bytes()).hexdigest()
    replay_dir = output / "replay"
    replay_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for trial_id, path in enumerate(paths, 1):
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != archive[path]:
            raise ValueError(f"{path}: trial archive checksum mismatch")
        data = json.loads(raw)
        if data["sha256"]["environment.py"] != env_hash:
            raise ValueError(f"{path}: environment checksum mismatch")
        if trial_id == 33 and data["sha256"]["policy.py"] != frozen:
            raise ValueError(f"{path}: unexpected final policy")
        rows = data["episodes"]
        if trial_id in FULL_TRIALS:
            if sorted(row["seed"] for row in rows) != list(range(64)):
                raise ValueError(f"{path}: expected seeds 0 through 63")
            for row in rows:
                target = replay_dir / f"{trial_id}-{row['seed']}.json"
                write_json(target, replay_data(row))
        results.append(dict(
            id=trial_id,
            name=path.stem.split("_", 1)[1],
            summary=data["summary"],
            episodes=[{key: row[key] for key in FIELDS} for row in rows],
        ))
    write_json(output / "results.json", dict(trials=results, hash=frozen))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, metavar="OUTPUT_DIR")
    export(parser.parse_args().output)
