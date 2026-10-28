"""Unified behavioral/physiological bridge for PsychoSync.

This deterministic integration boundary consumes normalized EEG band-power
features and recognized speech tokens. It is a research heuristic, not a
validated neural decoder, diagnostic instrument, or psychometric measure.

Broadbent's Filter Model motivates representing selective-attention competition;
Wickens' Multiple Resource Theory motivates keeping speech and physiological
channels distinct before combining them; Prospect Theory motivates testing a
choice-architecture label. These theories do not validate the coefficients or
thresholds used here. The output preserves balanced gain/loss information and
never executes generated code.
"""
from __future__ import annotations

import math
from collections import Counter, deque
from collections.abc import Iterable, Mapping
from typing import Any, Deque

from pydantic import BaseModel, ConfigDict, Field, field_validator

DEFAULT_WINDOW_SIZE = 32
STRAIN_THRESHOLD = 0.72


class PhysiologicalSignalMatrix(BaseModel):
    """Validate normalized EEG alpha/theta spectral-power features.

    An upstream signal-processing pipeline must estimate band power and
    normalize it before construction. The strict open interval rejects zero,
    one, NaN, infinity, booleans, and nonnumeric inputs.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_assignment=True)

    eeg_alpha_spectral_power: float = Field(gt=0.0, lt=1.0)
    eeg_theta_spectral_power: float = Field(gt=0.0, lt=1.0)

    @field_validator(
        "eeg_alpha_spectral_power",
        "eeg_theta_spectral_power",
        mode="before",
    )
    @classmethod
    def validate_finite_strict_unit_interval(cls, value: Any) -> float:
        """Enforce finite numeric spectral features strictly between zero and one."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("EEG spectral power must be numeric.")
        result = float(value)
        if not math.isfinite(result) or not 0.0 < result < 1.0:
            raise ValueError(
                "EEG spectral power must be finite and strictly between 0 and 1."
            )
        return result


class PsychoSyncCognitiveBridge:
    """Fuse speech-window entropy and EEG features into a bounded payload.

    Normalized Shannon entropy is H = -sum(p_i ln(p_i))/ln(K), where p_i is
    the frequency of token i and K is the number of distinct tokens. H is zero
    for fewer than two distinct tokens and otherwise lies in [0, 1]. It
    quantifies lexical diversity, not cognitive effort or comprehension.

    theta_balance = theta_power / (alpha_power + theta_power) is a relative
    feature, not a direct workload measurement. It is sensitive to acquisition,
    preprocessing, artifacts, task conditions, and individual variation.

    The explicit prototype equation is strain = 0.5*H + 0.5*theta_balance.
    A strain at or above 0.72 labels the output loss_aversion_salience. This
    threshold is not empirically calibrated. The label is a research signal,
    not permission to manipulate a consequential choice or target a vulnerable
    participant. Gain and loss information remain equally available.
    """

    def __init__(self, window_size: int = DEFAULT_WINDOW_SIZE) -> None:
        if (
            isinstance(window_size, bool)
            or not isinstance(window_size, int)
            or window_size < 2
        ):
            raise ValueError("window_size must be an integer >= 2.")
        self._window_size = window_size
        self._tokens: Deque[str] = deque(maxlen=window_size)

    @property
    def window_size(self) -> int:
        """Return the fixed capacity of the sliding token window."""
        return self._window_size

    def push_tokens(self, tokens: Iterable[str]) -> list[str]:
        """Normalize and append tokens, retaining only the most recent window."""
        accepted: list[str] = []
        for token in tokens:
            if not isinstance(token, str):
                raise ValueError("Each speech token must be a string.")
            normalized = token.strip().casefold()
            if normalized:
                self._tokens.append(normalized)
                accepted.append(normalized)
        return accepted

    def ingest_speech_chunk(self, chunk: str) -> list[str]:
        """Split a recognized text chunk on whitespace and update the window.

        This is not speech recognition. Supply recognized tokens from a
        consented speech-to-text adapter; preserve timing and confidence
        metadata in the upstream ingestion layer if the study requires them.
        """
        if not isinstance(chunk, str):
            raise ValueError("Speech chunk must be a string.")
        return self.push_tokens(chunk.split())

    def semantic_entropy(self) -> float:
        """Return normalized Shannon entropy of the current token window."""
        if len(self._tokens) < 2:
            return 0.0
        counts = Counter(self._tokens)
        categories = len(counts)
        if categories < 2:
            return 0.0
        total = len(self._tokens)
        entropy = -math.fsum(
            (count / total) * math.log(count / total)
            for count in counts.values()
        )
        return max(0.0, min(1.0, entropy / math.log(categories)))

    @staticmethod
    def _theta_balance(signals: PhysiologicalSignalMatrix) -> float:
        """Compute a bounded relative theta feature."""
        return signals.eeg_theta_spectral_power / (
            signals.eeg_alpha_spectral_power + signals.eeg_theta_spectral_power
        )

    def compile_payload(
        self,
        signals: PhysiologicalSignalMatrix | Mapping[str, Any],
    ) -> dict[str, Any]:
        """Validate inputs and return a deterministic JSON-serializable payload."""
        matrix = (
            signals
            if isinstance(signals, PhysiologicalSignalMatrix)
            else PhysiologicalSignalMatrix.model_validate(signals)
        )
        entropy = self.semantic_entropy()
        theta_balance = self._theta_balance(matrix)
        strain = max(0.0, min(1.0, 0.5 * entropy + 0.5 * theta_balance))
        high_strain = strain >= STRAIN_THRESHOLD

        return {
            "schema_version": "1.0",
            "bridge": "PsychoSyncCognitiveBridge",
            "choice_architecture_mode": (
                "loss_aversion_salience" if high_strain else "neutral_balanced"
            ),
            "cognitive_metrics": {
                "semantic_entropy": round(entropy, 6),
                "eeg_theta_balance": round(theta_balance, 6),
                "combined_cognitive_strain_index": round(strain, 6),
                "threshold": STRAIN_THRESHOLD,
                "token_window_size": len(self._tokens),
                "token_window_capacity": self._window_size,
            },
            "physiological_signal_matrix": matrix.model_dump(mode="json"),
            "behavioral_policy": {
                "triggered": high_strain,
                "policy": (
                    "balanced_gain_loss_salience" if high_strain else "neutral_balanced"
                ),
                "show_gain_information": True,
                "show_loss_information": True,
                "emphasize_one_frame": False,
                "automated_consequential_action": False,
            },
            "interpretation_limits": [
                "Heuristic index; not a clinical or validated psychometric measure.",
                "EEG features require validated acquisition and preprocessing.",
                "Weights and threshold require preregistered empirical validation.",
            ],
        }
