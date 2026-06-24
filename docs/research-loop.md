# Research Loop

This project studies satellite-constrained LLM inference scheduling: KV-cache
routing, prefill/decode disaggregation, orbital power/contact/ISL dynamics, and
solver-backed mission planning. The loop below turns that broad problem into a
repeatable sequence of experiments.

The local skill at
`/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator`
is used as the paper/workflow orchestrator. Its `doctor --strict --full` gate is
green on this machine. The project-local loop in `scripts/research_loop.py`
generates the experiment evidence that the skill can consume through
`full_pipeline`, `experiment_bridge`, or `paper_writing`.

## Loop Shape

Each iteration has the same contract:

1. Hypothesis: a concrete claim about latency, throughput, feasibility, energy,
   solver gap, or acceptance gates.
2. Literature anchor: the paper/system idea that the implementation follows.
3. Implementation: a real Rust CLI path or scenario change, not a mock report.
4. Evidence: JSON artifacts under `results/research-loop/<run>/`.
5. Gate: command success, output presence, verifier acceptance, solver gap, or a
   documented fallback.
6. Next idea: a more capable method if the current one is dominated or has a
   clear failure mode.
7. Literature progression: every new optimization scheme must identify the
   paper or system idea it implements, reproduces, or adapts. Once the loop
   reaches the frontier, autonomous policies are allowed, but their traces must
   still say which prior literature they extend and which project-specific
   assumption is new.

## Experiment Ladder

| Stage | Role | Literature anchor | Project command family | Gate |
|---|---|---|---|---|
| `00_scheduler_baseline` | simple baseline | vLLM/PagedAttention KV serving; Mooncake/DistServe motivation | `compare minimal.toml` | report array emitted |
| `01_constraint_ablation` | constraint attribution | SLICE/SatCooper-style satellite/ground inference constraints | `compare starlink_slice.toml --disable-*` | three ablation reports |
| `02_mission_planner_portfolio` | stronger heuristic baseline | RotaStellar-style mission DAG planning | `compare-mission cae_minimal.toml` | planner portfolio report |
| `03_external_cp_sat` | exact/solver anchor | OR-Tools CP-SAT interval and cumulative scheduling | `solve-mission-model --backend ortools-python` | imported plan verifies |
| `04_solver_backend_triage` | backend calibration | MILP/CP-SAT/backend comparison | `solver-backends` + `verify-solver-backends` | normalized verifier fields |
| `05_real_input_scale` | scale gate | fixed real TLE evidence and bounded solve reports | `validate-scale` | accepted scale report |
| `06_starlink_lookahead` | frontier reproduction | model-predictive / rolling-horizon scheduling over real Starlink TLE | bounded `solve-mission-model` | optimal/feasible imported plan |
| `07_reasoning_hybrid_probe` | autonomous research | feasibility-filter plus reasoning-ranker | `compare` with `hybrid-json` prompt format | model tokens or fallback noted |
| `08_orbit_kv_residency` | autonomous optimizer | DistServe/Mooncake phase split plus orbit-aware KV residency | `compare kv_residency_split.toml` + Starlink smoke | prefill-decode trace, orbit-kv trace, split latency gain |
| `09_contact_residency_delivery` | autonomous optimizer | DTN contact-graph routing plus contact-aware KV residency beyond phase split | `compare contact_residency_split.toml` with contact delivery latency | orbit-kv beats prefill-decode |

The ladder intentionally starts from simple greedy/exact-enumeration reports,
then moves to paper-inspired solver and disaggregation ideas, and only then asks
the research system to invent project-specific policies.

## Paper Progression Contract

The loop treats optimization progress as a sequence of increasingly strong
baselines rather than a single invented scheduler. A stage may claim an
improvement only when it has both a reproducible project artifact and an
explicit paper/system anchor:

- serving baseline: vLLM/PagedAttention for KV-cache-aware memory pressure;
- satellite inference constraints: SLICE and SatCooper for space/ground
  collaborative inference pressure;
- mission planning baseline: RotaStellar-style orbital compute DAG planning;
- exact/feasible solver anchor: OR-Tools CP-SAT interval/cumulative scheduling,
  plus HiGHS/internal-BnB calibration through verifier-normalized replay;
