# PsychoSync

**A behavioral cognitive modeling and adaptive choice-architecture research prototype.**

PsychoSync explores how structured behavioral telemetry—token-associated hesitation, response latency, and explicit choice-context observations—can be mapped into bounded, inspectable indices and deterministic changes to an experimental stimulus blueprint.

## Research framing

The repository separates three layers:

1. **Behavioral constructs:** attentional drift, hesitation distribution, response latency, cognitive-load hypotheses, reference dependence, and gain/loss framing.
2. **Mathematical operationalization:** normalized Shannon entropy, exponential latency transforms, transparent composite indices, and explicit thresholds.
3. **Technical realization:** validated Pydantic schemas, a deterministic stimulus compiler, simulation runtime, tests, and CI verification.

The conceptual framing draws on Broadbent's Filter Model, Wickens' Multiple Resource Theory, and Kahneman and Tversky's Prospect Theory. These theories motivate constructs and hypotheses; they do not validate the particular weights implemented here.

## Important scientific limitation

All outputs are **heuristic model indices**, not direct measurements of cognition, diagnostic assessments, or calibrated probabilities. Response latency and language hesitation have many possible causes. The synthetic timeline demonstrates the software pipeline only; it does not establish causation or empirical validity.

The `loss_aversion_salience` mode presents gain and loss information symmetrically for experimental comparison. It does not infer a participant's vulnerability in order to steer a particular choice.

## Repository layout

```text
PsychoSync/
├── .github/
│   └── workflows/
│       └── verification.yml
├── docs/
│   └── EXPERIMENTAL_WORKFLOW.md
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

## Setup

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

Install and run:

```bash
python -m pip install -r requirements.txt
python run_experiment_simulation.py
python -m pytest -q
```

## Telemetry contract

The decoder accepts a dictionary with optional fields:

- `baseline_latency_ms`: positive reference latency (default 1000 ms).
- `response_latencies_ms`: nonnegative numeric sequence.
- `token_hesitation_ratios`: mapping of token strings to nonnegative weights, or numeric sequence.
- `tokens`: alternative sequence of mappings with `hesitation_ratio`.
- `mean_hesitation_ratio`: optional explicit value in [0, 1].
- `decision_context`: mapping with `loss_gain_imbalance`, `reference_dependence`, and `risky_choice_rate`, each in [0, 1].

Malformed supplied values raise an error rather than being silently reinterpreted. Missing decision-context telemetry returns a neutral heuristic score of zero; it is not evidence that a person has no bias.

## jsPsych integration

The stimulus compiler emits a version-independent trial blueprint using a familiar `html-button-response` plugin name and millisecond timing fields. A browser adapter and a selected jsPsych version are required before a browser experiment can run. The Python simulation validates structural constraints; it does not launch jsPsych.

## Research ethics and validation

Before testing with people, preregister hypotheses and the analysis plan, obtain appropriate ethics review and informed consent, minimize collected data, and document retention and access controls. Evaluate reliability, construct relationships, confounds, uncertainty, and subgroup performance. Avoid individual-level psychological claims until supported by evidence.

## License

MIT. See [LICENSE](LICENSE).
