# PsychoSync

**A behavioral cognitive modeling prototype for adaptive experimental choice architecture.**

PsychoSync explores how linguistic hesitation, response latency, and explicit
decision-context observations can be operationalized as bounded indices and
compiled into deterministic experimental configurations.

> **Scientific status:** This is an exploratory heuristic model, not a
> validated psychometric instrument, clinical tool, or direct measurement of
> latent cognitive states. Weights and thresholds require empirical validation.

## Research question

Can a transparent mapping from behavioral telemetry to constrained stimulus
structure support studies of attentional demand and framing effects in
controlled experiments?

## Architecture

```text
Behavioral telemetry
  -> construct operationalization
  -> CognitiveStateSignature (Pydantic v2)
  -> deterministic stimulus compiler
  -> jsPsych-oriented trial blueprint
  -> browser adapter + preregistered experiment
```

## Behavioral science foundation

- Shannon entropy describes dispersion among supplied token hesitation weights.
- Broadbent's Filter Model motivates questions about selective attention.
- Wickens' Multiple Resource Theory motivates examination of competing task demands.
- Prospect Theory motivates study of reference dependence and gain/loss framing.

These theories motivate construct selection but do not validate the coefficients.
See [BEHAVIORAL_METRICS.md](BEHAVIORAL_METRICS.md) for the model equations.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`

macOS/Linux: `source .venv/bin/activate`

```bash
python -m pip install -r requirements-dev.txt
python run_experiment_simulation.py
python -m pytest -q
```

## Implementation notes

The compiler returns a jsPsych-oriented blueprint; a browser adapter and
compatible jsPsych installation are needed for a live browser experiment.
Randomization should be seeded, documented, and preregistered.

At decision-bias heuristic >= 0.65, `loss_aversion_salience` labels a balanced
framing condition: gain and loss information remain visible, and the score
does not determine option order or favor a particular response.

Slow responses may reflect reading speed, motor input, language proficiency,
accessibility needs, interruption, or task difficulty—not only fatigue. Do not
use these indices for high-stakes individual decisions. Human-subject research
requires applicable ethics review, informed consent, data minimization, and
clear retention/access policies. The included simulation uses synthetic data.

## License

MIT. See [LICENSE](LICENSE).
