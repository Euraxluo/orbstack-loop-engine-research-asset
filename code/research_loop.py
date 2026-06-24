#!/usr/bin/env python3
"""Run the orbital LLM scheduler research loop.

This is an orchestration layer around the Rust CLI. It does not implement
simulation or solver logic; it records a reproducible ladder of experiments
from simple baselines to solver-backed and frontier hybrid policies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class CommandSpec:
    argv: list[str]
    env: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Stage:
    stage_id: str
    title: str
    tier: str
    paper_basis: list[str]
    hypothesis: str
    commands: list[CommandSpec]
    outputs: list[str]
    requires: list[str] = field(default_factory=list)
    acceptance_gate: str = "command_success_and_output_present"


def stages() -> list[Stage]:
    return [
        Stage(
            stage_id="00_scheduler_baseline",
            title="Greedy/MILP/reasoning scheduler baseline",
            tier="baseline",
            paper_basis=[
                "vLLM/PagedAttention: KV-cache-aware serving baseline",
                "Mooncake/DistServe: prefill-decode separation motivates later stages",
            ],
            hypothesis=(
                "The existing workload and orbital constraints should produce a "
                "stable baseline report before deeper optimization."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/minimal.toml",
                        "--output",
                        "{out}/00-minimal-comparison.json",
                    ]
                )
            ],
            outputs=["{out}/00-minimal-comparison.json"],
        ),
        Stage(
            stage_id="01_constraint_ablation",
            title="Orbit-constraint ablation",
            tier="paper-inspired",
            paper_basis=[
                "SLICE and SatCooper style satellite/ground inference constraints",
                "Standard systems ablation methodology for isolating constraint value",
            ],
            hypothesis=(
                "Removing ISL, eclipse, or contact constraints should expose which "
                "orbital constraint currently dominates the scheduler state."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/starlink_slice.toml",
                        "--disable-isl",
                        "--output",
                        "{out}/01-starlink-no-isl.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/starlink_slice.toml",
                        "--disable-eclipse",
                        "--output",
                        "{out}/01-starlink-no-eclipse.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/starlink_slice.toml",
                        "--disable-contact",
                        "--output",
                        "{out}/01-starlink-no-contact.json",
                    ]
                ),
            ],
            outputs=[
                "{out}/01-starlink-no-isl.json",
                "{out}/01-starlink-no-eclipse.json",
                "{out}/01-starlink-no-contact.json",
            ],
        ),
        Stage(
            stage_id="02_mission_planner_portfolio",
            title="Mission planner portfolio",
            tier="paper-inspired",
            paper_basis=[
                "RotaStellar-style orbital compute mission DAG planning",
                "Classical earliest-feasible and cost-aware scheduling baselines",
            ],
            hypothesis=(
                "A portfolio of heuristic planners gives a stronger operational "
                "baseline than direct request placement alone."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare-mission",
                        "--scenario",
                        "scenarios/cae_minimal.toml",
                        "--output",
                        "{out}/02-cae-mission-compare.json",
                    ]
                )
            ],
            outputs=["{out}/02-cae-mission-compare.json"],
        ),
        Stage(
            stage_id="03_external_cp_sat",
            title="OR-Tools CP-SAT mission solve",
            tier="paper-inspired",
            paper_basis=[
                "Google OR-Tools CP-SAT interval/cumulative scheduling model",
                "External solver certificate as a small-instance quality anchor",
            ],
            hypothesis=(
                "The mission model should be importable from an external CP-SAT "
                "solution and verified by the simulator-side replay checks."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "solve-scenario",
                        "--scenario",
                        "scenarios/cae_minimal.toml",
                        "--preset",
                        "llm-serving",
                        "--output-scenario",
                        "{out}/03-cae-resolved.toml",
                        "--output",
                        "{out}/03-cae-solve-scenario.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "solve-mission-model",
                        "--scenario",
                        "{out}/03-cae-resolved.toml",
                        "--backend",
                        "ortools-python",
                        "--model-output",
                        "{out}/03-cae-ortools.lp",
                        "--solution-output",
                        "{out}/03-cae-ortools.solution.json",
                        "--plan-output",
                        "{out}/03-cae-ortools.plan.json",
                        "--output",
                        "{out}/03-cae-ortools.report.json",
                    ]
                )
            ],
            outputs=[
                "{out}/03-cae-solve-scenario.json",
                "{out}/03-cae-ortools.report.json",
                "{out}/03-cae-ortools.solution.json",
                "{out}/03-cae-ortools.plan.json",
            ],
            requires=["ortools"],
        ),
        Stage(
            stage_id="04_solver_backend_triage",
            title="Solver backend triage and replay",
            tier="paper-inspired",
            paper_basis=[
                "MILP/CP-SAT backend comparison for solver-quality calibration",
                "Verifier-normalized objective comparison across backends",
            ],
            hypothesis=(
                "OR-Tools, HiGHS, and internal BnB should be reported with a common "
                "business-verifier objective before comparing raw solver objectives."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "solve-scenario",
                        "--scenario",
                        "scenarios/cae_minimal.toml",
                        "--preset",
                        "llm-serving",
                        "--output-scenario",
                        "{out}/04-cae-resolved.toml",
                        "--output",
                        "{out}/04-cae-solve-scenario.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "solver-backends",
                        "--scenario",
                        "{out}/04-cae-resolved.toml",
                        "--output-dir",
                        "{out}/04-solver-backends",
                        "--output",
                        "{out}/04-solver-backends.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "verify-solver-backends",
                        "--report",
                        "{out}/04-solver-backends.json",
                        "--output",
                        "{out}/04-solver-backends.verify.json",
                    ]
                ),
            ],
            outputs=[
                "{out}/04-cae-solve-scenario.json",
                "{out}/04-solver-backends.json",
                "{out}/04-solver-backends.verify.json",
            ],
            requires=["ortools"],
        ),
        Stage(
            stage_id="05_real_input_scale",
            title="Real-input scale validation",
            tier="paper-inspired",
            paper_basis=[
                "Benchmark scaling methodology over fixed real TLE evidence",
                "CP-SAT bounded solve reports for reproducible operational loads",
            ],
            hypothesis=(
                "The loop should keep a scale gate that proves generated real-input "
                "mission DAGs remain accepted as task counts grow."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "validate-scale",
                        "--tasks",
                        "24",
                        "--satellites",
                        "3",
                        "--ground-every",
                        "6",
                        "--solver-backend",
                        "ortools-python",
                        "--output-dir",
                        "{out}/05-scale",
                        "--output",
                        "{out}/05-scale.json",
                    ]
                )
            ],
            outputs=["{out}/05-scale.json"],
            requires=["ortools"],
        ),
        Stage(
            stage_id="06_starlink_lookahead",
            title="Bounded Starlink lookahead",
            tier="frontier-reproduction",
            paper_basis=[
                "Model-predictive/rolling-horizon scheduling for dynamic resource-constrained systems",
                "Real Starlink TLE fixture as an orbit-aware evidence source",
            ],
            hypothesis=(
                "A bounded forecast should keep frontier-size constellation models "
                "solvable while preserving real orbital provenance."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "solve-mission-model",
                        "--scenario",
                        "scenarios/starlink_latest_mission.toml",
                        "--backend",
                        "ortools-python",
                        "--model-output",
                        "{out}/06-starlink-1h.lp",
                        "--solution-output",
                        "{out}/06-starlink-1h.solution.json",
                        "--plan-output",
                        "{out}/06-starlink-1h.plan.json",
                        "--output",
                        "{out}/06-starlink-1h.report.json",
                    ],
                    env={
                        "ORBITAL_MISSION_FORECAST_HORIZON_HOURS": "1",
                        "ORBITAL_ORTOOLS_TIME_LIMIT_SECS": "5",
                    },
                )
            ],
            outputs=[
                "{out}/06-starlink-1h.report.json",
                "{out}/06-starlink-1h.solution.json",
                "{out}/06-starlink-1h.plan.json",
            ],
            requires=["ortools", "scenarios/starlink_latest_mission.toml"],
        ),
        Stage(
            stage_id="07_reasoning_hybrid_probe",
            title="Reasoning/hybrid scheduler probe",
            tier="autonomous-research",
            paper_basis=[
                "Reasoning-model scheduler as the project research contribution",
                "Hybrid feasibility-filter plus reasoning-ranker from paper outline",
            ],
            hypothesis=(
                "After solver-backed baselines, the next gain should come from "
                "ranking solver-pruned feasible candidates with a reasoning model. "
                "Without an API endpoint this stage records deterministic fallback."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/starlink_slice.toml",
                        "--output",
                        "{out}/07-reasoning-hybrid-probe.json",
                    ],
                    env={"ORBITAL_REASONING_PROMPT_FORMAT": "hybrid-json"},
                )
            ],
            outputs=["{out}/07-reasoning-hybrid-probe.json"],
            acceptance_gate=(
                "command_success_and_reasoning_tokens_or_documented_fallback_present"
            ),
        ),
        Stage(
            stage_id="08_orbit_kv_residency",
            title="Orbit-aware KV residency scheduler",
            tier="autonomous-optimizer",
            paper_basis=[
                "Novelty-check target: orbit-aware KV residency plus prefill/decode routing",
                "Mooncake/Dynamo KV-centric serving adapted to contact/ISL/eclipse constraints",
                "DistServe-style prefill/decode disaggregation under heterogeneous nodes",
            ],
            hypothesis=(
                "A paper-inspired phase-split baseline and a lightweight "
                "orbit-aware KV policy should both emit replayable score traces "
                "and beat greedy on a discriminative split-prefill scenario "
                "where the fastest prefill node cannot retain the full KV cache."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "inspect-constellation",
                        "--scenario",
                        "scenarios/kv_residency_split.toml",
                        "--output",
                        "{out}/08-kv-split-inspection.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/kv_residency_split.toml",
                        "--output",
                        "{out}/08-kv-split-comparison.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "run",
                        "--scenario",
                        "scenarios/starlink_slice.toml",
                        "--scheduler",
                        "orbit-kv",
                        "--output",
                        "{out}/08-starlink-orbit-kv-smoke.json",
                    ]
                ),
            ],
            outputs=[
                "{out}/08-kv-split-inspection.json",
                "{out}/08-kv-split-comparison.json",
                "{out}/08-starlink-orbit-kv-smoke.json",
            ],
            acceptance_gate="command_success_prefill_decode_trace_orbit_kv_trace_and_split_latency_gain_present",
        ),
        Stage(
            stage_id="09_contact_residency_delivery",
            title="Contact-aware KV residency delivery",
            tier="autonomous-optimizer",
            paper_basis=[
                "DistServe/Mooncake prefill-decode disaggregation as the paper baseline",
                "Delay-tolerant networking contact-graph routing: future contact plans affect delivery latency",
                "Project-specific orbit-aware KV residency with ground-contact delivery latency",
            ],
            hypothesis=(
                "When delivery must wait for decode-node ground contact, orbit-aware "
                "KV residency should beat a pure phase-split baseline that ignores "
                "future contact windows."
            ),
            commands=[
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "inspect-constellation",
                        "--scenario",
                        "scenarios/contact_residency_split.toml",
                        "--output",
                        "{out}/09-contact-residency-inspection.json",
                    ]
                ),
                CommandSpec(
                    [
                        "cargo",
                        "run",
                        "-p",
                        "cli",
                        "--",
                        "compare",
                        "--scenario",
                        "scenarios/contact_residency_split.toml",
                        "--output",
                        "{out}/09-contact-residency-comparison.json",
                    ],
                    env={
                        "ORBITAL_INCLUDE_CONTACT_DELIVERY_LATENCY": "1",
                        "ORBITAL_NO_CONTACT_DELIVERY_PENALTY_MS": "3600000",
                    },
                ),
            ],
            outputs=[
                "{out}/09-contact-residency-inspection.json",
                "{out}/09-contact-residency-comparison.json",
            ],
            acceptance_gate="command_success_contact_delivery_orbit_kv_beats_prefill_decode",
        ),
    ]


def expand(value: str, output_dir: Path) -> str:
    return value.format(repo=str(REPO_ROOT), out=str(output_dir))


def has_ortools() -> tuple[bool, str]:
    proc = subprocess.run(
        ["python3", "-c", "import ortools; print(ortools.__version__)"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
    )
    if proc.returncode == 0:
        return True, proc.stdout.strip()
    return False, (proc.stderr or proc.stdout).strip()


def requirement_status(stage: Stage, output_dir: Path) -> tuple[bool, list[str]]:
    messages: list[str] = []
    ok = True
    for requirement in stage.requires:
        if requirement == "ortools":
            available, detail = has_ortools()
            if available:
                messages.append(f"ortools={detail}")
            else:
                ok = False
                messages.append(f"ortools unavailable: {detail}")
        elif requirement.startswith("command:"):
            command = requirement.split(":", 1)[1]
            if shutil.which(command):
                messages.append(f"{command}=available")
            else:
                ok = False
                messages.append(f"{command}=missing")
        else:
            path = REPO_ROOT / requirement
            if path.exists():
                messages.append(f"{requirement}=present")
            else:
                ok = False
                messages.append(f"{requirement}=missing")
    return ok, messages


def run_command(spec: CommandSpec, output_dir: Path, timeout: int) -> dict[str, Any]:
    argv = [expand(part, output_dir) for part in spec.argv]
    env = os.environ.copy()
    env.update(spec.env)
    started = time.monotonic()
    proc = subprocess.run(
        argv,
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    elapsed_ms = (time.monotonic() - started) * 1000.0
    return {
        "argv": argv,
        "env": spec.env,
        "exit_code": proc.returncode,
        "elapsed_ms": elapsed_ms,
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-4000:],
    }


def load_json(path: Path) -> Any | None:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def parse_scheduler_evidence(value: Any) -> dict[str, Any]:
    if not isinstance(value, str) or not value.strip():
        return {}

    try:
        evidence = json.loads(value)
    except json.JSONDecodeError:
        return {"evidence_parse_error": "invalid_json"}

    if not isinstance(evidence, dict):
        return {"evidence_parse_error": "not_object"}

    version = evidence.get("version")
    summary: dict[str, Any] = {"evidence_version": version}
    if version == "orbit-kv-schedule-trace/v1":
        assignments = [
            item for item in evidence.get("assignments", []) if isinstance(item, dict)
        ]
        split_assignments = [
            item
            for item in assignments
            if item.get("prefill_node") != item.get("decode_node")
        ]
        summary.update(
            {
                "orbit_kv_trace_present": True,
                "orbit_kv_candidate_count": evidence.get("candidate_count"),
                "orbit_kv_selected_assignment_count": evidence.get(
                    "selected_assignment_count"
                ),
                "orbit_kv_split_assignment_count": len(split_assignments),
                "orbit_kv_estimated_kv_transfer_gb": evidence.get(
                    "estimated_kv_transfer_gb"
                ),
                "orbit_kv_estimated_kv_transfer_ms": evidence.get(
                    "estimated_kv_transfer_ms"
                ),
                "orbit_kv_average_residency_score": evidence.get(
                    "average_residency_score"
                ),
            }
        )
    elif version == "prefill-decode-schedule-trace/v1":
        assignments = [
            item for item in evidence.get("assignments", []) if isinstance(item, dict)
        ]
        split_assignments = [
            item
            for item in assignments
            if item.get("prefill_node") != item.get("decode_node")
        ]
        summary.update(
            {
                "prefill_decode_trace_present": True,
                "prefill_decode_candidate_count": evidence.get("candidate_count"),
                "prefill_decode_selected_assignment_count": evidence.get(
                    "selected_assignment_count"
                ),
                "prefill_decode_split_assignment_count": len(split_assignments),
                "prefill_decode_estimated_kv_transfer_gb": evidence.get(
                    "estimated_kv_transfer_gb"
                ),
                "prefill_decode_estimated_kv_transfer_ms": evidence.get(
                    "estimated_kv_transfer_ms"
                ),
            }
        )
    elif version:
        summary["evidence_present"] = True

    return summary


def summarize_scheduler_item(item: dict[str, Any]) -> dict[str, Any]:
    metrics = item.get("metrics", {}) if isinstance(item, dict) else {}
    summary = {
        "scheduler": item.get("scheduler_name"),
        "ttft_p50_ms": metrics.get("ttft_ms_p50"),
        "e2e_p50_ms": metrics.get("e2e_latency_ms_p50"),
        "slo_violation_rate": metrics.get("slo_violation_rate"),
        "tokens_per_second": metrics.get("tokens_per_second"),
        "energy_kwh": metrics.get("total_energy_kwh"),
        "reasoning_tokens_used": metrics.get("reasoning_tokens_used"),
    }
    summary.update(parse_scheduler_evidence(item.get("scheduler_evidence")))
    return summary


def scheduler_vs_greedy(
    schedulers: list[dict[str, Any]], scheduler_name: str
) -> dict[str, Any] | None:
    return scheduler_vs_scheduler(schedulers, scheduler_name, "greedy")


def scheduler_vs_scheduler(
    schedulers: list[dict[str, Any]], scheduler_name: str, baseline_name: str
) -> dict[str, Any] | None:
    by_name = {item.get("scheduler"): item for item in schedulers}
    baseline = by_name.get(baseline_name)
    target = by_name.get(scheduler_name)
    if not baseline or not target:
        return None

    baseline_e2e = baseline.get("e2e_p50_ms")
    target_e2e = target.get("e2e_p50_ms")
    if not isinstance(baseline_e2e, (int, float)) or not isinstance(target_e2e, (int, float)):
        return None
    delta = baseline_e2e - target_e2e
    ratio = delta / baseline_e2e if baseline_e2e > 0 else 0.0
    baseline_key = baseline_name.replace("-", "_")
    target_key = scheduler_name.replace("-", "_")
    return {
        f"{baseline_key}_e2e_p50_ms": baseline_e2e,
        f"{target_key}_e2e_p50_ms": target_e2e,
        "e2e_latency_delta_ms": delta,
        "e2e_latency_improvement_ratio": ratio,
        f"{target_key}_better": delta > 0.0,
    }


def summarize_json(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if data is None:
        return {"path": str(path), "present": path.exists(), "kind": "unreadable"}

    summary: dict[str, Any] = {"path": str(path), "present": True}
    if isinstance(data, list):
        summary["kind"] = "scheduler_report_array"
        summary["count"] = len(data)
        schedulers = []
        for item in data:
            if isinstance(item, dict):
                schedulers.append(summarize_scheduler_item(item))
        summary["schedulers"] = schedulers
        summary["orbit_kv_trace_present"] = any(
            item.get("orbit_kv_trace_present") for item in schedulers
        )
        summary["orbit_kv_split_assignment_count"] = sum(
            int(item.get("orbit_kv_split_assignment_count") or 0)
            for item in schedulers
        )
        summary["prefill_decode_trace_present"] = any(
            item.get("prefill_decode_trace_present") for item in schedulers
        )
        summary["prefill_decode_split_assignment_count"] = sum(
            int(item.get("prefill_decode_split_assignment_count") or 0)
            for item in schedulers
        )
        orbit_kv_comparison = scheduler_vs_greedy(schedulers, "orbit-kv")
        if orbit_kv_comparison:
            summary["orbit_kv_vs_greedy"] = orbit_kv_comparison
        prefill_decode_comparison = scheduler_vs_greedy(schedulers, "prefill-decode")
        if prefill_decode_comparison:
            summary["prefill_decode_vs_greedy"] = prefill_decode_comparison
        orbit_kv_vs_prefill_decode = scheduler_vs_scheduler(
            schedulers, "orbit-kv", "prefill-decode"
        )
        if orbit_kv_vs_prefill_decode:
            summary["orbit_kv_vs_prefill_decode"] = orbit_kv_vs_prefill_decode
    elif isinstance(data, dict):
        if "scheduler_name" in data and "metrics" in data:
            summary["kind"] = "scheduler_report"
            summary["scenario_name"] = data.get("scenario_name")
            summary.update(summarize_scheduler_item(data))
            return summary
        summary["kind"] = data.get("version") or "object"
        for key in (
            "accepted",
            "success",
            "status",
            "backend",
            "solver_backend",
            "objective_value",
            "best_bound",
            "optimality_gap",
            "imported_plan_fingerprint",
            "task_count",
            "satellite_count",
            "gate_count",
            "passed_gate_count",
        ):
            if key in data:
                summary[key] = data[key]
        if "model_dimensions" in data:
            summary["model_dimensions"] = data["model_dimensions"]
        if "plans" in data and isinstance(data["plans"], list):
            summary["plan_count"] = len(data["plans"])
            summary["planners"] = [
                {
                    "planner": plan.get("planner"),
                    "infeasible": bool(plan.get("infeasible_reason")),
                    "quality_objective": plan.get("solver_certificate", {}).get(
                        "quality_objective"
                    )
                    if isinstance(plan.get("solver_certificate"), dict)
                    else None,
                }
                for plan in data["plans"]
                if isinstance(plan, dict)
            ]
        if "checks" in data and isinstance(data["checks"], list):
            summary["check_count"] = len(data["checks"])
    return summary


def output_has_orbit_kv_trace(summary: dict[str, Any]) -> bool:
    if summary.get("orbit_kv_trace_present"):
        return True
    return summary.get("evidence_version") == "orbit-kv-schedule-trace/v1"


def output_has_prefill_decode_trace(summary: dict[str, Any]) -> bool:
    if summary.get("prefill_decode_trace_present"):
        return True
    return summary.get("evidence_version") == "prefill-decode-schedule-trace/v1"


def output_has_orbit_kv_latency_gain(summary: dict[str, Any]) -> bool:
    comparison = summary.get("orbit_kv_vs_greedy")
    return isinstance(comparison, dict) and bool(comparison.get("orbit_kv_better"))


def output_has_orbit_kv_prefill_decode_gain(summary: dict[str, Any]) -> bool:
    comparison = summary.get("orbit_kv_vs_prefill_decode")
    return isinstance(comparison, dict) and bool(comparison.get("orbit_kv_better"))


def gate_failures(stage: Stage, output_summaries: list[dict[str, Any]]) -> list[str]:
    failures = []
    gate = stage.acceptance_gate
    if "orbit_kv_trace" in gate and not any(
        output_has_orbit_kv_trace(summary) for summary in output_summaries
    ):
        failures.append("missing orbit-kv scheduler_evidence trace")
    if "prefill_decode_trace" in gate and not any(
        output_has_prefill_decode_trace(summary) for summary in output_summaries
    ):
        failures.append("missing prefill-decode scheduler_evidence trace")
    if "split_latency_gain" in gate and not any(
        output_has_orbit_kv_latency_gain(summary) for summary in output_summaries
    ):
        failures.append("missing positive orbit-kv vs greedy e2e latency delta")
    if "orbit_kv_beats_prefill_decode" in gate and not any(
        output_has_orbit_kv_prefill_decode_gain(summary) for summary in output_summaries
    ):
        failures.append("missing positive orbit-kv vs prefill-decode e2e latency delta")
    return failures


def write_summary(manifest: dict[str, Any], summary_path: Path) -> None:
    lines = [
        "# Research Loop Run",
        "",
        f"- Run id: `{manifest['run_id']}`",
        f"- Started: `{manifest['started_utc']}`",
        f"- Completed: `{manifest['completed_utc']}`",
        f"- Overall status: `{manifest['status']}`",
        "",
        "## Stages",
        "",
        "| Stage | Tier | Status | Gate | Evidence |",
        "|---|---|---|---|---|",
    ]
    for stage in manifest["stages"]:
        evidence = ", ".join(
            f"`{Path(item['path']).name}`" for item in stage.get("output_summaries", [])
        )
        lines.append(
            "| {stage_id} | {tier} | {status} | {gate} | {evidence} |".format(
                stage_id=stage["stage_id"],
                tier=stage["tier"],
                status=stage["status"],
                gate=stage["acceptance_gate"],
                evidence=evidence or "-",
            )
        )
    lines.extend(
        [
            "",
            "## Literature Progression",
            "",
            "Every improved scheme must name the paper or system idea it implements, "
            "reproduces, or adapts before the loop may claim a new optimization result.",
            "",
            "| Stage | Tier | Paper/system basis |",
            "|---|---|---|",
        ]
    )
    for stage in manifest["stages"]:
        paper_basis = "; ".join(stage.get("paper_basis", [])) or "-"
        lines.append(
            "| {stage_id} | {tier} | {paper_basis} |".format(
                stage_id=stage["stage_id"],
                tier=stage["tier"],
                paper_basis=paper_basis.replace("|", "/"),
            )
        )
    orbit_kv_findings = []
    for stage in manifest["stages"]:
        for item in stage.get("output_summaries", []):
            comparison = item.get("orbit_kv_vs_greedy")
            if isinstance(comparison, dict):
                orbit_kv_findings.append(
                    "- `{}`: orbit-kv e2e p50 {:.3f} ms vs greedy {:.3f} ms, delta {:.3f} ms ({:.2%}).".format(
                        Path(item["path"]).name,
                        comparison["orbit_kv_e2e_p50_ms"],
                        comparison["greedy_e2e_p50_ms"],
                        comparison["e2e_latency_delta_ms"],
                        comparison["e2e_latency_improvement_ratio"],
                    )
                )
            comparison = item.get("prefill_decode_vs_greedy")
            if isinstance(comparison, dict):
                orbit_kv_findings.append(
                    "- `{}`: prefill-decode e2e p50 {:.3f} ms vs greedy {:.3f} ms, delta {:.3f} ms ({:.2%}).".format(
                        Path(item["path"]).name,
                        comparison["prefill_decode_e2e_p50_ms"],
                        comparison["greedy_e2e_p50_ms"],
                        comparison["e2e_latency_delta_ms"],
                        comparison["e2e_latency_improvement_ratio"],
                    )
                )
            comparison = item.get("orbit_kv_vs_prefill_decode")
            if isinstance(comparison, dict):
                orbit_kv_findings.append(
                    "- `{}`: orbit-kv e2e p50 {:.3f} ms vs prefill-decode {:.3f} ms, delta {:.3f} ms ({:.2%}).".format(
                        Path(item["path"]).name,
                        comparison["orbit_kv_e2e_p50_ms"],
                        comparison["prefill_decode_e2e_p50_ms"],
                        comparison["e2e_latency_delta_ms"],
                        comparison["e2e_latency_improvement_ratio"],
                    )
                )
    if orbit_kv_findings:
        lines.extend(["", "## Key Optimizer Findings", ""])
        lines.extend(orbit_kv_findings)
    lines.extend(
        [
            "",
            "## Autonomous Next Hypotheses",
            "",
            "1. Orbit-aware KV residency: keep KV blocks near future decode windows by pricing ISL/contact forecast risk.",
            "2. Eclipse risk pricing: add a shadow-entry penalty to CP-SAT and compare against hard power throttling.",
            "3. Solver-pruned reasoning ranker: ask a model to rank only verifier-feasible candidates and repair invalid choices.",
            "4. Rolling-horizon bound predictor: learn when a short lookahead is enough from model dimensions, gap, and contact density.",
            "5. Robust TLE/contact scheduling: add uncertainty margins and compare accepted plan degradation under perturbed ephemerides.",
        ]
    )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def select_stages(all_stages: list[Stage], names: list[str], from_stage: str | None) -> list[Stage]:
    selected = all_stages
    if from_stage:
        try:
            start = next(i for i, stage in enumerate(all_stages) if stage.stage_id == from_stage)
        except StopIteration:
            raise SystemExit(f"unknown --from-stage {from_stage!r}")
        selected = all_stages[start:]
    if names:
        wanted = set(names)
        selected = [stage for stage in selected if stage.stage_id in wanted]
        missing = wanted.difference(stage.stage_id for stage in selected)
        if missing:
            raise SystemExit(f"unknown --stage value(s): {', '.join(sorted(missing))}")
    return selected


def merge_stage_records(
    all_stages: list[Stage],
    existing: dict[str, Any],
    replacements: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    replacement_by_id = {
        record["stage_id"]: record
        for record in replacements
        if isinstance(record, dict) and "stage_id" in record
    }
    existing_by_id = {
        record["stage_id"]: record
        for record in existing.get("stages", [])
        if isinstance(record, dict) and "stage_id" in record
    }
    ordered = []
    emitted = set()
    for stage in all_stages:
        if stage.stage_id in replacement_by_id:
            ordered.append(replacement_by_id[stage.stage_id])
            emitted.add(stage.stage_id)
        elif stage.stage_id in existing_by_id:
            ordered.append(existing_by_id[stage.stage_id])
            emitted.add(stage.stage_id)

    for stage_id, record in existing_by_id.items():
        if stage_id not in emitted:
            ordered.append(record)
            emitted.add(stage_id)
    for stage_id, record in replacement_by_id.items():
        if stage_id not in emitted:
            ordered.append(record)
    return ordered


def records_all_passed(records: list[dict[str, Any]]) -> bool:
    return all(record.get("status") == "passed" for record in records)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        default="results/research-loop/current",
        help="Directory for stage outputs and loop manifest.",
    )
    parser.add_argument("--stage", action="append", default=[], help="Run only this stage id.")
    parser.add_argument("--from-stage", help="Run from this stage id to the end.")
    parser.add_argument("--list", action="store_true", help="List the research ladder.")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without executing commands.")
    parser.add_argument(
        "--continue-on-fail",
        action="store_true",
        help="Keep running later stages after a command failure.",
    )
    parser.add_argument(
        "--skip-missing-requirements",
        action="store_true",
        help="Skip stages whose local requirements are not available.",
    )
    parser.add_argument(
        "--merge-existing-manifest",
        action="store_true",
        help="Replace selected stage records in an existing manifest instead of overwriting other stages.",
    )
    parser.add_argument("--timeout-secs", type=int, default=900)
    args = parser.parse_args()

    all_stages = stages()
    if args.list:
        for stage in all_stages:
            print(f"{stage.stage_id}\t{stage.tier}\t{stage.title}")
        return 0

    output_dir = (REPO_ROOT / args.output_dir).resolve()
    existing_manifest = None
    existing_manifest_path = output_dir / "manifest.json"
    if args.merge_existing_manifest and not args.dry_run and existing_manifest_path.exists():
        loaded = load_json(existing_manifest_path)
        if not isinstance(loaded, dict) or not isinstance(loaded.get("stages"), list):
            raise SystemExit(f"cannot merge unreadable manifest: {existing_manifest_path}")
        existing_manifest = loaded

    selected = select_stages(all_stages, args.stage, args.from_stage)
    run_id = dt.datetime.now(dt.UTC).strftime("research-loop-%Y%m%dT%H%M%SZ")
    manifest: dict[str, Any] = {
        "version": "orbital-research-loop/v1",
        "run_id": run_id,
        "repo_root": str(REPO_ROOT),
        "output_dir": str(output_dir),
        "started_utc": dt.datetime.now(dt.UTC).isoformat(),
        "dry_run": args.dry_run,
        "loop_contract": {
            "progression": [
                "simple greedy/MILP/reasoning scheduler baseline",
                "paper-inspired constraint, mission-planner, solver, and disaggregation baselines",
                "frontier reproduction over bounded real-orbit inputs",
                "autonomous project-specific optimizers with explicit paper/system ancestry",
            ],
            "literature_anchor_required_for_new_optimization_claims": True,
            "claim_boundary": (
                "Do not generalize controlled microbenchmark gains to Starlink-scale "
                "or real-TLE workloads, and do not claim reasoning-model quality "
                "without nonzero reasoning_tokens_used."
            ),
        },
        "stages": [],
        "status": "running",
    }
    if existing_manifest:
        manifest["merged_from"] = {
            "run_id": existing_manifest.get("run_id"),
            "status": existing_manifest.get("status"),
            "stage_count": len(existing_manifest.get("stages", [])),
            "path": str(existing_manifest_path),
        }

    if not args.dry_run:
        output_dir.mkdir(parents=True, exist_ok=True)

    overall_ok = True
    for stage in selected:
        requirements_ok, requirement_messages = requirement_status(stage, output_dir)
        record: dict[str, Any] = {
            "stage_id": stage.stage_id,
            "title": stage.title,
            "tier": stage.tier,
            "paper_basis": stage.paper_basis,
            "hypothesis": stage.hypothesis,
            "acceptance_gate": stage.acceptance_gate,
            "requirement_status": requirement_messages,
            "commands": [],
            "outputs": [expand(path, output_dir) for path in stage.outputs],
            "status": "planned" if args.dry_run else "running",
        }
        if not requirements_ok and args.skip_missing_requirements:
            record["status"] = "skipped_missing_requirements"
            overall_ok = False
            manifest["stages"].append(record)
            continue
        if not requirements_ok:
            record["status"] = "failed_missing_requirements"
            overall_ok = False
            manifest["stages"].append(record)
            if not args.continue_on_fail:
                break
            continue
        if args.dry_run:
            record["commands"] = [
                {"argv": [expand(part, output_dir) for part in command.argv], "env": command.env}
                for command in stage.commands
            ]
            manifest["stages"].append(record)
            continue

        stage_ok = True
        for command in stage.commands:
            result = run_command(command, output_dir, args.timeout_secs)
            record["commands"].append(result)
            if result["exit_code"] != 0:
                stage_ok = False
                break
        record["output_summaries"] = [
            summarize_json(Path(path)) for path in record["outputs"]
        ]
        missing_outputs = [
            item["path"] for item in record["output_summaries"] if not item.get("present")
        ]
        if missing_outputs:
            record["missing_outputs"] = missing_outputs
            stage_ok = False
        failures = gate_failures(stage, record["output_summaries"])
        if failures:
            record["gate_failures"] = failures
            stage_ok = False
        record["status"] = "passed" if stage_ok else "failed"
        manifest["stages"].append(record)
        if not stage_ok:
            overall_ok = False
            if not args.continue_on_fail:
                break

    new_stage_records = list(manifest["stages"])
    if existing_manifest:
        manifest["stages"] = merge_stage_records(
            all_stages, existing_manifest, new_stage_records
        )
        overall_ok = overall_ok and records_all_passed(manifest["stages"])

    manifest["completed_utc"] = dt.datetime.now(dt.UTC).isoformat()
    manifest["status"] = "passed" if overall_ok else "failed_or_incomplete"
    if args.dry_run:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    else:
        manifest_path = output_dir / "manifest.json"
        summary_path = output_dir / "summary.md"
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        write_summary(manifest, summary_path)
        print(f"wrote {manifest_path}")
        print(f"wrote {summary_path}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
