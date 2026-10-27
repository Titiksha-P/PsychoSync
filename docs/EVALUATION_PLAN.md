# Evaluation Plan

## 1. Validation boundary

PsychoSync currently implements deterministic transformations over synthetic or user-supplied structured telemetry. Its outputs are **proposed computational indices**, not empirically validated psychometric measurements, probabilities, or direct readings of mental state. Broadbent's Filter Model, Wickens' Multiple Resource Theory, and Prospect Theory motivate constructs; they do not validate the code's coefficients or thresholds.

## 2. Baseline comparisons

Evaluate every candidate model against the following pre-specified baselines:

1. **Intercept-only baseline:** predicts the training-set mean (continuous outcome) or prevalence (binary outcome).
2. **Latency-only baseline:** uses response latency and task/order covariates, but no language-derived feature.
3. **Hesitation-only baseline:** uses pre-defined hesitation features, but no latency feature.
4. **Full PsychoSync feature set:** combines latency, hesitation entropy/intensity, variability, and explicit decision-context variables.
5. **No-adaptation interface:** standard stimulus layout and timing.
6. **Adaptive interface:** deterministic simplified layout and bounded timing policy, compared under randomized/counterbalanced conditions.

Do not compare only against a deliberately weak baseline. Report whether the added features improve held-out performance and whether the improvement is practically meaningful.

## 3. Data and splits

- Start with unit tests and generated synthetic cases for implementation correctness only.
- For human data, use an ethics-approved protocol and informed consent.
- Split by participant for claims about generalization to new participants; avoid random trial-level splits that leak participant-specific patterns across train/test.
- Keep a locked test set or use nested cross-validation when tuning coefficients.
- Record task difficulty, device, language, practice/order, accessibility accommodations, and missingness when appropriate and consented.

## 4. Metrics

- **Accuracy:** balanced accuracy, sensitivity/specificity where appropriate, and confusion matrix for categorical outcomes.
- **Continuous outcomes:** MAE/RMSE and confidence intervals.
- **Response time:** median and distributional summaries; model log response time where assumptions warrant it.
- **Calibration:** Brier score/calibration plots only if a probabilistic prediction is actually trained and calibrated. Current bounded heuristic scores must not be described as probabilities.
- **Reliability:** test-retest and within-session stability under comparable task conditions.
- **Construct validity:** convergent and discriminant relationships with suitable independently measured constructs.
- **Adaptation utility:** accuracy, response time, omission rate, workload, and participant preference in randomized comparisons.
- **Robustness/fairness:** performance and error rates across adequately powered groups; report uncertainty and avoid overinterpreting small samples.

## 5. Statistical plan

For accuracy, consider logistic mixed-effects regression; for response time, consider log-normal or log-response-time mixed-effects models. Include participant and item effects when the design supports them. Predefine primary outcomes, contrasts, exclusions, multiplicity handling, sample-size rationale, and stopping rule. Report effect sizes and confidence intervals, not only significance tests.

## 6. Ablations and sensitivity

- Remove each feature family in turn.
- Vary the 0.65 choice-architecture threshold and bottleneck thresholds in a sensitivity analysis.
- Compare alternative latency baselines and entropy handling.
- Test missing and malformed telemetry.
- Evaluate whether the result survives plausible changes to heuristic weights.
- Separate all exploratory tuning from final held-out evaluation.

## 7. Decision rules

Do not claim validation merely because CI passes or synthetic outputs follow the expected direction. Claim empirical support only if the pre-specified analysis on appropriate data supports it, report uncertainty and limitations, and replicate on an independent sample. Do not use the current indices for diagnosis, covert manipulation, or high-stakes individual decisions.
