"""Structural validation tests for the stimulus compiler."""
import json
import pytest
from PsychoSync.cognitive_decoder import CognitiveStateSignature
from PsychoSync.stimulus_generator import mutate_stimulus_matrix


def signature(load: float = .2, drift: float = .2, entropy: float = .3, bias: float = .4, bottleneck: bool = False) -> CognitiveStateSignature:
    return CognitiveStateSignature(attentional_drift_index=drift, semantic_entropy=entropy, estimated_cognitive_load=load, decision_bias_risk=bias, attentional_bottleneck_risk=bottleneck)


def test_bias_threshold_selects_loss_aversion_mode() -> None:
    assert mutate_stimulus_matrix(signature(bias=.65))["choice_architecture_mode"] == "loss_aversion_salience"


def test_below_threshold_selects_neutral_mode() -> None:
    assert mutate_stimulus_matrix(signature(bias=.6499))["choice_architecture_mode"] == "neutral_balanced"


def test_result_is_json_serializable() -> None:
    json.dumps(mutate_stimulus_matrix(signature()))


def test_bounds_hold_at_extreme_load() -> None:
    matrix = mutate_stimulus_matrix(signature(load=1, drift=1, bias=1))
    policy, bounds = matrix["adaptation_policy"], matrix["safety_invariants"]
    assert bounds["minimum_stimulus_density"] <= policy["stimulus_density"] <= bounds["maximum_stimulus_density"]
    assert bounds["minimum_trial_duration_ms"] <= policy["trial_duration_ms"] <= bounds["maximum_trial_duration_ms"]
    assert bounds["minimum_inter_stimulus_interval_ms"] <= policy["inter_stimulus_interval_ms"] <= bounds["maximum_inter_stimulus_interval_ms"]
    assert bounds["minimum_choices"] <= policy["choice_count"] <= bounds["maximum_choices"]


def test_gain_loss_information_stays_balanced() -> None:
    matrix = mutate_stimulus_matrix(signature(bias=.9))
    info = matrix["jspsych"]["trial_blueprint"]["stimulus_template"]["choice_information"]
    assert info["show_gain_information"] and info["show_loss_information"]
    assert info["emphasize_one_frame"] is False
    assert matrix["safety_invariants"]["risk_score_does_not_determine_option_order"]


def test_compilation_is_deterministic() -> None:
    assert mutate_stimulus_matrix(signature()) == mutate_stimulus_matrix(signature())


def test_invalid_input_type_is_rejected() -> None:
    with pytest.raises(TypeError):
        mutate_stimulus_matrix({"estimated_cognitive_load": .5})  # type: ignore[arg-type]
