---
name: explore-policy
description: Mandatory feedback-driven Heuristic Learning workflow for discovering, testing, evolving, freezing and documenting executable program policies. Use for new HL experiments.
---

# Explore program policies (v2)

This locally authored workflow is inspired by Jiayi Weng's [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/) and [revised explore-policy skill](https://trinkle23897.github.io/beating-neural-nets/prompts/imagenet/6.3/revised/explore-policy/SKILL.md).

Read [protocol.md](protocol.md) and [events.md](events.md) before executing any policy experiment. They define mandatory research gates and a chronological evidence index. Follow task-specific restrictions. Never use external solutions or references unless the task explicitly authorizes them; model prior knowledge is allowed and must be disclosed when recognizable.

## Execute in order

1. **Contract:** freeze task, environment, evaluator, permitted information, budget and splits.
2. **Prior:** register known methods and freeze a reasonable zero-feedback policy before any scored policy feedback. Evaluate it on development data. Preserve this control and code.
3. **Diagnosis:** inspect representative successes and failures; identify which decision or representation lost a critical distinction. Separate observation from hypothesis.
4. **Hypotheses:** register at least five structurally different approaches before testing them. Specify predictions, disagreements, discriminating probes and rejection conditions. At least one tested alternative must challenge a shared structural assumption.
5. **Feedback:** freeze each candidate before its run; perform a controlled experiment; retain raw paired outcomes and failures; decide whether to keep, revise, combine or reject based on evidence. At least two substantive feedback-linked decisions on distinct structural candidates are required. If two consecutive rounds only tune parameters, test a structural alternative next.
6. **Consolidation:** test a simplification or ablation, retain regressions, and compare the final selected candidate with the zero-feedback control on the complete development set under comparable budgets. Prefer evidence over novelty for its own sake; the initial policy may win.
7. **Freeze:** freeze selected runnable code/parameters, document costs, mechanisms, uncertain provenance and limitations, and end exploration. Independent held-out evaluation belongs to a separate task after freeze.

Append events to `hl-events.jsonl` as actions occur, with immutable file artifacts and SHA-256 hashes. Do not retroactively invent hypotheses, runs or evidence. Run from the repository root:

```bash
python3 .agents/skills/explore-policy/scripts/check_run.py experiments/<slug>
```

Only claim a protocol-complete development run if the scientific gates are satisfied and the checker passes. If budget or access prevents completion, report the missing gates as incomplete. A checker pass verifies artifact/index completeness, not unbiased chronology, novelty, or generalization. Keep the original experiment intact when proposing transferable lessons in next-skill.md.
