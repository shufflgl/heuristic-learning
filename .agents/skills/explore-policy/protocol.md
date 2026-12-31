# HL Learning Protocol v2

This protocol is mandatory for new experiments using explore-policy. Existing frozen runs remain historical records; do not retrofit evidence. The task may define stricter rules. No later stage may retroactively change an earlier snapshot.

## Gates

### 0. Establish the contract
Freeze TASK.md, environment, evaluator, metrics, compute/interaction budget, development split, permitted knowledge sources and initial observations. Unit tests may check environment mechanics, but do not run any policy on scored tasks before Gate 1. Hide held-out instances and results from the learning agent. Record file hashes and access restrictions. Start the budget clock at the first policy-design attempt.

### 1. Freeze the prior
Before seeing any empirical policy feedback, declare known or suspected classical methods, source provenance (human prompt, task file, model prior, authorized reference, unknown), and existing knowledge in prior.md. Independently design the strongest reasonable zero-feedback policy; preserve its exact runnable files. Do not simply use a deliberately weak random baseline. Record design budget and hash it before any scored run. If prior feedback was already seen, label the comparison contaminated; do not claim a clean zero-feedback control. A separate blind session is preferable for stronger causal claims.

Run the zero-feedback candidate alongside a naive baseline on development cases. The zero-feedback candidate is the primary control for measuring subsequent improvement. A classical strong baseline is valuable separately, preferably independently implemented and evaluated after freeze under comparable conditions.

### 2. Diagnose from real evidence
Record successful and failed cases; identify a specific decision or representation that treats meaningfully different inputs alike. Separate observations from explanations. Do not attribute knowledge to feedback if it was already present in the prior. Where information is sparse, construct a diagnostic probe.

### 3. Register alternative hypotheses BEFORE testing
Write ideas.md (and preserve its initial snapshot). Propose at least five structurally distinct approaches. For each, record the mechanism, prior/source, concrete disagreement case, expected outcome, discriminating experiment, and rejection criterion. Changing weights, hyperparameters, equivalent solvers or feature size alone does not count as a structural alternative.

Actually implement and test at least one candidate that challenges the dominant baseline assumption, even if it fails. If two consecutive rounds only tune existing parameters, interrupt tuning and test a structural alternative. If the task or remaining budget prevents a gate, stop with an incomplete status and state why.

### 4. Iterate with feedback
For every candidate:
1. Identify its parent and hypothesis, and which observed evidence motivates a change.
2. Freeze runnable code and parameters before evaluating that candidate; record its hash.
3. Perform the smallest discriminating paired experiment under a common resource budget and the development split.
4. Save actual commands, seeds/cases, raw per-case observations/results, aggregate metrics, failures and resource consumption.
5. Record a keep/revise/combine/reject decision citing result IDs, with the next experiment if applicable.

At least two substantive feedback decisions are required before claiming a completed HL exploration: actual structure changes or evidence-based rejection of competing mechanisms. A rename, refactor or parameter-only change does not satisfy this requirement. Improvements are not required; failed hypotheses are legitimate evidence. Keep negative results. Never fabricate or retrospectively invent hypotheses to meet a threshold.

### 5. Consolidate
Perform at least one paired ablation or simplification experiment, checking both scores and regressions. If the candidate fails, retain the working version. Compare the selected candidate and zero-feedback control on the same full development cases with identical evaluator and comparable resource limits. Report performance delta alongside total learning cost and deployment cost. Distinguish algorithm changes from runtime/measurement noise. If baseline and final measurements are not comparable, say so.

### 6. Freeze and hand off
Freeze the chosen evaluated policy, all runtime dependencies and final development protocol; hash the exact artifacts. No more learning changes after freeze. Declare independent evaluation pending unless a separate evaluator genuinely ran hidden cases. The learning task ends here. A separate task may evaluate the frozen candidate, compare classical methods, review sources and assess likely novelty. Held-out results never feed back into this run; fresh evaluation after a new run requires a new blind set.

## Required artifacts
Keep the experiment self-contained:
- TASK.md, protocol.md, prior.md, ideas.md (immutable initial version), immutable policy snapshots under trials/policies/, raw results and trial records under trials/, memory.md, next-skill.md, report.md.
- Include task definition, exact algorithms, evidence for each change, zero-feedback vs final comparison, cost and robustness, known/unknown origins of each mechanism, and failed alternatives in report.md. Clearly distinguish a known method, a new-to-this-run improvement, and unverified field-level novelty.
- Maintain hl-events.jsonl as an append-only chronological evidence index. See [event schema](events.md). Run the checker before declaring completion.
- Do not modify the shared skill during experiments. New transferable lessons are proposals in next-skill.md.

## What this protocol establishes
Versioned artifacts and time-ordered decisions support reproducibility; they cannot prove absence of learned prior knowledge or independently establish chronology if the same agent controls the log. For higher-confidence causal attribution use external timestamps or independent reviewer-controlled checkpoints, blinded controls and novel randomized tasks. Never claim that a program learned on its own if an external coding agent made the updates.
