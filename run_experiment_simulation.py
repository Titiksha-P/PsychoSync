#!/usr/bin/env python3
"""Run PsychoSync's deterministic synthetic multi-phase experiment."""
from __future__ import annotations
import json
import sys
from collections.abc import Mapping
from typing import Any
from pydantic import ValidationError
from PsychoSync.cognitive_decoder import CognitiveStateSignature, decode_cognitive_state
from PsychoSync.stimulus_generator import mutate_stimulus_matrix

PHASES: tuple[dict[str, Any], ...] = (
    {
        "name": "PHASE 01 — BASELINE ATTENTION",
        "description": "Low hesitation, stable latency, neutral decision signals.",
        "telemetry": {
            "subject_id": "SIM-001", "phase": "baseline", "baseline_latency_ms": 1000,
            "response_latencies_ms": [920, 1010, 970, 1050, 980],
            "token_hesitation_ratios": {"task": .05, "choice": .03, "continue": .04, "confirm": .02, "next": .03},
            "mean_hesitation_ratio": .04,
            "decision_context": {"loss_gain_imbalance": .10, "reference_dependence": .15, "risky_choice_rate": .20},
        },
    },
    {
        "name": "PHASE 02 — EMERGING COGNITIVE FATIGUE",
        "description": "Increased latency and hesitation with stronger framing-related signals.",
        "telemetry": {
            "subject_id": "SIM-001", "phase": "emerging_fatigue", "baseline_latency_ms": 1000,
            "response_latencies_ms": [1250, 1480, 1390, 1710, 1550],
            "token_hesitation_ratios": {"perhaps": .35, "maybe": .70, "uncertain": .55, "alternative": .85, "reconsider": .65},
            "mean_hesitation_ratio": .38,
            "decision_context": {"loss_gain_imbalance": .55, "reference_dependence": .60, "risky_choice_rate": .50},
        },
    },
    {
        "name": "PHASE 03 — HIGH FATIGUE / BIAS SIGNAL",
        "description": "Large latency anomalies, high hesitation intensity, elevated decision-context scores.",
        "telemetry": {
            "subject_id": "SIM-001", "phase": "high_fatigue", "baseline_latency_ms": 1000,
            "response_latencies_ms": [2200, 2850, 3100, 2650, 3400],
            "token_hesitation_ratios": {"wait": .90, "uncertain": 1.30, "reconsider": 1.10, "maybe": 1.45, "alternative": 1.20, "perhaps": 1.35},
            "mean_hesitation_ratio": .82,
            "decision_context": {"loss_gain_imbalance": .95, "reference_dependence": .90, "risky_choice_rate": .85},
        },
    },
)


def print_rule(char: str = "=", width: int = 78) -> None:
    """Print a dashboard separator."""
    print(char * width)


def print_section(title: str) -> None:
    """Print a terminal dashboard section."""
    print()
    print_rule("-")
    print(title)
    print_rule("-")


def format_index(value: float) -> str:
    """Display a normalized index with a compact bar."""
    bounded = max(0.0, min(1.0, value))
    filled = round(bounded * 20)
    return f"[{'#' * filled}{'.' * (20 - filled)}] {bounded:.3f}"


def print_telemetry(telemetry: Mapping[str, Any]) -> None:
    """Display synthetic telemetry supplied to the decoder."""
    print_section("01 | INCOMING BEHAVIORAL TELEMETRY")
    print(json.dumps(telemetry, indent=2, ensure_ascii=False, sort_keys=True))


def print_signature(signature: CognitiveStateSignature) -> None:
    """Display decoded indices with a clear interpretation boundary."""
    print_section("02 | DECODED COGNITIVE-STATE SIGNATURE")
    rows = (
        ("Attentional drift", signature.attentional_drift_index),
        ("Semantic entropy", signature.semantic_entropy),
        ("Estimated cognitive load", signature.estimated_cognitive_load),
        ("Decision-bias risk heuristic", signature.decision_bias_risk),
    )
    for label, value in rows:
        print(f"{label:<34}{format_index(value)}")
    flag = "ACTIVE" if signature.attentional_bottleneck_risk else "INACTIVE"
    print(f"{'Attentional bottleneck flag':<34}{flag}")
    print("\\nBoundary: these are heuristic indices, not diagnoses or validated psychometric measurements.")


