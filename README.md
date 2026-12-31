# Heuristic Learning

An experimental research repository exploring programmatic policies improved by coding agents through empirical feedback.

Inspired by Jiayi Weng's [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/) and [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/).

## Structure

- `.agents/skills/explore-policy/`: shared experimental method for Codex.
- `experiments/`: one self-contained directory per experiment.
- `AGENTS.md`: repository-wide research protocol.

## Experiments

| Experiment | Objective | Status |
| --- | --- | --- |
| [2048](experiments/2048/TASK.md) | Maximize score under controlled CPU decision budgets | Ready to start |

Each experiment owns its environment, policies, evaluation, tests, trial history, and report. Shared methodological insights can be proposed separately without changing the original experimental record.

## Running an experiment in Codex Cloud

Connect this repository to a Codex Cloud environment, select its default branch, and start a task with:

> Use $explore-policy. Read AGENTS.md and experiments/2048/TASK.md, then carry out the experiment end-to-end in experiments/2048/. Implement and verify the environment first, run controlled experiments, preserve the trial history, and report the measured results. Leave other experiments and the shared skill unchanged.

No secrets, GPU, or Internet access are required for the first experiment. Python 3.10+ and its standard library are sufficient.
