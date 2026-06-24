---
name: orbstack-loop-engine
description: Use this skill when an agent needs to run or review an evidence-bounded research loop for orbital LLM scheduling, KV-cache placement, prefill/decode disaggregation, solver-backed mission planning, or satellite contact-window experiments. It turns simulator commands and paper workflows into claim-safe research artifacts.
---

# Orbstack Loop Engine

Use this skill for research tasks where an agent must connect orbital LLM serving ideas to reproducible evidence. The goal is not to write impressive prose first. The goal is to maintain a loop where each claim is backed by a command, artifact, verifier gate, and explicit boundary.

## Inputs

- Research question or hypothesis.
- Source repo path, usually an `orbstack`-style Rust simulation project.
- Scenario files, solver outputs, loop manifest, or paper workflow outputs.
- Optional paper/system anchors such as vLLM, DistServe, Mooncake, Dynamo, SLICE, SatCooper, RotaStellar, OR-Tools, or DTN contact-graph routing.

## Loop Contract

For every stage, record:

1. Hypothesis.
2. Literature or system anchor.
3. Exact command or code path.
4. Output artifact path.
5. Acceptance gate.
6. Extracted metric.
7. Claim boundary.
8. Next hypothesis.

Never upgrade a local microbenchmark into a broad systems claim. If the evidence is a controlled scenario, say it is controlled. If reasoning tokens are zero, block reasoning-model quality claims.

## Workflow

1. Inspect the existing manifest or run log before changing code.
2. Map the requested claim to a stage in the ladder:
   - baseline scheduler comparison;
   - constraint ablation;
   - mission planner portfolio;
   - external CP-SAT solve and replay;
   - solver backend triage;
   - real-input scale gate;
   - Starlink lookahead;
   - reasoning hybrid probe;
   - orbit-aware KV residency;
   - contact-aware delivery latency.
3. Run the smallest command that can produce or refresh evidence.
4. Parse metrics from JSON outputs instead of copying prose summaries.
5. Update paper-facing material only after evidence is present.
6. Write a negative-evidence paragraph when a stage does not support a desired claim.

## Claim Policy

Allowed when evidence exists:

- "This loop produced verifier-normalized solver replay evidence."
- "The stage-09 controlled contact-delivery scenario shows orbit-kv beating prefill-decode."
- "The Starlink lookahead fixture has an imported optimal/feasible plan in this manifest."

Blocked without stronger evidence:

- "Reasoning models schedule better."
- "Orbit-kv is better on Starlink-scale workloads."
- "All orbital constraints causally improve latency."
- "The optimizer is production-ready."

## Output

Produce one or more of:

- updated loop manifest;
- research summary;
- paper section;
- asset manifest update;
- reviewer note with accepted and blocked claims;
- command list for rerunning evidence.

## Quality Gates

- Every numeric claim cites a manifest output or table row.
- Every scheduler improvement states scenario, baseline, metric, and percent or absolute delta.
- Every solver claim distinguishes raw solver status from imported-plan verifier status.
- Every reasoning claim reports reasoning token usage or names the fallback.
- The final prose contains at least one claim boundary section when presenting optimizer results.
