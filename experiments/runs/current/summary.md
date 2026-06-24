# Research Loop Run

- Run id: `research-loop-20260612T073034Z`
- Started: `2026-06-12T07:30:34.635510+00:00`
- Completed: `2026-06-12T07:30:36.931961+00:00`
- Overall status: `passed`

## Stages

| Stage | Tier | Status | Gate | Evidence |
|---|---|---|---|---|
| 00_scheduler_baseline | baseline | passed | command_success_and_output_present | `00-minimal-comparison.json` |
| 01_constraint_ablation | paper-inspired | passed | command_success_and_output_present | `01-starlink-no-isl.json`, `01-starlink-no-eclipse.json`, `01-starlink-no-contact.json` |
| 02_mission_planner_portfolio | paper-inspired | passed | command_success_and_output_present | `02-cae-mission-compare.json` |
| 03_external_cp_sat | paper-inspired | passed | command_success_and_output_present | `03-cae-solve-scenario.json`, `03-cae-ortools.report.json`, `03-cae-ortools.solution.json`, `03-cae-ortools.plan.json` |
| 04_solver_backend_triage | paper-inspired | passed | command_success_and_output_present | `04-cae-solve-scenario.json`, `04-solver-backends.json`, `04-solver-backends.verify.json` |
| 05_real_input_scale | paper-inspired | passed | command_success_and_output_present | `05-scale.json` |
| 06_starlink_lookahead | frontier-reproduction | passed | command_success_and_output_present | `06-starlink-1h.report.json`, `06-starlink-1h.solution.json`, `06-starlink-1h.plan.json` |
| 07_reasoning_hybrid_probe | autonomous-research | passed | command_success_and_reasoning_tokens_or_documented_fallback_present | `07-reasoning-hybrid-probe.json` |
| 08_orbit_kv_residency | autonomous-optimizer | passed | command_success_prefill_decode_trace_orbit_kv_trace_and_split_latency_gain_present | `08-kv-split-inspection.json`, `08-kv-split-comparison.json`, `08-starlink-orbit-kv-smoke.json` |
| 09_contact_residency_delivery | autonomous-optimizer | passed | command_success_contact_delivery_orbit_kv_beats_prefill_decode | `09-contact-residency-inspection.json`, `09-contact-residency-comparison.json` |

## Literature Progression

Every improved scheme must name the paper or system idea it implements, reproduces, or adapts before the loop may claim a new optimization result.

| Stage | Tier | Paper/system basis |
|---|---|---|
| 00_scheduler_baseline | baseline | vLLM/PagedAttention: KV-cache-aware serving baseline; Mooncake/DistServe: prefill-decode separation motivates later stages |
| 01_constraint_ablation | paper-inspired | SLICE and SatCooper style satellite/ground inference constraints; Standard systems ablation methodology for isolating constraint value |
| 02_mission_planner_portfolio | paper-inspired | RotaStellar-style orbital compute mission DAG planning; Classical earliest-feasible and cost-aware scheduling baselines |
| 03_external_cp_sat | paper-inspired | Google OR-Tools CP-SAT interval/cumulative scheduling model; External solver certificate as a small-instance quality anchor |
| 04_solver_backend_triage | paper-inspired | MILP/CP-SAT backend comparison for solver-quality calibration; Verifier-normalized objective comparison across backends |
| 05_real_input_scale | paper-inspired | Benchmark scaling methodology over fixed real TLE evidence; CP-SAT bounded solve reports for reproducible operational loads |
| 06_starlink_lookahead | frontier-reproduction | Rolling-horizon scheduling for dynamic resource-constrained systems; Real Starlink TLE fixture as an orbit-aware evidence source |
| 07_reasoning_hybrid_probe | autonomous-research | Reasoning-model scheduler as the project research contribution; Hybrid feasibility-filter plus reasoning-ranker from paper outline |
| 08_orbit_kv_residency | autonomous-optimizer | Novelty-check target: orbit-aware KV residency plus prefill/decode routing; Mooncake/Dynamo KV-centric serving adapted to contact/ISL/eclipse constraints; DistServe-style prefill/decode disaggregation under heterogeneous nodes |
| 09_contact_residency_delivery | autonomous-optimizer | DistServe/Mooncake prefill-decode disaggregation as the paper baseline; Delay-tolerant networking contact-graph routing: future contact plans affect delivery latency; Project-specific orbit-aware KV residency with ground-contact delivery latency |

## Key Optimizer Findings

- `08-kv-split-comparison.json`: orbit-kv e2e p50 306509.532 ms vs greedy 748514.724 ms, delta 442005.192 ms (59.05%).
- `08-kv-split-comparison.json`: prefill-decode e2e p50 306509.532 ms vs greedy 748514.724 ms, delta 442005.192 ms (59.05%).
- `09-contact-residency-comparison.json`: orbit-kv e2e p50 240715.287 ms vs greedy 3977981.391 ms, delta 3737266.104 ms (93.95%).
- `09-contact-residency-comparison.json`: prefill-decode e2e p50 3774923.823 ms vs greedy 3977981.391 ms, delta 203057.567 ms (5.10%).
- `09-contact-residency-comparison.json`: orbit-kv e2e p50 240715.287 ms vs prefill-decode 3774923.823 ms, delta 3534208.536 ms (93.62%).

## Autonomous Next Hypotheses

1. Orbit-aware KV residency: keep KV blocks near future decode windows by pricing ISL/contact forecast risk.
2. Eclipse risk pricing: add a shadow-entry penalty to CP-SAT and compare against hard power throttling.
3. Solver-pruned reasoning ranker: ask a model to rank only verifier-feasible candidates and repair invalid choices.
4. Rolling-horizon bound predictor: learn when a short lookahead is enough from model dimensions, gap, and contact density.
5. Robust TLE/contact scheduling: add uncertainty margins and compare accepted plan degradation under perturbed ephemerides.
