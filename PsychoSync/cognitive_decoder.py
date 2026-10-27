"""Behavioral telemetry decoder for PsychoSync.

Broadbent's Filter Model, Wickens' Multiple Resource Theory, and Prospect
Theory motivate construct selection but do not validate the prototype
coefficients. Outputs are deterministic heuristics, not diagnoses or direct
measurements of latent mental states.
"""
from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CognitiveStateSignature(BaseModel):
    """Validated behavioral indices in [0, 1], plus a threshold flag."""

    model_config = ConfigDict(extra="forbid", frozen=True, validate_assignment=True)

    attentional_drift_index: float = Field(description="Normalized behavioral drift index.")
    semantic_entropy: float = Field(description="Normalized entropy of token hesitation weights.")
    estimated_cognitive_load: float = Field(description="Heuristic cognitive-load estimate.")
    decision_bias_risk: float = Field(description="Prospect Theory-inspired decision-context score.")
    attentional_bottleneck_risk: bool = Field(description="Whether a predefined threshold was crossed.")

    @field_validator(
        "attentional_drift_index", "semantic_entropy",
        "estimated_cognitive_load", "decision_bias_risk", mode="before"
    )
    @classmethod
    def validate_normalized_indices(cls, value: Any) -> float:
        """Reject nonnumeric, nonfinite, or out-of-range values."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Cognitive indices must be numeric.")
        result = float(value)
        if not math.isfinite(result) or not 0.0 <= result <= 1.0:
            raise ValueError("Cognitive indices must be finite and lie in [0, 1].")
        return result


def _number(value: Any, name: str) -> float:
    """Validate one finite numeric telemetry field."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def _weights(data: Mapping[str, Any]) -> list[float]:
    """Extract hesitation weights from mapping, sequence, or token records."""
    if "token_hesitation_ratios" in data:
        raw = data["token_hesitation_ratios"]
        if isinstance(raw, Mapping):
            result = []
            for token, value in raw.items():
                if not isinstance(token, str) or not token.strip():
                    raise ValueError("Token keys must be nonempty strings.")
                result.append(_number(value, f"token_hesitation_ratios[{token!r}]"))
        elif isinstance(raw, Sequence) and not isinstance(raw, (str, bytes)):
            result = [_number(value, f"token_hesitation_ratios[{i}]") for i, value in enumerate(raw)]
        else:
            raise ValueError("token_hesitation_ratios must be a mapping or sequence.")
    elif "tokens" in data:
        raw = data["tokens"]
        if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
            raise ValueError("tokens must be a sequence of mappings.")
        result = []
        for index, token in enumerate(raw):
            if not isinstance(token, Mapping) or "hesitation_ratio" not in token:
                raise ValueError(f"tokens[{index}] must include hesitation_ratio.")
            result.append(_number(token["hesitation_ratio"], f"tokens[{index}].hesitation_ratio"))
    else:
        return []
    if any(value < 0 for value in result):
        raise ValueError("Hesitation weights cannot be negative.")
    return result


def _entropy(weights: Sequence[float]) -> float:
    """Compute normalized Shannon entropy H/log(n), returning zero if undefined."""
    if not weights or len(weights) <= 1:
        return 0.0
    total = math.fsum(weights)
    if total <= 0:
        return 0.0
    probabilities = [weight / total for weight in weights if weight > 0]
    value = -math.fsum(p * math.log(p) for p in probabilities) / math.log(len(weights))
    return max(0.0, min(1.0, value))


def _latency(data: Mapping[str, Any]) -> tuple[float, float]:
    """Apply exponential saturation to excess latency and latency variability.

    A = 1 - exp(-max(0, L/B - 1)); V = 1 - exp(-CV). Latency anomalies can
    reflect many factors and do not uniquely establish fatigue.
    """
    baseline = _number(data.get("baseline_latency_ms", 1000.0), "baseline_latency_ms")
    if baseline <= 0:
        raise ValueError("baseline_latency_ms must be positive.")
    raw = data.get("response_latencies_ms", [])
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        raise ValueError("response_latencies_ms must be a sequence.")
    values = [_number(value, f"response_latencies_ms[{i}]") for i, value in enumerate(raw)]
    if any(value < 0 for value in values):
        raise ValueError("Response latencies cannot be negative.")
    if not values:
        return 0.0, 0.0
    mean = statistics.fmean(values)
    anomaly = 1.0 - math.exp(-max(0.0, mean / baseline - 1.0))
    cv = statistics.pstdev(values) / mean if mean > 0 and len(values) > 1 else 0.0
    variability = 1.0 - math.exp(-cv)
    return max(0.0, min(1.0, anomaly)), max(0.0, min(1.0, variability))


def _hesitation_intensity(data: Mapping[str, Any], weights: Sequence[float]) -> float:
    """Estimate hesitation intensity separately from its token distribution."""
    if "mean_hesitation_ratio" in data:
        result = _number(data["mean_hesitation_ratio"], "mean_hesitation_ratio")
        if not 0 <= result <= 1:
            raise ValueError("mean_hesitation_ratio must lie in [0, 1].")
        return result
    return 1.0 - math.exp(-statistics.fmean(weights)) if weights else 0.0


def _decision_bias(data: Mapping[str, Any]) -> float:
    """Compute a Prospect Theory-inspired score from explicit decision telemetry.

    D = 0.45*I + 0.30*R + 0.25*Q. These are engineering assumptions, not
    theoretical constants. Missing decision telemetry returns zero.
    """
    context = data.get("decision_context", {})
    if not isinstance(context, Mapping):
        raise ValueError("decision_context must be a mapping.")
    keys = ("loss_gain_imbalance", "reference_dependence", "risky_choice_rate")
    values = [_number(context.get(key, 0.0), f"decision_context.{key}") for key in keys]
    if any(not 0 <= value <= 1 for value in values):
        raise ValueError("Decision-context fields must lie in [0, 1].")
    return 0.45 * values[0] + 0.30 * values[1] + 0.25 * values[2]


def decode_cognitive_state(telemetry_data: dict[str, Any]) -> CognitiveStateSignature:
    """Decode signals into bounded, deterministic cognitive-state hypotheses.

    Let S be normalized entropy, A excess latency anomaly, V latency variability,
    and H hesitation intensity. Drift=.55S+.45A; load=.45A+.35H+.20V.
    Flag a possible bottleneck when load >= .70 or drift >= .75.

    Broadbent's Filter Model motivates capacity-sensitive attention hypotheses;
    Wickens' Multiple Resource Theory motivates distinct task demands. Neither
    theory validates these particular equations or makes outputs direct
    measurements of cognition.
    """
    if not isinstance(telemetry_data, dict):
        raise ValueError("telemetry_data must be a dictionary.")
    weights = _weights(telemetry_data)
    entropy = _entropy(weights)
    anomaly, variability = _latency(telemetry_data)
    intensity = _hesitation_intensity(telemetry_data, weights)
    bias = _decision_bias(telemetry_data)
    drift = max(0.0, min(1.0, 0.55 * entropy + 0.45 * anomaly))
    load = max(0.0, min(1.0, 0.45 * anomaly + 0.35 * intensity + 0.20 * variability))
    return CognitiveStateSignature(
        attentional_drift_index=drift,
        semantic_entropy=entropy,
        estimated_cognitive_load=load,
        decision_bias_risk=bias,
        attentional_bottleneck_risk=load >= 0.70 or drift >= 0.75,
    )
