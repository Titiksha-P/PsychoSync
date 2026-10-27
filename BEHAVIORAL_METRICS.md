# Behavioral Metrics and Mathematical Operationalization

## Purpose

This document specifies the behavioral constructs and deterministic transformations used by PsychoSync. These are transparent engineering hypotheses, not validated psychometric scales. Weights and thresholds require empirical evaluation.

## 1. Hesitation-distribution entropy

Given nonnegative token-associated hesitation weights (w_i), define (p_i=w_i/sum_jw_j) when the total weight is positive. Shannon entropy is:

[
H=-sum_{i:p_i>0}p_iln(p_i).
]

For (n>1), normalized entropy is (S=H/ln(n)), bounded in [0, 1]. Zero total weight or fewer than two observations returns 0. Entropy describes dispersion, not overall hesitation magnitude; the implementation therefore keeps a separate hesitation-intensity feature.

Tokenization, sampling, language, and the operational definition of hesitation can affect this distribution and should be documented in empirical studies.

## 2. Response-latency anomaly

Let (L) be mean response latency and (B>0) the reference latency:

[
A=1-expleft(-maxleft(0,rac{L}{B}-1ight)ight).
]

This exponential curve is zero at or below baseline and asymptotically approaches 1 with excess latency. It is a bounded anomaly transform, not a fatigue detector. Baseline choice, practice, task difficulty, device latency, and accessibility factors can affect measurements.

Latency variability uses coefficient of variation (CV=sigma_L/ar L) for positive means and multiple observations, transformed as (V=1-exp(-CV)).

## 3. Hesitation intensity

If telemetry explicitly supplies mean hesitation intensity (H_i), it must be in [0, 1]. Otherwise the model transforms the mean nonnegative token weight:

[
H_i=1-exp(-overline{w}).
]

This fallback is a modeling convention. Weight units must be consistent across observations.

## 4. Composite attentional drift and estimated load

The prototype composites are:

[
D_a=0.55S+0.45A
]

[
C=0.45A+0.35H_i+0.20V.
]

Here (D_a) is attentional drift and (C) is estimated load. Both remain in [0, 1] because inputs are bounded and coefficients are nonnegative and sum to one.

Broadbent's Filter Model is a historical account of selective attention under capacity limitations. Wickens' Multiple Resource Theory emphasizes interference among task demands that draw on overlapping resources. These perspectives motivate evaluating multiple behavioral features but do not validate the equations.

The bottleneck flag is raised when (Cgeq0.70) or (D_ageq0.75). These thresholds are software policy settings, not established human limits.

## 5. Prospect Theory-inspired decision-context heuristic

The decoder accepts explicit context fields:

- (I): loss/gain framing imbalance.
- (R): reference dependence.
- (Q): risky-choice rate.

Each is bounded in [0, 1]. The prototype computes:

[
D_b=0.45I+0.30R+0.25Q.
]

Prospect Theory motivates studying reference dependence, asymmetric responses to gains and losses, and risky choice. These coefficients are not prescribed by that theory and are not fitted. The score should be called a heuristic, not a validated probability. When context is absent, the implementation returns 0 to signify no modeled evidence—not proof that bias is absent.

## 6. Stimulus compilation and deterministic bounds

For load (C) and drift (D_a):

[
mathrm{density}=operatorname{clamp}(0.70-0.35C-0.15D_a,0.20,0.70)
]

[
mathrm{duration}_{ms}=operatorname{clamp}(5000-2500C,1500,5000)
]

[
mathrm{ISI}_{ms}=operatorname{clamp}(250+750C,250,1000)
]

[
mathrm{choices}=operatorname{round}(operatorname{clamp}(4-2C,2,4)).
]

These deterministic limits avoid unbounded changes to density or duration. They are not universal perceptual thresholds.

At decision-bias heuristic (D_bgeq0.65), the compiler emits `loss_aversion_salience` with balanced gain/loss content. Option order remains preregistered and counterbalanced, not determined by the risk score.

## 7. Validation plan

For a credible empirical program:

1. Specify operational definitions and data collection before observing outcomes.
2. Evaluate convergent and discriminant validity against suitable measures.
3. Test test-retest reliability and confounds such as task difficulty, latency, language proficiency, and motor constraints.
4. Fit weights on training data and evaluate calibration on independent data.
5. Report uncertainty, missingness, subgroup performance, and limitations.
6. Use consent, data minimization, secure storage, and appropriate research ethics review.

Do not use these scores for clinical diagnosis, high-stakes judgments, or covert participant manipulation.
