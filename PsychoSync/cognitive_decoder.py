"""Behavioral telemetry decoder for PsychoSync.

The model operationalizes hypotheses about linguistic hesitation, response
latency, attentional drift, cognitive load, and decision-bias susceptibility.
These are model indices, not direct measurements or clinical diagnoses.

Theoretical anchors include Broadbent's Filter Model, Wickens' Multiple
Resource Theory, and Kahneman and Tversky's Prospect Theory. Equations and
weights are transparent prototype assumptions requiring empirical
calibration before inferential use.
"""
from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CognitiveStateSignature(BaseModel):
    """Validated signature of behaviorally inferred cognitive hypotheses.

    Continuous fields are normalized to [0, 1]. Values are heuristic indices,
    not posterior probabilities or diagnostic results.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_assignment=True)

    attentional_drift_index: float = Field(description="Normalized attentional drift heuristic.")
    semantic_entropy: float = Field(description="Normalized dispersion of token hesitation weights.")
    estimated_cognitive_load: float = Field(description="Heuristic cognitive-load index.")
    decision_bias_risk: float = Field(description="Prospect Theory-inspired heuristic index.")
    attentional_bottleneck_risk: bool = Field(description="Whether a predefined threshold is crossed.")

    @field_validator(
        "attentional_drift_index",
        "semantic_entropy",
        "estimated_cognitive_load",
        "decision_bias_risk",
        mode="before",
    )
    @classmethod
    def validate_normalized_indices(cls, value: Any) -> float:
        """Reject booleans, nonnumeric and nonfinite values, and values outside [0, 1]."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Cognitive indices must be numeric.")
        result = float(value)
        if not math.isfinite(result) or not 0.0 <= result <= 1.0:
            raise ValueError("Cognitive indices must be finite and lie in [0.0, 1.0].")
        return result


def _bounded(value: float) -> float:
    return max(0.0, min(1.0, value))


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def _extract_hesitation_weights(data: Mapping[str, Any]) -> list[float]:
    """Read token_hesitation_ratios or tokens[*].hesitation_ratio."""
    if "token_hesitation_ratios" in data:
        raw = data["token_hesitation_ratios"]
        if isinstance(raw, Mapping):
            values = []
            for token, value in raw.items():
                if not isinstance(token, str) or not token.strip():
                    raise ValueError("Token keys must be nonempty strings.")
                weight = _finite_number(value, f"token_hesitation_ratios[{token!r}]")
                if weight < 0:
                    raise ValueError("Hesitation ratios cannot be negative.")
                values.append(weight)
            return values
        if isinstance(raw, Sequence) and not isinstance(raw, (str, bytes)):
            values = [
                _finite_number(value, f"token_hesitation_ratios[{index}]")
                for index, value in enumerate(raw)
            ]
            if any(value < 0 for value in values):
                raise ValueError("Hesitation ratios cannot be negative.")
            return values
        raise ValueError("'token_hesitation_ratios' must be a mapping or numeric sequence.")

    if "tokens" not in data:
        return []
    tokens = data["tokens"]
    if not isinstance(tokens, Sequence) or isinstance(tokens, (str, bytes)):
        raise ValueError("'tokens' must be a sequence of mappings.")
    values = []
    for index, token in enumerate(tokens):
        if not isinstance(token, Mapping) or "hesitation_ratio" not in token:
            raise ValueError(f"tokens[{index}] must be a mapping with hesitation_ratio.")
        weight = _finite_number(token["hesitation_ratio"], f"tokens[{index}].hesitation_ratio")
        if weight < 0:
            raise ValueError("Hesitation ratios cannot be negative.")
        values.append(weight)
    return values


def _normalized_shannon_entropy(weights: Sequence[float]) -> float:
    """Compute normalized entropy of relative hesitation weights.

    This is distributional dispersion only: uniform low weights can still
    have high entropy. The attentional-drift composite therefore gates entropy
    by overall hesitation intensity rather than treating entropy alone as drift.
    """
    if not weights:
        return 0.0
    if any(not math.isfinite(value) or value < 0 for value in weights):
        raise ValueError("Hesitation weights must be finite and nonnegative.")
    if len(weights) <= 1 or not any(value > 0 for value in weights):
        return 0.0
    # Scale before summing so finite values near 1e308 cannot overflow fsum.
    # Entropy is invariant to multiplying every weight by the same positive constant.
    scale = max(weights)
    scaled = [value / scale for value in weights]
    total = math.fsum(scaled)
    probabilities = [value / total for value in scaled if value > 0]
    entropy = -math.fsum(p * math.log(p) for p in probabilities)
    return _bounded(entropy / math.log(len(weights)))


