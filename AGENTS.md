# Heuristic Learning research protocol

Apply the repository skill at `.agents/skills/explore-policy/SKILL.md` to experimental tasks. Read the selected experiment's TASK.md before changing anything. For new runs, also read the mandatory [HL Learning Protocol v2](.agents/skills/explore-policy/protocol.md) and [evidence index schema](.agents/skills/explore-policy/events.md). Existing frozen experiments remain unchanged; never retrofit evidence.

## Experiment isolation

- Each experiment lives in its own directory under `experiments/<slug>/`.
- Keep environment, policy implementations, evaluation, tests, hypotheses, trial logs, and final report inside that directory.
- Work on one experiment at a time. Do not modify another experiment or the shared skill as part of a task.
- Propose transferable methodological changes in the experiment's `next-skill.md` for separate review.
- No credentials or private data; this is a public repository.

## Research integrity

- Define the task, observations, allowed actions, metrics, resource limits, and evaluation protocol before policy search.
- Verify environment correctness with unit tests. Freeze the environment and evaluator once approved for exploration. If a genuine defect is discovered, document it and rerun affected comparisons.
- Search only on development data. Reserve externally selected held-out scenarios/seeds for evaluation of a frozen policy.
- Compare alternatives on identical cases and comparable compute budgets. Report failures, regressions, resource consumption, and actual measurements; never invent results.
- Distinguish proposals, small probes, full evaluations, and conclusions.
- Preserve unsuccessful attempts and versioned policy snapshots where useful.
- Keep runtime programs deterministic given their inputs and explicitly supplied randomness; no runtime LLM or network calls.

## Learning gates

- Record recognizable prior knowledge and freeze a zero-feedback policy before any scored policy feedback.
- Register five structurally different hypotheses before testing; at least one must challenge the dominant assumption, with at least two substantive feedback decisions and one ablation or simplification evaluation.
- Keep an append-only evidence index (`hl-events.jsonl`) and immutable policy snapshots. Run the shared checker before declaring a completed development run.
- Final performance must be compared to the zero-feedback policy on identical development cases with comparable budgets. A strong classical baseline and algorithm provenance review may be completed independently after freeze.
- Independent held-out evaluation comes after freeze, in a separate task. Report incomplete gates, unknown provenance and measurement limitations honestly.

## Deliverables

A completed new experiment should have TASK.md, protocol.md, prior.md, runnable environment and policy, evaluator, unit tests, ideas.md, hl-events.jsonl, immutable policy versions, append-only trial records, memory.md, next-skill.md, report.md, and reproducible commands. Use standard Python tools unless the task requires more.
