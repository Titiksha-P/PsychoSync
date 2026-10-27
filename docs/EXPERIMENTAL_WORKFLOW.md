# PsychoSync Experimental Workflow

```mermaid
flowchart TD
    A[Structured behavioral telemetry] --> B[Schema and input validation]
    B --> C[Normalized hesitation entropy]
    B --> D[Exponential latency anomaly]
    B --> E[Explicit decision-context features]
    C --> F[Bounded cognitive-state signature]
    D --> F
    E --> F
    F --> G[Deterministic stimulus compiler]
    G --> H[Density and timing invariant checks]
    H --> I[jsPsych-oriented trial blueprint]
    I --> J[Version-specific browser adapter]
    J --> K[Preregistered experiment and analysis]
```

## Interpretation boundary

This pipeline operationalizes hypotheses from observable signals. It does not directly observe private mental states, diagnose fatigue, or establish causal relationships. Human studies should specify task conditions, latency baselines, exclusions, privacy safeguards, and stopping criteria before collecting data.
