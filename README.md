# Heuristic Learning

An experimental research repository exploring programmatic policies improved by coding agents through empirical feedback.

Inspired by Jiayi Weng's [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/) and [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/).

## Structure

- `.agents/skills/explore-policy/`: shared experimental method for Codex, including the [mandatory v2 learning protocol](.agents/skills/explore-policy/protocol.md), [evidence schema](.agents/skills/explore-policy/events.md), and [completion checker](.agents/skills/explore-policy/scripts/check_run.py).
- `experiments/`: one self-contained directory per experiment.
- `AGENTS.md`: repository-wide research protocol.

## Experiments

| Experiment | Objective | Status |
| --- | --- | --- |
| [2048](experiments/2048/TASK.md) | Maximize score under controlled CPU decision budgets | [Frozen policy](experiments/2048/report.md) · [Interactive results](https://shufflgl.github.io/heuristic-learning/2048/) |

The frozen 2048 policy averaged 74,787.56 points across 64 development seeds. Independent evaluation is pending. The [experiment explorer](https://shufflgl.github.io/heuristic-learning/) plots full runs, compares same-seed outcomes and replays the recorded moves. See [site setup](site/README.md) to add a result page or publish an update.

New experiments follow the v2 learning protocol: freeze a zero-feedback policy, register competing hypotheses, test them using development feedback, document decisions and ablation, and freeze before independent review. Previously frozen experiments retain their original protocol and records.

Each experiment owns its environment, policies, evaluation, tests, trial history, and report. Shared methodological insights can be proposed separately without changing the original experimental record.

## Running an experiment in Codex Cloud

For a new experiment, create its task specification and adapt this prompt to its directory. Keep the frozen 2048 results intact.

> Use $explore-policy. Read AGENTS.md and `experiments/<slug>/TASK.md`, then carry out the experiment end-to-end in `experiments/<slug>/`. Follow the mandatory v2 gates and evidence index; freeze a zero-feedback policy before scored feedback, run controlled structural experiments, preserve trial history, run the completeness checker, and report measured results and incomplete gates. Leave other experiments and the shared skill unchanged.

No secrets, GPU, or Internet access are required for the first experiment. Python 3.10+ and its standard library are sufficient.
