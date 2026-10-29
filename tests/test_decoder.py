"""Validation and behavior tests for the cognitive decoder."""
import pytest
from pydantic import ValidationError

from PsychoSync.cognitive_decoder import CognitiveStateSignature, decode_cognitive_state


def test_indices_are_bounded() -> None:
    fields = (
        "attentional_drift_index", "semantic_entropy",
        "estimated_cognitive_load", "decision_bias_risk",
    )
    for field in fields:
        payload = {
            "attentional_drift_index": 0.1,
            "semantic_entropy": 0.1,
            "estimated_cognitive_load": 0.1,
            "decision_bias_risk": 0.1,
            "attentional_bottleneck_risk": False,
        }
        payload[field] = 1.5
        with pytest.raises(ValidationError):
            CognitiveStateSignature(**payload)


def test_decoder_returns_valid_signature() -> None:
    result = decode_cognitive_state({
        "baseline_latency_ms": 1000,
        "response_latencies_ms": [1000, 1200, 1100],
        "token_hesitation_ratios": {"maybe": 0.2, "perhaps": 0.4, "wait": 0.3},
        "decision_context": {
            "loss_gain_imbalance": 0.8,
            "reference_dependence": 0.7,
            "risky_choice_rate": 0.6,
        },
    })
    assert isinstance(result, CognitiveStateSignature)
    for value in (
        result.attentional_drift_index, result.semantic_entropy,
        result.estimated_cognitive_load, result.decision_bias_risk,
    ):
        assert 0.0 <= value <= 1.0


def test_empty_telemetry_has_bounded_neutral_indices() -> None:
    result = decode_cognitive_state({})
    assert result.semantic_entropy == 0.0
    assert result.decision_bias_risk == 0.0
    assert result.attentional_bottleneck_risk is False


def test_low_hesitation_does_not_create_high_drift_from_entropy_alone() -> None:
    result = decode_cognitive_state({
        "baseline_latency_ms": 1000,
        "response_latencies_ms": [980, 1000, 1020],
        "token_hesitation_ratios": {"a": 0.02, "b": 0.02, "c": 0.02},
        "mean_hesitation_ratio": 0.02,
    })
    assert result.semantic_entropy == pytest.approx(1.0)
    assert result.attentional_drift_index < 0.05


@pytest.mark.parametrize("bad_latency", [-1, float("nan"), float("inf")])
def test_invalid_latencies_are_rejected(bad_latency: float) -> None:
    with pytest.raises(ValueError):
        decode_cognitive_state({"response_latencies_ms": [bad_latency]})


def test_nonfinite_index_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CognitiveStateSignature(
            attentional_drift_index=float("nan"),
            semantic_entropy=0.0,
            estimated_cognitive_load=0.0,
            decision_bias_risk=0.0,
            attentional_bottleneck_risk=False,
        )


@pytest.mark.parametrize("field,value", [
    ("attentional_drift_index", -0.001),
    ("attentional_drift_index", 1.001),
    ("semantic_entropy", -0.001),
    ("semantic_entropy", 1.001),
    ("estimated_cognitive_load", -0.001),
    ("estimated_cognitive_load", 1.001),
    ("decision_bias_risk", -0.001),
    ("decision_bias_risk", 1.001),
    ("attentional_drift_index", float("inf")),
    ("semantic_entropy", float("nan")),
    ("estimated_cognitive_load", float("inf")),
    ("decision_bias_risk", float("nan")),
])
def test_all_indices_reject_out_of_range_or_nonfinite_values(field: str, value: float) -> None:
    payload = {
        "attentional_drift_index": 0.1,
        "semantic_entropy": 0.1,
        "estimated_cognitive_load": 0.1,
        "decision_bias_risk": 0.1,
        "attentional_bottleneck_risk": False,
    }
    payload[field] = value
    with pytest.raises(ValidationError):
        CognitiveStateSignature(**payload)


def test_single_token_entropy_is_zero() -> None:
    result = decode_cognitive_state({"token_hesitation_ratios": {"only": 0.5}})
    assert result.semantic_entropy == 0.0


def test_high_decision_context_increases_score() -> None:
    low = decode_cognitive_state({"decision_context": {
        "loss_gain_imbalance": 0.1, "reference_dependence": 0.2, "risky_choice_rate": 0.3,
    }})
    high = decode_cognitive_state({"decision_context": {
        "loss_gain_imbalance": 1.0, "reference_dependence": 1.0, "risky_choice_rate": 1.0,
    }})
    assert high.decision_bias_risk > low.decision_bias_risk


def test_missing_decision_context_returns_zero() -> None:
    result = decode_cognitive_state({"response_latencies_ms": [1000]})
    assert result.decision_bias_risk == 0.0
