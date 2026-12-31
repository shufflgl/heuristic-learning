# Trial archive

Run commands from the parent directory (experiments/2048). Files use increasing trial numbers. Never overwrite an old run. Each JSON includes the exact invocation, hashes of the top-level policy module, environment and evaluator, aggregate statistics and an entry for each game. The archive hash list additionally covers shared imports. CPU samples are summarized per episode and pooled during evaluation. Individual timings are kept only for incidents. Wall seconds exclude writing the JSON.

Rows contain an integer seed and a complete string of executed actions in LRUD notation. Replay uses the environment RNG only. It verifies actual scores even if repeating the policy later encounters different timing. Example commands:

```sh
python3 replay.py trials/21_root.json --seed 3 --move 349
python3 replay.py trials/26_equal.json --seed 20 --highlights
python3 compare.py trials/25_expect.json trials/26_equal.json
python3 verify.py
```

Use the JSON command with a new output filename to repeat a run. Keep Python and the protocol fixed. A range such as 0-7 is inclusive. For paired comparisons compare.py uses all seeds of the smaller trial, requiring the other run to include them all.
