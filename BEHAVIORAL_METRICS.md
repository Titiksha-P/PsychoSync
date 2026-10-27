# Behavioral Metrics and Mathematical Operationalization

## Scientific scope

PsychoSync is an exploratory deterministic framework mapping behavioral
telemetry to bounded indices and a constrained experiment setup. It is not a
validated psychometric scale or a direct measurement of latent mental states.

## Constructs and interpretation boundaries

| Output | Operational input | Interpretation boundary |
|---|---|---|
| `semantic_entropy` | Distribution of token-associated hesitation weights | Dispersion across supplied weights, not validated semantic uncertainty |
| `attentional_drift_index` | Hesitation entropy and excess latency | Deviation from selected reference |
| `estimated_cognitive_load` | Latency anomaly, hesitation intensity, variability | Heuristic composite, not physiological load |
| `decision_bias_risk` | Framing imbalance, reference dependence, risky-choice rate | Prospect Theory-inspired decision-context score |
| `attentional_bottleneck_risk` | Thresholds on drift and load | Deterministic flag, not diagnosis |

## Equations

Given nonnegative token hesitation weights `w_i`, set `p_i = w_i / sum(w_i)`
when the sum is positive. Shannon entropy is `H = -sum(p_i ln(p_i))`;
for `n > 1`, normalized entropy is `S = H / ln(n)`. A single token or
zero total weight yields zero.

For observed mean latency `L` and positive reference latency `B`, excess
latency anomaly is `A = 1 - exp(-max(0, L / B - 1))`. Variability is
`V = 1 - exp(-CV)`, where CV is the population standard deviation divided
by mean latency. These transforms bound scores but do not establish a causal
relationship between latency and fatigue.

Hesitation intensity `H_i` is an explicit mean ratio in `[0, 1]` or
`1 - exp(-mean(w_i))`.

Prototype composites:
- `attentional_drift_index = 0.55 S + 0.45 A`
- `estimated_cognitive_load = 0.45 A + 0.35 H_i + 0.20 V`
- `decision_bias_risk = 0.45 I + 0.30 R + 0.25 Q`

Here I is framing imbalance, R is reference dependence, and Q is risky-choice
rate. Weights are prototype assumptions, not theoretical constants.
Prospect Theory motivates hypotheses about reference dependence and framing
asymmetry; it does not prescribe these coefficients.

The bottleneck flag is true when estimated load >= 0.70 or drift >= 0.75.
The stimulus compiler bounds density, duration, interval, and choice count.
At decision-bias score >= 0.65 it selects `loss_aversion_salience`, preserving
balanced gain/loss information and never using the score to pick a preferred
choice.

## Theory relationship

Broadbent's Filter Model motivates questions about selective attention under
capacity constraints. Wickens' Multiple Resource Theory motivates consideration
of overlapping perceptual, cognitive, and response demands. Kahneman and
Tversky's Prospect Theory motivates study of reference dependence and framing.
These theories do not validate the prototype formulas.

## Validation roadmap

1. Preregister hypotheses, exclusions, randomization, and primary outcomes.
2. Calibrate reference latency and inspect telemetry quality before recruitment.
3. Pilot reliability and construct validity.
4. Compare outputs against appropriate behavioral measures and report uncertainty.
5. Obtain applicable ethics review and informed consent; minimize and protect data.

## Selected references

- Broadbent, D. E. (1958). *Perception and Communication*. Pergamon Press.
- Kahneman, D., & Tversky, A. (1979). Prospect theory: An analysis of decision
  under risk. *Econometrica, 47*(2), 263–291.
- Wickens, C. D. (2002). Multiple resources and performance prediction.
  *Theoretical Issues in Ergonomics Science, 3*(2), 159–177.
