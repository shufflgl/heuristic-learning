#!/usr/bin/env python3
"""Check structural completeness and immutable artifacts of a v2 HL run."""
import hashlib
import json
from pathlib import Path
import sys


def check(root):
    root = Path(root).resolve()
    events = {}
    ideas = set()
    policies = {}
    results = {}
    substantive = set()
    substantive_policies = set()
    explored = set()
    ablations = set()
    done = []
    final = False

    def need(cond, msg):
        if not cond:
            raise ValueError(msg)

    def earlier(event_id, kind):
        need(event_id in events and events[event_id]["type"] == kind,
             f"expected earlier {kind} event: {event_id}")

    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())

    with (root / "hl-events.jsonl").open() as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                e = json.loads(line)
                k, eid = e["type"], e["id"]
                need(not final, "events after final freeze")
                need(nonempty(eid) and eid not in events, "duplicate or empty id")
                artifacts = e["artifacts"]
                need(isinstance(artifacts, dict) and artifacts,
                     "missing artifact hashes")
                for rel, expected in artifacts.items():
                    p = (root / rel).resolve()
                    need(p.is_relative_to(root) and not Path(rel).is_absolute(),
                         f"artifact outside experiment: {rel}")
                    need(p.is_file(), f"missing artifact: {rel}")
                    need(hashlib.sha256(p.read_bytes()).hexdigest() == expected,
                         f"artifact hash mismatch: {rel}")
                if k in ("protocol", "prior", "baseline"):
                    expected = ["protocol", "prior", "baseline"]
                    need(len(done) < 3 and k == expected[len(done)],
                         "protocol, prior, baseline must be the first three events")
                    done.append(k)
                    if k == "baseline":
                        policies[eid] = e
                else:
                    need(len(done) == 3, "baseline must be frozen first")
                    if k == "result":
                        p = e["policy"]
                        need(p in policies, "result before policy freeze")
                        need(e["split"] == "dev", "only development results permitted")
                        results[eid] = p
                        if policies[p].get("purpose") in ("simplify", "ablate"):
                            ablations.add(p)
                        if policies[p].get("structural") and policies[p].get("purpose") == "explore":
                            explored.add(p)
                    elif k == "hypotheses":
                        xs = e["ideas"]
                        need(any(policies[p]["type"] == "baseline" for p in results.values()),
                             "evaluate baseline before registering feedback hypotheses")
                        need(isinstance(xs, list) and len(xs) >= (1 if ideas else 5),
                             "initial registration requires five hypotheses")
                        for h in xs:
                            need(all(nonempty(h.get(f)) for f in
                                     ("id", "mechanism", "source", "disagreement",
                                      "prediction", "probe", "reject")),
                                 "hypothesis fields missing")
                            need(h["id"] not in ideas, "duplicate hypothesis id")
                            ideas.add(h["id"])
                    elif k == "candidate":
                        need(e["parent"] in policies, "unknown parent policy")
                        need(e["hypothesis"] in ideas, "unregistered hypothesis")
                        need(e["purpose"] in ("explore", "simplify", "ablate"),
                             "invalid purpose")
                        need(type(e["structural"]) is bool, "structural must be boolean")
                        if e["based_on"] is not None:
                            earlier(e["based_on"], "decision")
                        elif any(p["type"] == "candidate" for p in policies.values()):
                            # Multiple first-round candidates may share the same baseline.
                            need(policies[e["parent"]]["type"] == "baseline",
                                 "later child must cite a feedback decision")
                        policies[eid] = e
                    elif k == "decision":
                        rs = e["results"]
                        need(isinstance(rs, list) and rs and all(r in results for r in rs),
                             "decision lacks earlier measured results")
                        need(e["outcome"] in ("keep", "revise", "combine", "reject"),
                             "invalid decision")
                        need(type(e["substantive"]) is bool and nonempty(e["rationale"]),
                             "decision needs rationale and substantive flag")
                        if e["substantive"]:
                            structural_policies = {results[r] for r in rs
                                                   if policies[results[r]].get("structural")}
                            if structural_policies:
                                substantive.add(eid)
                                substantive_policies.update(structural_policies)
                    elif k == "final":
                        p = e["policy"]
                        comp = e["comparison"]
                        b, f = comp["baseline"], comp["final"]
                        need(b in results and f in results, "missing comparison results")
                        need(p in policies and results[f] == p and
                             policies[results[b]]["type"] == "baseline",
                             "comparison must identify the baseline and chosen policy")
                        need(set(policies[p]["artifacts"].values()) <= set(artifacts.values()),
                             "final freeze must contain exact selected runtime artifact hashes")
                        need(len(ideas) >= 5 and explored and ablations,
                             "requires five hypotheses, structural exploration and ablation/simplification results")
                        need(len(substantive) >= 2 and len(substantive_policies) >= 2,
                             "requires two substantive evidence-backed decisions on distinct structural candidates")
                        final = True
                    else:
                        raise ValueError(f"unknown event type: {k}")
                events[eid] = e
            except (ValueError, KeyError, TypeError, AttributeError) as exc:
                raise ValueError(f"line {line_no}: {exc}") from exc
    need(final, "no final freeze; run incomplete")
    return len(events)


def main():
    if len(sys.argv) != 2:
        print("Usage: check_run.py EXPERIMENT_DIR", file=sys.stderr)
        return 2
    try:
        count = check(sys.argv[1])
    except (OSError, ValueError) as exc:
        print(f"INCOMPLETE: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: {count} events; structural evidence and hashes checked. Scientific review still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
