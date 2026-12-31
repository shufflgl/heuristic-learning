---
name: explore-policy
description: Apply to heuristic-learning experiments where a coding agent iterates executable policies using reproducible evidence, competing hypotheses, and controlled evaluations.
---

# Explore program policies

This locally authored research workflow is inspired by Jiayi Weng's Heuristic Learning and his revised explore-policy skill. [Upstream skill](https://trinkle23897.github.io/beating-neural-nets/prompts/imagenet/6.3/revised/explore-policy/SKILL.md). [Original essay](https://trinkle23897.github.io/learning-beyond-gradients/).

1. Validate the baseline and record the exact task interface and evaluation budget. Retain representative successful and failed trajectories.
2. Cluster mistakes by likely mechanism. For each group, identify the missing distinction in the current decision procedure and separate observations from conjectures.
3. Develop several alternatives that make meaningfully different decisions. For each, predict a case where its behavior differs from the baseline and specify what result would count against the hypothesis.
4. Use the cheapest controlled experiment that can discriminate between alternatives. Compare solutions on the same cases and preserve raw results, improvements and regressions, not just aggregates.
5. If progress consists mostly of tuning the same parameters, inspect the assumptions shared by the candidates. Try a different observation, representation, candidate generation mechanism, or decision algorithm.
6. Decide whether to retain, combine, revise, or abandon each candidate based on measured evidence. When two changes interact, test each separately and jointly.
7. When an improvement is found, attempt to remove redundant complexity and rerun relevant regression cases. Check performance under the actual deployment constraints, not just a simplified probe.
8. Persist hypotheses, commands, feedback, measurements, and decisions. Record a transferable experimental lesson in next-skill.md, including when it should be applied and when it might fail.

Never use held-out data to choose a policy. Freeze the selected implementation and evaluation protocol before independent testing. Follow the experiment's explicit restrictions on algorithms, tools, and budget.
