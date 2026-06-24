# Research Flow Run Log

This log records the project-side handoff between the local Rust research loop
and the external `research-flow-orchestrator` skill. Generated workflow artifacts
remain in the skill evidence directory and should not be manually edited.

## 2026-06-11 / 2026-06-12 Run

- Skill root:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator`
- Run key: `orbital_llm_research_loop`
- Workflow id: `9f2772f6c3dc48999adb235d9c210beb`
- Template: `full_pipeline`
- Final workflow status: `completed`
- Final summary gate: `deep_ok=true`
- Completed skill steps: `research-lit`, `idea-creator`, `novelty-check`,
  `research-review`, `research-refine-pipeline`, `experiment-bridge`,
  `paper-plan`, `paper-figure-drawio`, `paper-write`, `paper-compile`,
  `auto-paper-improvement-loop`
- Skill workspace:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_codex_run/workspaces/9f2772f6c3dc48999adb235d9c210beb`
- Final summary:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_codex_run/deep-orbital_llm_research_loop-final-summary.json`
- Final PDF draft:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_codex_run/workspaces/9f2772f6c3dc48999adb235d9c210beb/paper/main.pdf`
- PDF metadata: 9 pages, 176,256 bytes.
- Final report:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/reports/deep-orbital_llm_research_loop-codex-run-summary.md`

## 2026-06-12 Stage 09 Evidence Bridge

- Skill root:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator`
- Run key: `orbital_llm_research_loop_stage09_bridge`
- Workflow id: `a093b46c1c0e427f9edda55cbf5ae64b`
- Template: `experiment_bridge`
- Final workflow status: `completed`
- Final summary gate: `deep_ok=true`
- Completed skill steps: `experiment-bridge`
- Skill workspace:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_bridge_codex_run/workspaces/a093b46c1c0e427f9edda55cbf5ae64b`
- Final summary:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_bridge_codex_run/deep-orbital_llm_research_loop_stage09_bridge-final-summary.json`
- Final report:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/reports/deep-orbital_llm_research_loop_stage09_bridge-codex-run-summary.md`
- Primary outputs:
  `experiment_results.md` (11,037 bytes) and
  `figures/experiment_data.json` (31,265 bytes).
- Generated figures:
  `stage08_kv_split_e2e.{png,pdf}`,
  `stage09_contact_delivery_e2e.{png,pdf}`,
  `solver_verifier_objective.{png,pdf}`.

This bridge consumed the current project-local `results/research-loop/current`
manifest with 10/10 stages passed. It is now the paper-facing evidence source
for stage 08 and stage 09 optimizer claims. The claim boundary remains bounded:
stage 09 proves an opt-in controlled contact-delivery microbenchmark where
`orbit-kv` beats `prefill-decode`; it does not prove Starlink-scale or real-TLE
generalization.

## 2026-06-12 Stage 09 Full Paper

- Skill root:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator`
- Run key: `orbital_llm_research_loop_stage09_paper`
- Workflow id: `3bd6e3ded31b454080ee480d424f9808`
- Template: `full_pipeline`
- Final workflow status: `completed`
- Final summary gate: `deep_ok=true`
- Completed skill steps: `research-lit`, `idea-creator`, `novelty-check`,
  `research-review`, `research-refine-pipeline`, `experiment-bridge`,
  `paper-plan`, `paper-figure-drawio`, `paper-write`, `paper-compile`,
  `auto-paper-improvement-loop`
- Skill workspace:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_paper_codex_run/workspaces/3bd6e3ded31b454080ee480d424f9808`
- Final summary:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_paper_codex_run/deep-orbital_llm_research_loop_stage09_paper-final-summary.json`
- Final report:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/reports/deep-orbital_llm_research_loop_stage09_paper-codex-run-summary.md`
- Final PDF:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_paper_codex_run/workspaces/3bd6e3ded31b454080ee480d424f9808/paper/main.pdf`
- PDF metadata: 9 pages, 248,035 bytes.
- Key generated figures:
  `stage08_split_latency.{png,pdf}`,
  `stage09_contact_latency.{png,pdf}`,
  `energy_latency_tradeoff.{png,pdf}`,
  `solver_verifier_objectives.{png,pdf}`,
  `contact_residency_architecture.{png,pdf}`,
  `scheduler_architecture.{png,pdf,drawio}`, and
  `research_loop_workflow.{png,pdf,drawio}`.

