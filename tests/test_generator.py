"""Structural invariant tests for the stimulus compiler."""
from PsychoSync.cognitive_decoder import CognitiveStateSignature
from PsychoSync.stimulus_generator import mutate_stimulus_matrix


def signature(*, load: float, drift: float = 0.2, bias: float = 0.2, bottleneck: bool = False) -> CognitiveStateSignature:
    return CognitiveStateSignature(
        attentional_drift_index=drift,
        semantic_entropy=0.4,
        estimated_cognitive_load=load,
        decision_bias_risk=bias,
        attentional_bottleneck_risk=bottleneck,
    )


def test_high_bias_selects_loss_aversion_mode() -> None:
    matrix = mutate_stimulus_matrix(signature(load=0.4, bias=0.65))
    assert matrix["choice_architecture_mode"] == "loss_aversion_salience"
    info = matrix["jspsych"]["trial_blueprint"]["stimulus_template"]["choice_information"]
    assert info["show_gain_information"] and info["show_loss_information"]
    assert not info["emphasize_one_frame"]
    assert matrix["safety_invariants"]["risk_score_does_not_determine_option_order"] is True


def test_low_bias_selects_neutral_mode() -> None:
    assert mutate_stimulus_matrix(signature(load=0.2))["choice_architecture_mode"] == "neutral_balanced"


def test_compiled_values_respect_invariants() -> None:
    for load in (0.0, 0.3, 0.7, 1.0):
        matrix = mutate_stimulus_matrix(signature(load=load, drift=load, bias=load))
        policy = matrix["adaptation_policy"]
        bounds = matrix["safety_invariants"]
        assert bounds["minimum_stimulus_density"] <= policy["stimulus_density"] <= bounds["maximum_stimulus_density"]
        assert bounds["minimum_trial_duration_ms"] <= policy["trial_duration_ms"] <= bounds["maximum_trial_duration_ms"]
        assert bounds["minimum_inter_stimulus_interval_ms"] <= policy["inter_stimulus_interval_ms"] <= bounds["maximum_inter_stimulus_interval_ms"]
        assert bounds["minimum_choices"] <= policy["choice_count"] <= bounds["maximum_choices"]


def test_high_load_simplifies_layout() -> None:
    matrix = mutate_stimulus_matrix(signature(load=0.8, drift=0.7, bottleneck=True))
    assert matrix["jspsych"]["trial_blueprint"]["stimulus_template"]["layout"] == "single_column"


def test_result_is_json_serializable() -> None:
    import json

    json.dumps(mutate_stimulus_matrix(signature(load=0.2)))


def test_compilation_is_deterministic() -> None:
    state = signature(load=0.4, drift=0.3, bias=0.7, bottleneck=False)
    assert mutate_stimulus_matrix(state) == mutate_stimulus_matrix(state)


def test_invalid_input_type_is_rejected() -> None:
    import pytest

    with pytest.raises(TypeError):
        mutate_stimulus_matrix({"estimated_cognitive_load": 0.5})  # type: ignore[arg-type]