def print_compiled_matrix(matrix: Mapping[str, Any]) -> None:
    """Display compiled settings and verify structural invariants."""
    print_section("03 | COMPILED CHOICE-ARCHITECTURE MATRIX")
    policy = matrix["adaptation_policy"]
    trial = matrix["jspsych"]["trial_blueprint"]
    template = trial["stimulus_template"]
    info = template["choice_information"]
    print(f"Engine mode              : {matrix['engine_mode']}")
    print(f"Choice architecture      : {matrix['choice_architecture_mode']}")
    print(f"Framing condition        : {matrix['framing_condition']}")
    print(f"Visual layout            : {template['layout']}")
    print(f"Stimulus density         : {policy['stimulus_density']:.3f}")
    print(f"Choice count             : {policy['choice_count']}")
    print(f"Trial duration           : {policy['trial_duration_ms']} ms")
    print(f"Inter-stimulus interval  : {policy['inter_stimulus_interval_ms']} ms")
    print(f"Gain/loss presentation   : {info['presentation']}")
    print(f"One-sided emphasis       : {info['emphasize_one_frame']}")
    print(f"jsPsych trial type       : {trial['type']}")
    print(f"Browser adapter required : {matrix['jspsych']['adapter_required']}")
    print_section("04 | VERIFIED STRUCTURAL INVARIANTS")
    inv = matrix["safety_invariants"]
    checks = {
        "Stimulus density within bounds": inv["minimum_stimulus_density"] <= policy["stimulus_density"] <= inv["maximum_stimulus_density"],
        "Trial duration within bounds": inv["minimum_trial_duration_ms"] <= policy["trial_duration_ms"] <= inv["maximum_trial_duration_ms"],
        "Inter-stimulus interval within bounds": inv["minimum_inter_stimulus_interval_ms"] <= policy["inter_stimulus_interval_ms"] <= inv["maximum_inter_stimulus_interval_ms"],
        "Choice count within bounds": inv["minimum_choices"] <= policy["choice_count"] <= inv["maximum_choices"],
        "Gain/loss information remains balanced": info["show_gain_information"] and info["show_loss_information"] and not info["emphasize_one_frame"],
    }
    for label, passed in checks.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {label}")
    if not all(checks.values()):
        raise RuntimeError("Compiled stimulus matrix violated a safety invariant.")


def run_phase(phase: Mapping[str, Any]) -> CognitiveStateSignature:
    """Run one synthetic phase and display inputs and outputs."""
    print()
    print_rule("=")
    print(phase["name"])
    print(phase["description"])
    print_rule("=")
    telemetry = phase["telemetry"]
    print_telemetry(telemetry)
    signature = decode_cognitive_state(telemetry)
    print_signature(signature)
    print_compiled_matrix(mutate_stimulus_matrix(signature))
    return signature


def main() -> int:
    """Run the complete synthetic experimental timeline."""
    print_rule("=")
    print("PsychoSync | BEHAVIORAL COGNITIVE MODELING SIMULATION")
    print("Runtime: Python 3.11+ | Deterministic synthetic telemetry")
    print("Protocol: Baseline -> Emerging Fatigue -> High-Fatigue Bias Signal")
    print_rule("=")
    signatures: list[CognitiveStateSignature] = []
    try:
        for phase in PHASES:
            signatures.append(run_phase(phase))
    except (ValueError, TypeError, ValidationError, RuntimeError) as exc:
        print(f"\\n[ERROR] Simulation aborted safely: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"\\n[UNEXPECTED ERROR] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print()
    print_rule("=")
    print("EXPERIMENTAL TIMELINE SUMMARY")
    print_rule("-")
    print(f"{'Phase':<24}{'Drift':>10}{'Load':>10}{'Bias risk':>12}{'Bottleneck':>14}")
    for phase, signature in zip(PHASES, signatures, strict=True):
        print(f"{phase['telemetry']['phase']:<24}{signature.attentional_drift_index:>10.3f}{signature.estimated_cognitive_load:>10.3f}{signature.decision_bias_risk:>12.3f}{str(signature.attentional_bottleneck_risk):>14}")
    print_rule("-")
    print("Simulation complete. Synthetic outputs do not validate a causal fatigue model.")
    print_rule("=")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
