"""Fail-closed integrity checks for the committed synthetic research corpus."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research" / "datasets"
manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
expected = manifest["generation_parameters"]["categories"]
expected_files = {f"{category}.jsonl" for category in expected}
discovered_files = {path.name for path in DATA.glob("*.jsonl")}
errors = []
for filename in sorted(discovered_files - expected_files):
    errors.append(f"unmanifested dataset: {filename}")
for filename in sorted(expected_files - discovered_files):
    errors.append(f"missing dataset: {filename}")

scored_statuses = {"accept", "reject", "reject_input"}
explicitly_unscored_statuses = {
    "contract-dependent",
    "record_only",
    "compare_counterfactual_outputs",
    "record_baseline",
}
seen = set()
total = 0
unscored = 0
for category, expected_count in expected.items():
    path = DATA / f"{category}.jsonl"
    if not path.is_file():
        continue
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            errors.append(f"{path.name}:{number}: blank records are not allowed")
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}:{number}: invalid JSON: {exc}")
            continue
        if not isinstance(row, dict):
            errors.append(f"{path.name}:{number}: record must be an object")
            continue
        case_id = row.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"{path.name}:{number}: missing nonempty case_id")
        elif case_id in seen:
            errors.append(f"{path.name}:{number}: duplicate case_id {case_id!r}")
        else:
            seen.add(case_id)
        if row.get("category") != category:
            errors.append(f"{path.name}:{number}: category must be {category!r}")
        if not isinstance(row.get("input"), dict):
            errors.append(f"{path.name}:{number}: input must be an object")
        outcome = row.get("expected_outcome")
        status = outcome.get("status") if isinstance(outcome, dict) else None
        if not isinstance(status, str) or not status.strip():
            errors.append(f"{path.name}:{number}: expected_outcome.status must be explicit")
        elif status in explicitly_unscored_statuses:
            unscored += 1
        elif status not in scored_statuses:
            errors.append(f"{path.name}:{number}: unknown expected_outcome.status {status!r}")
        rows.append(row)
    if len(rows) != expected_count:
        errors.append(f"{path.name}: manifest expects {expected_count} cases, found {len(rows)}")
    total += len(rows)

if errors:
    raise SystemExit("DATASET INTEGRITY: FAIL\n- " + "\n- ".join(errors))
print(f"DATASET INTEGRITY: PASS ({total} cases; {len(expected)} categories; unique IDs; manifest counts match; {unscored} explicitly unscored cases)")
