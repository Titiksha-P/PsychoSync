"""PsychoSync bounded stimulus compiler."""
from __future__ import annotations
import math
from typing import Any
from .cognitive_decoder import CognitiveStateSignature

MIN_STIMULUS_DENSITY = 0.20
MAX_STIMULUS_DENSITY = 0.70
MIN_TRIAL_DURATION_MS = 1500
MAX_TRIAL_DURATION_MS = 5000
MIN_INTER_STIMULUS_INTERVAL_MS = 250
MAX_INTER_STIMULUS_INTERVAL_MS = 1000
MIN_CHOICES = 2
MAX_CHOICES = 4
DECISION_BIAS_THRESHOLD = 0.65


def _clamp(value: float, low: float, high: float) -> float:
    """Clamp a value to a closed interval."""
    return max(low, min(high, value))


def mutate_stimulus_matrix(cognitive_signature: CognitiveStateSignature) -> dict[str, Any]:
    """Compile cognitive indices into a bounded jsPsych-oriented trial blueprint.

    For load C and drift A: density=clamp(.70-.35*C-.15*A,.20,.70);
    duration=clamp(5000-2500*C,1500,5000) ms; interval=clamp(250+750*C,250,1000)
    ms; choices=round(clamp(4-2*C,2,4). A decision_bias_risk >= .65 selects
    loss_aversion_salience as a balanced gain/loss research condition. These
    limits are engineering safeguards, not constants established by theory.
    """
    if not isinstance(cognitive_signature, CognitiveStateSignature):
        raise TypeError("cognitive_signature must be a CognitiveStateSignature.")
    names = ("attentional_drift_index", "semantic_entropy", "estimated_cognitive_load", "decision_bias_risk")
    values: dict[str, float] = {}
    for name in names:
        raw = getattr(cognitive_signature, name)
        if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw) or not 0 <= raw <= 1:
            raise ValueError(f"{name} must be finite and lie in [0, 1].")
        values[name] = float(raw)
    drift, entropy = values["attentional_drift_index"], values["semantic_entropy"]
    load, bias = values["estimated_cognitive_load"], values["decision_bias_risk"]
    density = _clamp(.70 - .35 * load - .15 * drift, MIN_STIMULUS_DENSITY, MAX_STIMULUS_DENSITY)
    duration = int(round(_clamp(5000 - 2500 * load, MIN_TRIAL_DURATION_MS, MAX_TRIAL_DURATION_MS)))
    interval = int(round(_clamp(250 + 750 * load, MIN_INTER_STIMULUS_INTERVAL_MS, MAX_INTER_STIMULUS_INTERVAL_MS)))
    choice_count = int(round(_clamp(4 - 2 * load, MIN_CHOICES, MAX_CHOICES)))
    high_bias = bias >= DECISION_BIAS_THRESHOLD
    mode = "loss_aversion_salience" if high_bias else "neutral_balanced"
    framing = "balanced_gain_loss" if high_bias else "neutral_reference"
    simplified = cognitive_signature.attentional_bottleneck_risk or load >= .60 or drift >= .65
    info = {"presentation": framing, "show_gain_information": True, "show_loss_information": True, "emphasize_one_frame": False, "choice_order": "preregistered_counterbalanced"}
    trial = {
        "type": "html-button-response",
        "stimulus_template": {"layout": "single_column" if simplified else "balanced_two_column", "stimulus_density": round(density, 4), "show_progress": True, "show_instructions": True, "show_feedback": False, "choice_information": info},
        "choices": [f"option_{n + 1}" for n in range(choice_count)],
        "trial_duration": duration, "post_trial_gap": interval,
        "data": {"architecture_mode": mode, "framing_condition": framing, "stimulus_density": round(density, 4), "estimated_cognitive_load": round(load, 4), "attentional_drift_index": round(drift, 4), "semantic_entropy": round(entropy, 4), "decision_bias_risk": round(bias, 4)},
    }
    result: dict[str, Any] = {
        "schema_version": "1.0", "engine": "PsychoSync", "engine_mode": "deterministic_choice_architecture_compiler",
        "choice_architecture_mode": mode, "framing_condition": framing,
        "adaptation_policy": {"adaptation_basis": "bounded_behavioral_telemetry", "simplified_layout": simplified, "choice_count": choice_count, "stimulus_density": round(density, 4), "trial_duration_ms": duration, "inter_stimulus_interval_ms": interval, "randomization": "external_preregistered_counterbalancing"},
        "jspsych": {"trial_blueprint": trial, "adapter_required": True, "plugin_name": "html-button-response", "duration_unit": "milliseconds"},
        "safety_invariants": {"minimum_stimulus_density": MIN_STIMULUS_DENSITY, "maximum_stimulus_density": MAX_STIMULUS_DENSITY, "minimum_trial_duration_ms": MIN_TRIAL_DURATION_MS, "maximum_trial_duration_ms": MAX_TRIAL_DURATION_MS, "minimum_inter_stimulus_interval_ms": MIN_INTER_STIMULUS_INTERVAL_MS, "maximum_inter_stimulus_interval_ms": MAX_INTER_STIMULUS_INTERVAL_MS, "minimum_choices": MIN_CHOICES, "maximum_choices": MAX_CHOICES, "bias_mode_threshold": DECISION_BIAS_THRESHOLD, "balanced_gain_loss_information": True, "risk_score_does_not_determine_option_order": True},
    }
    policy, bounds = result["adaptation_policy"], result["safety_invariants"]
    valid = bounds["minimum_stimulus_density"] <= policy["stimulus_density"] <= bounds["maximum_stimulus_density"] and bounds["minimum_trial_duration_ms"] <= duration <= bounds["maximum_trial_duration_ms"] and bounds["minimum_inter_stimulus_interval_ms"] <= interval <= bounds["maximum_inter_stimulus_interval_ms"] and bounds["minimum_choices"] <= choice_count <= bounds["maximum_choices"]
    if not valid:
        raise ValueError("Compiled stimulus matrix violated a safety invariant.")
    return result
