# Preregistration: PsychoSync Pilot

**Status: proposed protocol; not preregistered with an external registry.** This file records the hypotheses and analysis decisions before any human data collection. A Git commit timestamp is not a substitute for an independent preregistration timestamp or ethics approval.

## Research question

Do within-person increases in response latency and token-associated hesitation covary with performance on a defined choice task, and does a pre-specified, non-directive simplification of the interface affect response accuracy and completion time?

## Hypotheses

- **H1 (association):** Within a participant and task condition, response-latency anomaly will be positively associated with trial-level response time after accounting for trial difficulty and practice/order.
- **H2 (hesitation signal):** The pre-defined hesitation-distribution features will show a measurable association with independently recorded task outcomes, but direction and magnitude are treated as empirical questions rather than assumed facts.
- **H3 (interface adaptation):** A simplified layout condition will reduce median response time or improve accuracy for trials classified as high-load by the pre-specified rule, without materially reducing accuracy in the full sample.
- **H4 (bias construct):** The Prospect Theory-inspired score will be evaluated for association with explicit, experimentally defined reference-dependence and gain/loss framing effects. It will not be treated as an individual's latent vulnerability or a calibrated probability.

## Design

Use a within-subject randomized/counterbalanced design with (a) a standard layout and (b) a simplified layout. Manipulate gain/loss framing only as an approved, balanced experimental factor; present equivalent gain and loss information and counterbalance order. Define task, stimuli, eligibility, exclusions, sample size, stopping rule, and the primary outcome before collection.

The current three-phase terminal simulation uses synthetic data only. It is a software demonstration, not a human experiment and not evidence for H1–H4.

## Outcomes

- **Primary:** trial-level accuracy and response time, separately reported.
- **Secondary:** omission rate, completion rate, subjective workload from a named validated instrument if approved, and response-time variability.
- **Model outputs:** attentional drift, normalized hesitation entropy, estimated cognitive load, and decision-context heuristic, all explicitly exploratory until validated.

## Exclusions and data handling

Predefine invalid trials, technical failures, minimum usable trials, and response-time trimming without inspecting condition effects. Record reasons for every exclusion. Avoid collecting raw free text unless essential; prefer minimized, consented features. Do not infer sensitive attributes. Store participant identifiers separately, restrict access, define a retention period, and report aggregate results.

## Analysis commitments

1. Publish descriptive distributions, missingness, exclusions, and uncertainty intervals.
2. Compare standard and simplified conditions using a model appropriate to the outcome (e.g., logistic mixed-effects model for accuracy; log-response-time mixed-effects model for latency), including participant and item effects where supported.
3. Include trial difficulty, practice/order, and condition as pre-specified covariates.
4. Report effect sizes and confidence intervals; do not rely on p-values alone.
5. Compare model features against simple baselines and held-out participants/trials. Prevent leakage by splitting at participant level when evaluating generalization to new people.
6. Report calibration and subgroup performance only where sample size and ethics permit. Treat small-sample subgroup estimates as exploratory.
7. Document deviations from this plan and label post-hoc analyses as exploratory.

## Ethics and registration

Before recruiting participants, obtain the required institutional ethics approval, informed consent, accessibility review, and data-protection review. Register the final protocol and analysis plan on an appropriate public or institutional registry before observing outcome data. Do not use outputs for clinical diagnosis, hiring, education grading, financial eligibility, or other high-stakes decisions.

## Change log

- Initial protocol committed as a prospective plan. No human data are represented in this repository.