- frontier-size reproduction: model-predictive or rolling-horizon scheduling
  over fixed Starlink TLE fixtures;
- phase-split baseline: DistServe, Mooncake, and Dynamo-style prefill/decode
  disaggregation with KV-transfer costs;
- contact-aware extension: delay-tolerant networking contact-graph-routing
  intuition, adapted to decode-node ground-contact delivery latency.

After those anchors are exhausted, the loop can introduce autonomous project
ideas such as orbit-aware KV residency, eclipse-risk pricing, or
solver-pruned reasoning rankers. Those ideas remain bounded claims until a
manifest proves them on the corresponding real-orbit or reasoning-model gate.

## Autonomous Research Directions

Once the solver-backed and Starlink lookahead stages are stable, the next loop
should test ideas that are specific to this project rather than direct paper
reproductions:

1. Orbit-aware KV residency: place or prefetch KV blocks by future decode
   windows, ISL risk, and ground-contact opportunity.
2. Eclipse risk pricing: add a soft penalty for compute that overlaps
   predicted shadow entry, then compare against hard power throttling.
3. Solver-pruned reasoning ranker: generate only verifier-feasible candidate
   triples, let a reasoning model rank them, and repair invalid outputs.
4. Rolling-horizon bound predictor: learn when a one-hour lookahead is enough by
   using model dimensions, contact density, and historical solver gaps.
5. Robust ephemeris scheduling: perturb TLE/contact windows and measure accepted
   plan degradation under uncertainty margins.

Stage 08 now contains both a paper-inspired `prefill-decode` baseline and the
first autonomous optimizer, `orbit-kv`. The baseline follows the
DistServe/Mooncake phase-split idea: choose prefill and decode nodes by current
compute, decode-side KV memory, active ISL reachability, and KV transfer time.
`orbit-kv` adds project-specific scoring for memory slack, active ISL degree,
upcoming ground contact, and eclipse risk. In the controlled heterogeneous KV
split microbenchmark, both policies improve E2E p50 latency over greedy and
emit replayable traces. `orbit-kv` currently matches, but does not exceed, the
paper-inspired phase-split baseline; this is not yet a Starlink-scale or
reasoning-model quality claim.

Stage 09 adds an opt-in delivery-latency experiment with
`ORBITAL_INCLUDE_CONTACT_DELIVERY_LATENCY=1`. In that scenario,
`prefill-decode` chooses the lower-compute-latency decode node but must wait for
ground contact, while `orbit-kv` chooses the contact-rich residency node. This
is the first local loop evidence where the autonomous orbit-aware policy beats
the paper-inspired phase-split baseline. The method is inspired by
contact-graph-routing style DTN planning: future delivery contacts are part of
the route cost, not post-hoc metadata. The result is still a controlled
scenario, not a broad real-TLE or Starlink-scale claim.

## Running The Local Loop

List stages:

```bash
rtk python3 scripts/research_loop.py --list
```

Dry-run the full ladder:

```bash
rtk python3 scripts/research_loop.py --dry-run
```

Run the lightweight first stage:

```bash
rtk python3 scripts/research_loop.py \
  --stage 00_scheduler_baseline \
  --output-dir results/research-loop/smoke
```

Merge a newly rerun stage into an existing manifest without dropping earlier
stage evidence:

```bash
rtk python3 scripts/research_loop.py \
  --stage 08_orbit_kv_residency \
  --output-dir results/research-loop/current \
  --merge-existing-manifest
```

Run from the solver stages onward and skip unavailable dependencies:

```bash
rtk python3 scripts/research_loop.py \
  --from-stage 03_external_cp_sat \
  --skip-missing-requirements \
  --continue-on-fail \
  --output-dir results/research-loop/solver-pass
```

Every non-dry run writes:

- `manifest.json`: machine-readable stage, command, gate, and metrics evidence.
- `summary.md`: human-readable loop report and next autonomous hypotheses.

## Using Research Flow Orchestrator

After a loop run has generated evidence, initialize the external skill workflow
from the skill root:

