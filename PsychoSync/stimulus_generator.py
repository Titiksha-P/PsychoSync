"""Deterministic choice-architecture and stimulus-matrix compiler.

The compiler translates bounded cognitive-state hypotheses into a jsPsych-
oriented trial blueprint. Numerical bounds are engineering safeguards, not
empirically established perceptual limits. Gain/loss framing remains balanced
to support comparison rather than steer a participant's choice.
"""
from __future__ import annotations

import math
from typing import Any

from .cognitive_decoder import CognitiveStateSignature

MAX_STIMULUS_DENSITY = 0.70
MIN_STIMULUS_DENSITY = 0.20
MAX_TRIAL_DURATION_MS = 5000
MIN_TRIAL_DURATION_MS = 1500
MAX_INTER_STIMULUS_INTERVAL_MS = 1000
MIN_INTER_STIMULUS_INTERVAL_MS = 250
MAX_CHOICES = 4
MIN_CHOICES = 2
DECISION_BIAS_THRESHOLD = 0.65


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def _validated_index(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric.")
    numeric = float(value)
    if not math.isfinite(numeric) or not 0.0 <= numeric <= 1.0:
        raise ValueError(f"{name} must be finite and lie in [0.0, 1.0].")
    return numeric


def mutate_stimulus_matrix(cognitive_signature: CognitiveStateSignature) -> dict[str, Any]:
    """Compile bounded adaptive parameters from a validated signature.

    density = clamp(.70 - .35*load - .15*drift, .20, .70)
    duration_ms = clamp(5000 - 2500*load, 1500, 5000)
    isi_ms = clamp(250 + 750*load, 250, 1000)
    choices = round(clamp(4 - 2*load, 2, 4))

    For decision_bias_risk >= .65, mode becomes loss_aversion_salience.
    Gain and loss information are both shown, one frame is not emphasized,
    and option order is independent of inferred risk. A version-specific
    browser adapter is required to execute the blueprint in jsPsych.
    """
    if not isinstance(cognitive_signature, CognitiveStateSignature):
        raise TypeError("cognitive_signature must be a CognitiveStateSignature.")
    load = _validated_index(cognitive_signature.estimated_cognitive_load, "estimated_cognitive_load")
    drift = _validated_index(cognitive_signature.attentional_drift_index, "attentional_drift_index")
    entropy = _validated_index(cognitive_signature.semantic_entropy, "semantic_entropy")
    bias = _validated_index(cognitive_signature.decision_bias_risk, "decision_bias_risk")

    density = _clamp(0.70 - 0.35 * load - 0.15 * drift, MIN_STIMULUS_DENSITY, MAX_STIMULUS_DENSITY)
    duration = int(round(_clamp(5000.0 - 2500.0 * load, MIN_TRIAL_DURATION_MS, MAX_TRIAL_DURATION_MS)))
    isi = int(round(_clamp(250.0 + 750.0 * load, MIN_INTER_STIMULUS_INTERVAL_MS, MAX_INTER_STIMULUS_INTERVAL_MS)))
    choice_count = int(round(_clamp(4.0 - 2.0 * load, MIN_CHOICES, MAX_CHOICES)))
    loss_mode = bias >= DECISION_BIAS_THRESHOLD
    mode = "loss_aversion_salience" if loss_mode else "neutral_balanced"
    framing = "balanced_gain_loss" if loss_mode else "neutral_reference"
    simplified = cognitive_signature.attentional_bottleneck_risk or load >= 0.60 or drift >= 0.65
    information = {
        "presentation": "balanced_gain_loss" if loss_mode else "neutral_reference",
        "show_gain_information": True,
        "show_loss_information": True,
        "emphasize_one_frame": False,
        "choice_order": "preregistered_counterbalanced",
    }
    trial = {
        "type": "html-button-response",
        "stimulus_template": {
            "layout": "single_column" if simplified else "balanced_two_column",
            "stimulus_density": round(density, 4),
            "show_progress": True,
            "show_instructions": True,
            "show_feedback": False,
            "choice_information": information,
        },
        "choices": [f"option_{index + 1}" for index in range(choice_count)],
        "trial_duration": duration,
        "post_trial_gap": isi,
        "data": {
            "architecture_mode": mode,
            "framing_condition": framing,
            "stimulus_density": round(density, 4),
            "estimated_cognitive_load": round(load, 4),
            "attentional_drift_index": round(drift, 4),
            "semantic_entropy": round(entropy, 4),
            "decision_bias_risk": round(bias, 4),
        },
    }
    result: dict[str, Any] = {
        "schema_version": "1.0",
        "engine": "PsychoSync",
        "engine_mode": "deterministic_choice_architecture_compiler",
        "choice_architecture_mode": mode,
        "framing_condition": framing,
        "adaptation_policy": {
            "adaptation_basis": "bounded_behavioral_telemetry",
            "simplified_layout": simplified,
            "choice_count": choice_count,
            "stimulus_density": round(density, 4),
            "trial_duration_ms": duration,
            "inter_stimulus_interval_ms": isi,
            "randomization": "external_preregistered_counterbalancing",
        },
        "jspsych": {
            "trial_blueprint": trial,
            "adapter_required": True,
            "plugin_name": "html-button-response",
            "duration_unit": "milliseconds",
        },
        "safety_invariants": {
            "minimum_stimulus_density": MIN_STIMULUS_DENSITY,
            "maximum_stimulus_density": MAX_STIMULUS_DENSITY,
            "minimum_trial_duration_ms": MIN_TRIAL_DURATION_MS,
            "maximum_trial_duration_ms": MAX_TRIAL_DURATION_MS,
            "minimum_inter_stimulus_interval_ms": MIN_INTER_STIMULUS_INTERVAL_MS,
            "maximum_inter_stimulus_interval_ms": MAX_INTER_STIMULUS_INTERVAL_MS,
            "minimum_choices": MIN_CHOICES,
            "maximum_choices": MAX_CHOICES,
            "bias_mode_threshold": DECISION_BIAS_THRESHOLD,
            "balanced_gain_loss_information": True,
            "risk_score_does_not_determine_option_order": True,
        },
    }
    checks = (
        MIN_STIMULUS_DENSITY <= density <= MAX_STIMULUS_DENSITY,
        MIN_TRIAL_DURATION_MS <= duration <= MAX_TRIAL_DURATION_MS,
        MIN_INTER_STIMULUS_INTERVAL_MS <= isi <= MAX_INTER_STIMULUS_INTERVAL_MS,
        MIN_CHOICES <= choice_count <= MAX_CHOICES,
        information["show_gain_information"] and information["show_loss_information"] and not information["emphasize_one_frame"],
    )
    if not all(checks):
        raise ValueError("Compiled stimulus matrix violates a safety invariant.")
    return result