This full-pipeline run folded stage 08 and stage 09 into the manuscript while
preserving the claim boundary. The paper states that stage 08 ties
`prefill-decode` and stage 09 is an opt-in controlled DTN/contact-graph-routing
microbenchmark; it does not claim reasoning-model quality, Starlink-scale
contact-delivery generality, or real-TLE robustness.

## Local Evidence Loop

- Manifest: `results/research-loop/current/manifest.json`
- Summary: `results/research-loop/current/summary.md`
- Run id: `research-loop-20260612T073034Z`
- Merged from: `research-loop-20260612T014341Z`
- Status: `passed`
- Stages passed: 10/10

| Stage | Status | Main evidence |
|---|---|---|
| `00_scheduler_baseline` | passed | `00-minimal-comparison.json` |
| `01_constraint_ablation` | passed | `01-starlink-no-*.json` |
| `02_mission_planner_portfolio` | passed | `02-cae-mission-compare.json` |
| `03_external_cp_sat` | passed | `03-cae-ortools.report.json` |
| `04_solver_backend_triage` | passed | `04-solver-backends.json`, `04-solver-backends.verify.json` |
| `05_real_input_scale` | passed | `05-scale.json` |
| `06_starlink_lookahead` | passed | `06-starlink-1h.report.json` |
| `07_reasoning_hybrid_probe` | passed | `07-reasoning-hybrid-probe.json` |
| `08_orbit_kv_residency` | passed | `08-kv-split-comparison.json`, `08-starlink-orbit-kv-smoke.json` |
| `09_contact_residency_delivery` | passed | `09-contact-residency-comparison.json` |

Key positive evidence:

- OR-Tools small resolved CAE model: status `optimal`, objective/bound `57.869`,
  gap `0.0`, fingerprint
  `sha256:9950b8fe25f49b67ddcfbe8b22d322ff85d54d3488ca64cda38b63bb49909edc`.
- Real-input scale gate: accepted `true`, 24 tasks, 3 satellites, 6/6 gates
  passed, fingerprint
  `sha256:7c53947557326f3a3879f9012217fbd686103fb092bfb03f8268413ccf0d3785`.
- Starlink one-hour lookahead: status `optimal`, objective/bound `5.523`,
  gap `0.0`, 12 satellites, fingerprint
  `sha256:61c3da22e57acadccee719fa7da17430b6bd3193b3ffde80b1ff0a57efe85e8c`.
- Solver backend triage replayed OR-Tools, HiGHS, and internal BnB through
  verifier-normalized imported-plan fields.
- Controlled phase-split benchmark: `kv_residency_split_3sat` has 3 active
  initial ISLs and heterogeneous cache/compute resources. The paper-inspired
  `prefill-decode` baseline emits `prefill-decode-schedule-trace/v1`, evaluates
  6 candidates, selects 1 split prefill/decode assignment, and improves E2E p50
  over greedy from `748514.7240766666` ms to `306509.53224648` ms, a `59.05%`
  reduction. `orbit-kv` emits `orbit-kv-schedule-trace/v1`, also evaluates 6
  candidates and selects 1 split assignment, matching the same E2E p50 while
  recording residency score `0.7176336328644725`.
- Controlled contact-delivery benchmark: `contact_residency_split_3sat` has 3
  active initial ISLs and 2 forecast contact windows. With
  `ORBITAL_INCLUDE_CONTACT_DELIVERY_LATENCY=1`,
  `prefill-decode` selects the lower-compute-latency decode node without ground
  contact and reports E2E p50 `3774923.8233076115` ms. `orbit-kv` selects the
  contact-rich decode/KV node, reports E2E p50 `240715.28695854076` ms, and
  beats `prefill-decode` by `3534208.5363490707` ms (`93.62%`).

Current negative or non-claim evidence:

- The scheduler-comparison runs still have SLO violation rates near 1.0, so
  they are capacity-stress baselines rather than improved-scheduler evidence.