```bash
cd /Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator
uv run researchflow doctor --strict --full
uv run researchflow init \
  --run-key orbital_llm_research_loop \
  --template full_pipeline \
  --title "Orbital LLM Scheduler Research Loop" \
  --source-file /Users/echo/project/orbstack/docs/research/research-loop.md \
  --params-file /Users/echo/project/orbstack/docs/research/research-flow-params.json \
  --runner codex \
  --timeout 7200 \
  --reset
uv run researchflow resume-one --run-key orbital_llm_research_loop --attempts 5
uv run researchflow summarize --run-key orbital_llm_research_loop
```

The skill should consume real loop outputs instead of fabricated tables. If a
quality gate fails, fix the Rust CLI, scenario, prompt assembly, or solver
environment, then rerun the failed stage.

## Completed Paper Workflows

The `orbital_llm_research_loop` workflow completed on 2026-06-12 with
`deep_ok=true`:

- workflow id: `9f2772f6c3dc48999adb235d9c210beb`
- final summary:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_codex_run/deep-orbital_llm_research_loop-final-summary.json`
- final PDF:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_codex_run/workspaces/9f2772f6c3dc48999adb235d9c210beb/paper/main.pdf`
- PDF size/pages: 176,256 bytes / 9 pages
- all deep gates passed, including real runner evidence, required outputs,
  figures, paper source, improvement log, and substantive PDF.

The produced paper is a baseline/verifier-methodology draft. It deliberately
does not claim reasoning-model quality or orbit-KV improvement because it was
compiled before the controlled stage-08 split benchmark, `prefill-decode`
baseline, and stage-09 contact-delivery result entered the main manifest.

The newer `orbital_llm_research_loop_stage09_paper` workflow completed on
2026-06-12 with `deep_ok=true`:

- workflow id: `3bd6e3ded31b454080ee480d424f9808`
- final summary:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_paper_codex_run/deep-orbital_llm_research_loop_stage09_paper-final-summary.json`
- final report:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/reports/deep-orbital_llm_research_loop_stage09_paper-codex-run-summary.md`
- final PDF:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_paper_codex_run/workspaces/3bd6e3ded31b454080ee480d424f9808/paper/main.pdf`
- PDF size/pages: 248,035 bytes / 9 pages
- all deep gates passed, including real runner evidence, required outputs,
  figures, paper source, improvement log, and substantive PDF.

This newer paper folds in the bounded stage-08 and stage-09 evidence. Its claim
boundary remains strict: stage 08 shows both `prefill-decode` and `orbit-kv`
improve over greedy while tying each other; stage 09 shows an opt-in controlled
DTN/contact-graph-routing-inspired microbenchmark where `orbit-kv` beats
`prefill-decode`; neither result is generalized to Starlink-scale workloads or
real-TLE robustness, and reasoning-model quality is still not claimed because
recorded reasoning tokens remain zero.

## Stage 09 Evidence Bridge

The `orbital_llm_research_loop_stage09_bridge` workflow completed on 2026-06-12
with `deep_ok=true`:

- workflow id: `a093b46c1c0e427f9edda55cbf5ae64b`
- template: `experiment_bridge`
- experiment results:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_bridge_codex_run/workspaces/a093b46c1c0e427f9edda55cbf5ae64b/experiment_results.md`
- generated data:
  `/Users/echo/projects/research-flow-orchestrator-clean-20260608-150846/research-flow-orchestrator/assets/evidence/deep_orbital_llm_research_loop_stage09_bridge_codex_run/workspaces/a093b46c1c0e427f9edda55cbf5ae64b/figures/experiment_data.json`
- generated figures:
  `stage08_kv_split_e2e.{png,pdf}`,
  `stage09_contact_delivery_e2e.{png,pdf}`, and
  `solver_verifier_objective.{png,pdf}`.

This bridge consumed the 10/10-passed project manifest and is the current
paper-facing evidence source for the bounded stage-08 and stage-09 optimizer
claims. The later `orbital_llm_research_loop_stage09_paper` full-pipeline run
then folded these results into a complete paper PDF.
