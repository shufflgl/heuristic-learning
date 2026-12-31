# Evidence index (JSONL)

Write one JSON object per line to `hl-events.jsonl` in the experiment root. IDs are unique strings. Each event has a nonempty unique `id`, a `type`, and an `artifacts` object mapping immutable experiment-relative file paths to SHA-256 hex strings. Save copies of changing files at unique paths before logging them. Do not log mutable paths that will be rewritten. File hashes are required for all event types. Use ordinary JSON, not a markdown table.

Events in order:

| type | Required fields | Meaning |
| --- | --- | --- |
| protocol | artifacts | Frozen task, environment/evaluator, split, budget |
| prior | artifacts | Prior knowledge and initial design |
| baseline | artifacts | Zero-feedback policy snapshot |
| result | policy, split, artifacts | Scored evaluation of earlier baseline or candidate; split is dev |
| hypotheses | ideas, artifacts | Array of at least five objects: id, mechanism, source, disagreement, prediction, probe, reject |
| candidate | parent, hypothesis, purpose, structural, based_on, artifacts | Earlier baseline/candidate ID; registered hypothesis ID; purpose explore/simplify/ablate; structural boolean; based_on earlier decision ID or null for an initial candidate |
| decision | results, outcome, substantive, rationale, artifacts | Earlier result IDs; outcome keep/revise/combine/reject; substantive boolean; evidence-linked rationale |
| final | policy, comparison, artifacts | Previously evaluated selected policy ID (baseline permitted if it wins); comparison object with baseline and final earlier development result IDs; frozen output files (must include the selected policy snapshot's runtime artifact hashes); last event |

Only development evaluations are allowed in this log; independent evaluation is a separate record/task. Auxiliary exploratory hypotheses may be appended to ideas documents without replacing the initial five; use a new hypotheses event to register them before testing. Each such event must contain at least one fully specified new hypothesis; the initial event requires five.

Example candidate event (replace all placeholders with actual values and hashes):

```json
{"id":"c1","type":"candidate","parent":"b0","hypothesis":"h1","purpose":"explore","structural":true,"based_on":null,"artifacts":{"trials/policies/c1.py":"<actual SHA-256>"}}
```

Example final event:

```json
{"id":"f0","type":"final","policy":"c1","comparison":{"baseline":"r0","final":"r1"},"artifacts":{"policy.py":"<actual SHA-256>","report.md":"<actual SHA-256>"}}
```

Run from the repository root:

```bash
python3 .agents/skills/explore-policy/scripts/check_run.py experiments/<slug>
```

Exit status 0 certifies structural evidence completeness only. A reviewer must examine whether the hypotheses are actually distinct, experiments comparable, claims accurate, and events truly recorded at the stated stages. The checker is deliberately not a scientific or novelty oracle.
