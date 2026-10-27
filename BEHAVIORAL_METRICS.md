# Behavioral Metrics and Mathematical Operationalization

## Purpose and validation boundary

This document specifies proposed constructs and deterministic transformations in PsychoSync. These are transparent modeling hypotheses, not validated psychometric scales. The equations, coefficients, thresholds, and interpretations require empirical testing. Passing software tests is evidence of implementation behavior only, not psychological validity.

## 1. Hesitation-distribution entropy

Given nonnegative token-associated hesitation weights \(w_i\), define \(p_i=w_i/\sum_jw_j\) when the total weight is positive. Shannon entropy is:

\[
H=-\sum_{i:p_i>0}p_i\ln(p_i).
\]

For \(n>1\), normalized entropy is \(S=H/\ln(n)\), bounded in [0, 1]. Zero total weight or fewer than two observations returns 0.

**Interpretation limit:** S measures the relative dispersion of supplied weights, not the magnitude of hesitation, semantic uncertainty, cognitive load, or attentional drift by itself. Uniform weights have maximal normalized entropy even if every weight is tiny. The model therefore keeps a separate hesitation-intensity term and gates entropy by intensity in the drift composite. The quality of tokenization, sampling, language, and hesitation annotations must be evaluated.

## 2. Response-latency anomaly

Let \(L\) be mean response latency and \(B>0\) the reference latency:

\[
A=1-\exp\left(-\max\left(0,\frac{L}{B}-1\right)\right).
\]

This curve is zero at or below baseline and asymptotically approaches 1 with excess latency. It measures deviation from a chosen reference, not fatigue as a cause. Baseline choice, practice, task difficulty, device latency, and accessibility factors can affect observations.

Latency variability uses coefficient of variation \(CV=\sigma_L/\bar L\) for positive means and multiple observations, transformed as \(V=1-\exp(-CV)\).

## 3. Hesitation intensity

If telemetry explicitly supplies mean hesitation intensity \(H_i\), it must be in [0, 1]. Otherwise the model transforms the mean nonnegative token weight:

\[
H_i=1-\exp(-\overline{w}).
\]

This fallback is a modeling convention; weight units must be consistent across observations.

## 4. Composite attentional drift and estimated load

The current prototype composites are:

\[
D_a=0.55(S\cdot H_i)+0.45A
\]

\[
C=0.45A+0.35H_i+0.20V.
\]

Here \(D_a\) is the attentional-drift heuristic and \(C\) is the estimated-load heuristic. Both remain in [0, 1] because inputs are bounded and coefficients are nonnegative and sum to one. Gating entropy by intensity prevents a uniform distribution of tiny hesitation weights from producing high drift on its own. This adjustment is a reasoned modeling safeguard, not a validated psychological law.

Broadbent's Filter Model is a historical account of selective attention under capacity limitations. Wickens' Multiple Resource Theory emphasizes interference among task demands that draw on overlapping resources. These perspectives motivate evaluating multiple behavioral features but do not validate these equations.

The bottleneck flag is raised when \(C\geq0.70\) or \(D_a\geq0.75\). These are software policy thresholds, not established human limits.

## 5. Prospect Theory-inspired decision-context heuristic

The decoder accepts explicit context fields:

- \(I\): operationalized loss/gain framing imbalance.
- \(R\): operationalized reference dependence.
- \(Q\): risky-choice rate in a defined task.

Each is bounded in [0, 1]. The prototype computes:

\[
D_b=0.45I+0.30R+0.25Q.
\]

Prospect Theory motivates studying reference dependence, asymmetric responses to gains and losses, and risky choice. These coefficients are not prescribed by that theory and are not fitted. The score is a heuristic, not a validated probability or an individual's latent vulnerability. When context is absent, zero means no modeled evidence was supplied—not proof that bias is absent.

## 6. Stimulus compilation and deterministic bounds

For load \(C\) and drift \(D_a\):

\[
\mathrm{density}=\operatorname{clamp}(0.70-0.35C-0.15D_a,0.20,0.70)
\]

\[
\mathrm{duration}_{ms}=\operatorname{clamp}(5000-2500C,1500,5000)
\]

\[
\mathrm{ISI}_{ms}=\operatorname{clamp}(250+750C,250,1000)
\]

\[
\mathrm{choices}=\operatorname{round}(\operatorname{clamp}(4-2C,2,4)).
\]

These deterministic bounds avoid unbounded changes to density or timing. They are engineering safeguards, not universal perceptual thresholds.

At decision-bias heuristic \(D_b\geq0.65\), the compiler emits `loss_aversion_salience` with balanced gain/loss content. Option order remains preregistered and counterbalanced, not determined by the risk score.

## 7. Validation requirements

1. Specify operational definitions, outcomes, exclusions, and analysis before human data collection.
2. Compare against intercept-only, latency-only, hesitation-only, and no-adaptation baselines.
3. Evaluate reliability and convergent/discriminant validity against suitable independent measures.
4. Tune weights only on training data and evaluate on held-out participants; avoid participant leakage.
5. Report effect sizes, confidence intervals, missingness, uncertainty, and adequately powered subgroup performance.
6. Run ablations and sensitivity analyses for weights, thresholds, and latency baselines.
7. Obtain appropriate ethics review and informed consent; minimize collection and secure retained data.

Do not use these scores for clinical diagnosis, high-stakes judgments, or covert participant manipulation. See [the preregistration draft](docs/PREREGISTRATION.md) and [evaluation plan](docs/EVALUATION_PLAN.md).
