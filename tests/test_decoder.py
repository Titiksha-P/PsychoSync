"""Validation tests for cognitive telemetry decoding."""
import math
import pytest
from pydantic import ValidationError
from PsychoSync.cognitive_decoder import CognitiveStateSignature, decode_cognitive_state


def telemetry() -> dict:
    return {
        "baseline_latency_ms": 1000,
        "response_latencies_ms": [950, 1000, 1050],
        "token_hesitation_ratios": {"a": .1, "b": .2, "c": .1},
        "mean_hesitation_ratio": .1,
        "decision_context": {"loss_gain_imbalance": .1, "reference_dependence": .2, "risky_choice_rate": .3},
    }


@pytest.mark.parametrize("field", ["attentional_drift_index", "semantic_entropy", "estimated_cognitive_load", "decision_bias_risk"])
@pytest.mark.parametrize("value", [-.001, 1.001, float("nan"), float("inf")])
def test_invalid_indices_are_rejected(field: str, value: float) -> None:
    data = {"attentional_drift_index": .2, "semantic_entropy": .3, "estimated_cognitive_load": .4, "decision_bias_risk": .5, "attentional_bottleneck_risk": False}
    data[field] = value
    with pytest.raises(ValidationError):
        CognitiveStateSignature(**data)


def test_decoder_returns_bounded_indices() -> None:
    result = decode_cognitive_state(telemetry())
    for field in ("attentional_drift_index", "semantic_entropy", "estimated_cognitive_load", "decision_bias_risk"):
        assert 0 <= getattr(result, field) <= 1


def test_single_token_entropy_is_zero() -> None:
    data = telemetry()
    data["token_hesitation_ratios"] = {"only": .5}
    assert decode_cognitive_state(data).semantic_entropy == 0


def test_negative_latency_is_rejected() -> None:
    data = telemetry()
    data["response_latencies_ms"] = [1000, -1]
    with pytest.raises(ValueError, match="cannot be negative"):
        decode_cognitive_state(data)


def test_nonfinite_latency_is_rejected() -> None:
    data = telemetry()
    data["response_latencies_ms"] = [1000, math.inf]
    with pytest.raises(ValueError, match="must be finite"):
        decode_cognitive_state(data)


def test_high_decision_context_increases_score() -> None:
    low, high = telemetry(), telemetry()
    high["decision_context"] = {"loss_gain_imbalance": 1, "reference_dependence": 1, "risky_choice_rate": 1}
    assert decode_cognitive_state(high).decision_bias_risk > decode_cognitive_state(low).decision_bias_risk


def test_missing_decision_context_returns_zero() -> None:
    data = telemetry()
    data.pop("decision_context")
    assert decode_cognitive_state(data).decision_bias_risk == 0
