# Orbstack Loop Engine

Verifiable research loops for orbital LLM scheduling.

This repository is a Research Network asset created from Codex session
`019eb5cb-807a-7ec1-8ff9-9e636b89fc79`. It packages the real `orbstack`
research work into a publishable assert: paper, skill, workflow, code entry,
experiment evidence, and claim boundaries.

## What Is Inside

- `asset.yaml`: Research Network manifest for Sui/Walrus publication.
- `paper/`: paper PDF, LaTeX source, markdown/html render targets, Word render, bibliography, and figures.
- `skill/orbstack-loop-engine/`: reusable Codex-style skill for running evidence-bounded orbital LLM scheduling research loops.
- `workflow/workflow.yaml`: staged research workflow from baseline to solver replay to contact-aware optimizer evidence.
- `code/research_loop.py`: orchestration script copied from the source research project.
- `experiments/runs/current/`: current loop manifest and human summary.
- `benchmark/benchmark.yaml`: benchmark gates and claim policy.
- `docs/`: source session-derived research loop notes and run log.

## Current Claim Boundary

Allowed claims:

- The loop has a 10-stage manifest with all stages marked passed.
- OR-Tools, HiGHS, and internal BnB are compared through verifier-normalized replay.
- A real Starlink TLE one-hour lookahead has an optimal imported plan in the recorded evidence.
- Controlled stage-08 and stage-09 scenarios show orbit-aware KV/contact placement can beat simpler policies in designed microbenchmarks.

Not claimed:

- No broad Starlink-scale scheduler superiority.
- No reasoning-model quality result, because recorded reasoning tokens are still zero.
- No causal constraint-ablation result until the execution loop consumes those constraints more strongly.

## Validate As A Research Asset

From the Research Network protocol repo:

```bash
npx tsx src/cli.ts validate /Users/echo/project/orbstack-loop-engine-research-asset
npx tsx src/cli.ts package /Users/echo/project/orbstack-loop-engine-research-asset
```

## Re-run The Local Loop

The full source project is still `/Users/echo/project/orbstack`. From that repo:

```bash
rtk python3 scripts/research_loop.py --list
rtk python3 scripts/research_loop.py --dry-run
rtk python3 scripts/research_loop.py --stage 09_contact_residency_delivery --output-dir results/research-loop/rerun-stage09
```

This asset intentionally stores the packaged evidence and skill, not the entire
source worktree with build artifacts.