- Constraint ablations currently produce identical reported metrics across
  disabled ISL, eclipse, and contact variants; the execution loop needs stronger
  per-time-step constraint consumption before causal claims are safe.
- `reasoning_tokens_used` remains 0 in the reasoning/hybrid probe, so reasoning
  model quality has not yet been demonstrated.
- The CAE mission planner portfolio correctly reports infeasible planners before
  `solve-scenario` materializes a resolved scenario; use this as artifact-path
  validation evidence, not as performance improvement evidence.
- The phase-split and contact-delivery improvements are controlled
  microbenchmarks. The contact-delivery result depends on the opt-in
  `ORBITAL_INCLUDE_CONTACT_DELIVERY_LATENCY=1` metric path, and the Starlink
  smoke still matches the overloaded greedy-like regime. Do not generalize the
  59.05% or 93.62% reductions to large real-TLE workloads yet.

## Skill Output

`research-lit` produced:

- `literature_review.md` (15,757 bytes)
- `references.bib`

The review explicitly supports the conservative claim ladder:

1. establish benchmark and baseline scheduler comparison;
2. reproduce paper-inspired solver/disaggregation baselines;
3. report solver evidence through imported-plan verifier fields;
4. only then introduce autonomous orbital KV, eclipse-risk, and reasoning-ranker
   policies.

`idea-creator` produced:

- `IDEA_REPORT.md` (13,833 bytes)

The strongest working paper idea is not "LLMs plan satellites better." It is a
baseline ladder and methodology for orbital LLM serving: modern LLM serving
state, orbital contact/power/ISL constraints, and solver-normalized verifier
evidence. The report keeps reasoning-model quality out of the allowed claim set
until a run records nonzero reasoning tokens.

`novelty-check` produced:

- `novelty_check_report.md` (15,740 bytes)

The novelty verdict is conservative:

- Allowed now: reproducible research loop, real CLI/JSON evidence, baseline
  scheduler comparison, external solver import and verification, backend triage
  through normalized verifier fields, real-input scale gate, and bounded
  Starlink lookahead.
- Allowed after the latest local loop update: a bounded phase-split improvement
  from both `prefill-decode` and `orbit-kv` over greedy on
  `kv_residency_split_3sat`, plus a bounded contact-delivery result where
  `orbit-kv` beats `prefill-decode` on `contact_residency_split_3sat`.
- Not allowed yet: reasoning-model quality, Starlink-scale orbit-KV
  improvement, or broad causal latency improvement from orbital constraint
  handling.
- Next implementation target: make orbit-KV gains survive realistic
  non-co-located ephemerides, real-TLE contact windows, and eclipse/power
  dynamics.

`research-review` produced:

- `review_report.md` (12,593 bytes)

The review keeps the same major-revision stance: the project is strong as a
benchmark and verifier methodology, but scheduler-improvement claims require a
new optimizer plus discriminative rerun evidence. It recommends implementing
orbit-aware KV residency, preserving baseline tables, and making constraint
ablations sensitive before claiming causal gains.

`research-refine-pipeline` produced:

- `refine-logs/FINAL_PROPOSAL.md` (12,775 bytes)
- `refine-logs/EXPERIMENT_PLAN.md` (13,564 bytes)

The refined thesis frames the work as verifiable orbital LLM serving and keeps
the current claim set to reproducible research-loop evidence, conservative
baseline ladder, and verifier-normalized solver replay.

`experiment-bridge` produced:

- `experiment_results.md` (11,341 bytes)
- `figures/experiment_data.json` (34,960 bytes)
- paper figures for baseline latency/energy and solver replay comparison

`paper-plan`, `paper-figure-drawio`, `paper-write`, `paper-compile`, and
`auto-paper-improvement-loop` produced a clean full-pipeline paper draft:

- `PAPER_PLAN.md` (17,779 bytes)
- `paper/main.tex` (30,057 bytes)
- `paper/main.pdf` (176,256 bytes, 9 pages)
- `paper/PAPER_IMPROVEMENT_LOG.md` (7,750 bytes)
- additional PDF/PNG figures:
  `orbital_llm_system_architecture`,
  `research_loop_evidence_ladder`,
  `solver_replay_verifier_pipeline`

