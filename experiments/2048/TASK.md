# 2048 — Programmatic policy learning

## Research question

How far can a coding agent improve a self-contained, non-neural programmatic decision policy through iterative experimental feedback under a bounded CPU decision budget?

## Task contract

Implement a headless 4×4 number-merging environment. Each valid slide merges equal adjacent tiles at most once per move, adds their merged values to the score, and spawns one tile in a uniformly selected empty cell (2 with probability 0.9, otherwise 4). Initialize with two spawns. End when no legal moves remain.

The policy receives only the current board (immutable 4×4 representation) and returns a direction. The environment must own its seed and internal RNG. No access to future spawns, hidden seed, evaluator internals, external solvers, neural networks, gradient descent, network or LLM calls at runtime. Standard Python is sufficient.

## Evaluation protocol

- Primary metric: mean episode score. Also report median, maximum, maximum-tile distribution, p95 decision latency, invalid move count, and total execution time.
- Begin with a legal random baseline and one simple deterministic programmatic baseline.
- Development seeds: 0–63. Use a common smaller subset for quick probes, and the complete set for finalist comparisons.
- Held-out seeds will be supplied independently by the experiment owner after final policy freeze. Do not generate or use them for development. Mark independent evaluation as pending if they have not been supplied.
- Choose and document a common decision-time limit before exploring; target a 25 ms per-move CPU budget and an explicit cap on search work. Apply the same protocol to candidates and report timeout behavior. Do not silently discard invalid or slow episodes.
- Use paired comparisons on identical seeds. Document the environment implementation, Python version, hardware context and commands.
- A 30-minute exploration budget is the initial target; report actual time and stop earlier if the execution platform requires it.

## Procedure

1. Implement and test the environment, including tricky merge patterns, invalid moves, scoring, spawning and terminal states. Implement an evaluator and freeze the protocol.
2. Run the baselines and inspect failures alongside similar successful states.
3. Before evaluating new candidates, record at least five materially distinct policy hypotheses in ideas.md, their expected behavior, discriminating probes, and rejection criteria. Do not prescribe a winner.
4. Use controlled probes to choose experiments. Explore at least one distinct structural alternative rather than only tuning coefficients. Record at least two feedback-driven changes or rejected hypotheses.
5. Compare finalists on the full development set, attempt simplification, and retest regressions.
6. Freeze the final policy, record its SHA-256, and report actual results and remaining uncertainties. No held-out result may be claimed until independently evaluated.

## Expected artifacts

- environment.py — environment implementation
- policy.py — selected policy with a simple documented callable interface
- evaluate.py — evaluation CLI accepting explicit seeds
- tests/ — environment and policy tests
- ideas.md — initial hypotheses and later decisions
- trials/ — append-only summaries, commands, raw metrics, and selected replay traces
- memory.md — accumulated empirical findings
- next-skill.md — proposed cross-task methodological lesson
- report.md — baseline/final metrics, resource use, ablation evidence, limitations, reproducibility and freeze status

All files and outputs stay inside this directory. Keep the shared skill and other experiments unchanged.
