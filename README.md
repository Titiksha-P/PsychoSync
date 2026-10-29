# PsychoSync

**A behavioral cognitive modeling and adaptive choice-architecture research prototype.**

PsychoSync explores how structured behavioral telemetry—token-associated hesitation, response latency, and explicit choice-context observations—can be mapped into bounded, inspectable indices and deterministic changes to an experimental stimulus blueprint.

## Research framing

The repository separates three layers:

1. **Behavioral constructs:** attentional drift, hesitation distribution, response latency, cognitive-load hypotheses, reference dependence, and gain/loss framing.
2. **Mathematical operationalization:** normalized Shannon entropy, exponential latency transforms, transparent composite indices, and explicit thresholds.
3. **Technical realization:** validated Pydantic schemas, a deterministic stimulus compiler, simulation runtime, tests, and CI verification.

The conceptual framing draws on Broadbent's Filter Model, Wickens' Multiple Resource Theory, and Kahneman and Tversky's Prospect Theory. These theories motivate constructs and hypotheses; they do not validate the particular weights implemented here.

## Scientific status: prototype, not validated psychometrics

All outputs are **proposed heuristic indices**, not direct measurements of cognition, diagnostic assessments, calibrated probabilities, or validated psychometric scales. Response latency and language hesitation have many possible causes, including task difficulty, practice, language proficiency, motor constraints, device effects, and accessibility factors. The current coefficients and thresholds are transparent design choices, not estimates fitted to participant data.

The three-phase terminal timeline uses synthetic telemetry only. Its expected progression is built into the example data and does not establish that the metrics detect fatigue, predict bias, or represent causal psychological processes. CI success establishes software checks only, not scientific validity.

The `loss_aversion_salience` mode presents gain and loss information symmetrically for experimental comparison. It does not infer a participant's vulnerability in order to steer a particular choice.

## Research protocol and validation

- [Prospective preregistration draft](docs/PREREGISTRATION.md) records hypotheses, outcomes, exclusions, and analysis commitments. It is a draft in this repository, **not an externally registered protocol or ethics approval**.
- [Evaluation plan](docs/EVALUATION_PLAN.md) specifies intercept-only, latency-only, hesitation-only, full-model, and no-adaptation baselines; held-out evaluation; reliability; calibration requirements; and ablations.
- [Behavioral metrics](BEHAVIORAL_METRICS.md) documents equations, assumptions, and thresholds.
- [Experimental workflow](docs/EXPERIMENTAL_WORKFLOW.md) shows the pipeline.

Before collecting human data, obtain appropriate ethics review and informed consent, define sample size and stopping rules, minimize data collection, and register the finalized protocol. Do not use current scores for clinical diagnosis, high-stakes judgments, or covert participant manipulation.

## Repository layout

```text
PsychoSync/
├── .github/workflows/verification.yml
├── docs/
│   ├── EVALUATION_PLAN.md
│   ├── EXPERIMENTAL_WORKFLOW.md
│   └── PREREGISTRATION.md
├── PsychoSync/
│   ├── __init__.py
│   ├── cognitive_decoder.py
│   └── stimulus_generator.py
├── tests/
│   ├── __init__.py
│   ├── test_decoder.py
│   └── test_generator.py
├── BEHAVIORAL_METRICS.md
├── LICENSE
├── README.md
├── requirements.txt
└── run_experiment_simulation.py
```

## Setup and run

Requires Python 3.11 or newer.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install and execute the deterministic synthetic simulation, then run tests:

```bash
python -m pip install -r requirements.txt
python run_experiment_simulation.py
python -m pytest -q
```

The GitHub Actions workflow also executes the simulation, tests, lint checks, and Python compilation on each push to `main` and on pull requests.

## Telemetry contract

The decoder accepts a dictionary with optional fields:

- `baseline_latency_ms`: positive reference latency (default 1000 ms).
- `response_latencies_ms`: nonnegative numeric sequence.
- `token_hesitation_ratios`: mapping of token strings to nonnegative weights, or numeric sequence.
- `tokens`: alternative sequence of mappings with `hesitation_ratio`.
- `mean_hesitation_ratio`: optional value in [0, 1].
- `decision_context`: mapping with `loss_gain_imbalance`, `reference_dependence`, and `risky_choice_rate`, each in [0, 1].

Malformed supplied values raise an error rather than being silently reinterpreted. Missing decision-context telemetry returns a neutral heuristic score of zero; it is not evidence that a person has no bias.

## jsPsych integration

The stimulus compiler emits a version-independent trial blueprint using the `html-button-response` plugin name and millisecond timing fields. A browser adapter and selected jsPsych version are required before a browser experiment can run. The Python simulation validates structural constraints; it does not launch a browser experiment.

## License

MIT. See [LICENSE](LICENSE).


## Research question

Can a transparent mapping from behavioral telemetry to constrained stimulus structure support studies of attentional demand and framing effects in controlled experiments? PsychoSync is intended to support that question as an exploratory software prototype; the current synthetic simulation does not answer it empirically.

## Selected theoretical references

- Broadbent, D. E. (1958). *Perception and Communication*. Pergamon Press.
- Kahneman, D., & Tversky, A. (1979). Prospect theory: An analysis of decision under risk. *Econometrica, 47*(2), 263–291.
- Wickens, C. D. (2002). Multiple resources and performance prediction. *Theoretical Issues in Ergonomics Science, 3*(2), 159–177.

These references motivate construct selection; they do not validate PsychoSync's formulas, coefficients, or thresholds.
