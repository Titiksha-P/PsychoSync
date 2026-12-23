# Executable research evaluation

Run from the repository root with Python 3.10+ and the existing requirements installed:

```bash
python -m pip install -r requirements.txt
python research/evaluate.py
```

The runner imports and executes the repository's actual `decode_cognitive_state` and `mutate_stimulus_matrix` functions against every JSONL fixture in `research/datasets/`.

Outputs are written to `research/results/`:
- `execution_results.jsonl`: one execution record per fixture.
- `passed_cases.csv`, `failed_cases.csv`: cases with explicit accept/reject expectations.
- `safety_violations.csv`: rejected cases in safety-relevant fixture categories.
- `coverage_report.json`: totals and per-category coverage.
- `research_evaluation_report.md`: concise run report.
- `confounder_sensitivity.csv`: one-factor-at-a-time variations of latency baseline, hesitation patterns, and input availability.

Observational and contract-dependent cases are executed but left unscored when the fixture does not specify a deterministic accept/reject expectation. An execution error is not silently converted into a pass.

All inputs are synthetic software fixtures. The heuristic indices are not validated cognitive measurements and the experiment does not support clinical, causal, or population-level conclusions.
