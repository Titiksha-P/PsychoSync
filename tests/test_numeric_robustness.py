"""Deterministic numerical edge tests for PsychoSync's documented input contracts."""
import math

import pytest
from pydantic import ValidationError

from PsychoSync.cognitive_decoder import CognitiveStateSignature, decode_cognitive_state


@pytest.mark.parametrize(
    "value",
    [float("nan"), float("inf"), -float("inf"), -1.0, 1e309, True, "0.5"],
)
def test_latency_rejects_nonfinite_negative_or_non_numeric(value):
    with pytest.raises(ValueError):
        decode_cognitive_state({"response_latencies_ms": [value]})


@pytest.mark.parametrize(
    "weights",
    [
        {"a": 1e308, "b": 1e308},
        {"a": 1e308, "b": 1.0},
        {"a": 0.0, "b": 0.0},
        {"a": 1e-300, "b": 2e-300},
    ],
)
def test_extreme_finite_hesitation_weights_produce_finite_bounded_indices(weights):
    result = decode_cognitive_state({"token_hesitation_ratios": weights})
    for name in (
        "attentional_drift_index",
        "semantic_entropy",
        "estimated_cognitive_load",
        "decision_bias_risk",
    ):
        value = getattr(result, name)
        assert math.isfinite(value)
        assert 0.0 <= value <= 1.0


@pytest.mark.parametrize("baseline", [0, -1, float("nan"), float("inf"), True])
def test_invalid_baseline_is_rejected(baseline):
    with pytest.raises(ValueError):
        decode_cognitive_state({"baseline_latency_ms": baseline})


@pytest.mark.parametrize(
    "field",
    [
        "attentional_drift_index",
        "semantic_entropy",
        "estimated_cognitive_load",
        "decision_bias_risk",
    ],
)
def test_signature_rejects_nonfinite_values(field):
    payload = dict(
        attentional_drift_index=0.0,
        semantic_entropy=0.0,
        estimated_cognitive_load=0.0,
        decision_bias_risk=0.0,
        attentional_bottleneck_risk=False,
    )
    payload[field] = float("nan")
    with pytest.raises(ValidationError):
        CognitiveStateSignature(**payload)
