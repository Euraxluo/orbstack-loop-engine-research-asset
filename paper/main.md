# Orbstack Loop Engine: Verifiable Research Loops for Orbital LLM Scheduling

## Abstract

Orbstack Loop Engine studies satellite-constrained LLM inference scheduling as
a verifiable research loop. The asset connects orbital mechanics, KV-cache
placement, prefill/decode disaggregation, ground-contact delivery latency,
solver-backed mission planning, and claim-boundary auditing. It is packaged as
a Research Network assert so that humans and agents can inspect the paper,
install the skill, rerun the workflow, and verify experiment evidence through a
single repository snapshot.

## Research Contribution

The contribution is a methodology and reusable loop engine rather than a broad
claim that one scheduler dominates all orbital workloads. The loop starts with
baselines, moves through solver replay and real-input gates, and only then
admits autonomous optimizer probes. Each stage records a command, artifact,
acceptance gate, metric, and negative-evidence boundary.

## Evidence Summary

The current manifest reports 10 passed stages. It includes scheduler baselines,
constraint ablations, mission planner portfolio checks, OR-Tools CP-SAT replay,
solver backend triage, real-input scale validation, Starlink one-hour lookahead,
reasoning hybrid probe fallback, orbit-aware KV residency, and contact-aware
delivery latency.

Stage 08 reports a controlled KV split scenario where both `prefill-decode` and
`orbit-kv` reduce E2E p50 latency versus greedy by 59.05%. Stage 09 reports a
controlled contact-delivery scenario where `orbit-kv` beats `prefill-decode` by
93.62% on E2E p50 latency. These are bounded microbenchmark results.

## Claim Boundary

This asset does not claim reasoning-model scheduling quality, because recorded
reasoning tokens remain zero. It does not claim Starlink-scale orbit-KV
superiority, because the positive optimizer evidence is controlled. It does not
claim causal constraint-ablation improvement until the execution loop consumes
ISL, eclipse, and contact constraints more strongly.

## Reuse

Install the bundled `orbstack-loop-engine` skill when an agent needs to produce
or review evidence-bounded orbital LLM scheduling research. The skill enforces
the same discipline used by this asset: no numeric claim without a manifest row,
no solver claim without verifier replay, and no broad generalization from a
controlled scenario.