The final workflow summary reports all deep gates true: workflow completed,
all required outputs present, real runner metadata present, `.pyd` primary-size
contracts passed, substantive figures/results/paper present, and PDF
substantive.

## Paper-Inspired Phase-Split Baseline

Implemented scheduler: `prefill-decode`.

Code entry points:

- `crates/scheduler/src/prefill_decode.rs`
- CLI aliases: `prefill-decode`, `prefill_decode`, `phase-split`, `phase_split`
- Research loop stage: `08_orbit_kv_residency`

Policy summary:

- follows DistServe/Mooncake-style prefill/decode disaggregation;
- chooses prefill and decode/KV-cache nodes per request;
- requires active ISL for split prefill/decode placements;
- minimizes current estimated prefill compute, KV transfer, and decode compute
  latency;
- emits `prefill-decode-schedule-trace/v1` for replayable baseline analysis.

Controlled split evidence:

- `kv_residency_split_3sat`: greedy E2E p50 `748514.7240766666` ms;
  `prefill-decode` E2E p50 `306509.53224648` ms; delta
  `442005.19183018664` ms; improvement ratio `0.5905096821915212`.
- Trace fields: 6 candidates, 1 selected assignment, 1 split assignment,
  estimated KV transfer `0.268435456` GB / `21.47483648` ms.

## First Autonomous Optimizer

Implemented scheduler: `orbit-kv`.

Code entry points:

- `crates/scheduler/src/orbit_kv.rs`
- CLI aliases: `orbit-kv`, `orbit_kv`, `kv-orbit`
- Research loop stage: `08_orbit_kv_residency`

Policy summary:

- chooses prefill, decode, and KV-cache placement per request;
- keeps KV on the decode node for residency;
- requires an active ISL link for split prefill/decode placements;
- rewards effective compute, memory slack, active ISL degree, upcoming ground
  contact, and power margin;
- penalizes KV transfer time and eclipse risk;
- emits `orbit-kv-schedule-trace/v1` for replayable score analysis.

Controlled split evidence:

- `kv_residency_split_3sat`: greedy E2E p50 `748514.7240766666` ms;
  `orbit-kv` E2E p50 `306509.53224648` ms; delta
  `442005.19183018664` ms; improvement ratio `0.5905096821915212`.
- Trace fields: 6 candidates, 1 selected assignment, 1 split assignment,
  estimated KV transfer `0.268435456` GB / `21.47483648` ms, average residency
  score `0.7176336328644725`.

Controlled contact-delivery evidence:

- `contact_residency_split_3sat` with
  `ORBITAL_INCLUDE_CONTACT_DELIVERY_LATENCY=1`: `prefill-decode` E2E p50
  `3774923.8233076115` ms; `orbit-kv` E2E p50 `240715.28695854076` ms; delta
  `3534208.5363490707` ms; improvement ratio `0.9362330743014505`.
- `prefill-decode` trace chooses `sat-1 -> sat-2`; `orbit-kv` trace chooses
  `sat-1 -> sat-3`, with average residency score `1.198459667644598`.

Starlink smoke evidence:

- `starlink_slice_12sat`: TTFT p50 `461966.397175`, E2E p50 `606011.067366`,
  SLO violation `0.9993164730006835`, energy `73.75680464402019` kWh.

The Starlink metrics match the current greedy-like overloaded regime. The
project can now claim a controlled phase-split improvement over greedy and a
controlled contact-delivery case where orbit-KV beats the paper-inspired
baseline, but not a broad real-constellation improvement.

## Next Research Step

The external workflow is complete. The next project step is not more paper
plumbing; it is stronger evidence:

1. harden the controlled split/contact result with realistic non-co-located
   ephemerides and time-varying ISL/contact windows;
2. add an eclipse-risk pricing scenario where power constraints, not just
   contact delivery, let `orbit-kv` exceed `prefill-decode`;
3. rerun the external paper workflow after the new evidence is stable;
4. keep reasoning-model claims out until a configured endpoint records nonzero
   reasoning tokens and verifier-valid decisions.