def _latency_features(data: Mapping[str, Any]) -> tuple[float, float]:
    """Return exponential excess-latency anomaly and latency variability.

    A = 1 - exp(-max(0, mean_latency / baseline - 1)).
    This bounded curve measures deviation from a supplied reference, not
    fatigue as a cause. Many task, motor, device, and contextual factors
    can affect response latency.
    """
    baseline = _finite_number(data.get("baseline_latency_ms", 1000.0), "baseline_latency_ms")
    if baseline <= 0:
        raise ValueError("baseline_latency_ms must be greater than zero.")
    raw = data.get("response_latencies_ms", [])
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        raise ValueError("response_latencies_ms must be a numeric sequence.")
    latencies = [
        _finite_number(value, f"response_latencies_ms[{index}]")
        for index, value in enumerate(raw)
    ]
    if any(value < 0 for value in latencies):
        raise ValueError("Response latencies cannot be negative.")
    if not latencies:
        return 0.0, 0.0
    mean_latency = statistics.fmean(latencies)
    anomaly = _bounded(1.0 - math.exp(-max(0.0, mean_latency / baseline - 1.0)))
    cv = statistics.pstdev(latencies) / mean_latency if mean_latency > 0 and len(latencies) > 1 else 0.0
    return anomaly, _bounded(1.0 - math.exp(-cv))


def _hesitation_intensity(data: Mapping[str, Any], weights: Sequence[float]) -> float:
    """Measure overall hesitation magnitude separately from entropy."""
    if "mean_hesitation_ratio" in data:
        intensity = _finite_number(data["mean_hesitation_ratio"], "mean_hesitation_ratio")
        if not 0.0 <= intensity <= 1.0:
            raise ValueError("mean_hesitation_ratio must lie in [0.0, 1.0].")
        return intensity
    if not weights:
        return 0.0
    # Stable arithmetic mean: the direct fmean sum can overflow even when
    # every individual weight is finite and their mathematical mean is finite.
    scale = max(weights)
    if scale == 0.0:
        return 0.0
    mean_weight = scale * (math.fsum(value / scale for value in weights) / len(weights))
    return _bounded(1.0 - math.exp(-mean_weight))


def _decision_bias_heuristic(data: Mapping[str, Any]) -> float:
    """Combine explicit decision context using documented prototype weights.

    D = .45*loss_gain_imbalance + .30*reference_dependence
        + .25*risky_choice_rate. Prospect Theory motivates these constructs,
    but does not prescribe these coefficients. Missing context defaults to
    zero to indicate no modeled evidence, not absence of a bias.
    """
    context = data.get("decision_context", {})
    if not isinstance(context, Mapping):
        raise ValueError("decision_context must be a mapping.")
    names = ("loss_gain_imbalance", "reference_dependence", "risky_choice_rate")
    values = []
    for name in names:
        value = _finite_number(context.get(name, 0.0), f"decision_context.{name}")
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"decision_context.{name} must lie in [0.0, 1.0].")
        values.append(value)
    return _bounded(0.45 * values[0] + 0.30 * values[1] + 0.25 * values[2])


def decode_cognitive_state(telemetry_data: dict[str, Any]) -> CognitiveStateSignature:
    """Decode structured telemetry into a deterministic cognitive signature.

    Let S be normalized hesitation-weight entropy, A excess-latency anomaly,
    V latency variability, H hesitation intensity, and I/R/Q explicit decision
    context features.

        attentional_drift = .55*S*H + .45*A
        estimated_load = .45*A + .35*H + .20*V
        decision_bias = .45*I + .30*R + .25*Q

    Gating S by H avoids interpreting a diffuse distribution of uniformly
    tiny hesitation weights as strong attentional drift. This is a transparent
    modeling choice, not an empirically established law. Broadbent's Filter
    Model and Wickens' Multiple Resource Theory motivate the constructs, but
    neither theory validates these equations or weights.
    """
    if not isinstance(telemetry_data, dict):
        raise ValueError("telemetry_data must be a dictionary.")
    weights = _extract_hesitation_weights(telemetry_data)
    entropy = _normalized_shannon_entropy(weights)
    latency_anomaly, latency_variability = _latency_features(telemetry_data)
    hesitation = _hesitation_intensity(telemetry_data, weights)
    bias = _decision_bias_heuristic(telemetry_data)
    drift = _bounded(0.55 * entropy * hesitation + 0.45 * latency_anomaly)
    load = _bounded(0.45 * latency_anomaly + 0.35 * hesitation + 0.20 * latency_variability)
    bottleneck = load >= 0.70 or drift >= 0.75
    return CognitiveStateSignature(
        attentional_drift_index=drift,
        semantic_entropy=entropy,
        estimated_cognitive_load=load,
        decision_bias_risk=bias,
        attentional_bottleneck_risk=bottleneck,
    )
