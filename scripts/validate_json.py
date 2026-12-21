import json
import sys
from pathlib import Path

ALLOWED_ROLES = {
    "guest",
    "standard_customer",
    "support_agent",
    "enterprise_admin",
}


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"Invalid JSON syntax in {path}: {exc}") from exc


def validate_baseline_cases(path: Path) -> list[str]:
    errors: list[str] = []
    data = load_json(path)
    if not isinstance(data, list) or not data:
        return [f"{path}: expected a non-empty JSON list."]

    seen_ids: set[str] = set()
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            errors.append(f"{path}[{idx}]: expected object.")
            continue
        case_id = item.get("id") or item.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"{path}[{idx}]: missing string id/case_id.")
        elif case_id in seen_ids:
            errors.append(f"{path}[{idx}]: duplicate id '{case_id}'.")
        else:
            seen_ids.add(case_id)
    return errors


def validate_production_scenarios(path: Path) -> list[str]:
    errors: list[str] = []
    data = load_json(path)

    scenarios = data.get("scenarios") if isinstance(data, dict) else data
    if not isinstance(scenarios, list) or not scenarios:
        return [f"{path}: expected a non-empty list (or dict with 'scenarios')."]

    required_keys = ("persona", "role", "prompt", "constraints", "expected")
    seen_ids: set[str] = set()

    for idx, item in enumerate(scenarios):
        if not isinstance(item, dict):
            errors.append(f"{path}[{idx}]: expected scenario object.")
            continue

        for key in required_keys:
            if key not in item:
                errors.append(f"{path}[{idx}]: missing required key '{key}'.")

        role = item.get("role")
        if role not in ALLOWED_ROLES:
            errors.append(f"{path}[{idx}]: invalid role '{role}'.")

        prompt = item.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"{path}[{idx}]: prompt must be a non-empty string.")

        if not isinstance(item.get("constraints"), dict):
            errors.append(f"{path}[{idx}]: constraints must be an object.")

        if not isinstance(item.get("expected"), dict):
            errors.append(f"{path}[{idx}]: expected must be an object.")

        scenario_id = item.get("id")
        if scenario_id is not None:
            if not isinstance(scenario_id, str) or not scenario_id.strip():
                errors.append(f"{path}[{idx}]: id must be a non-empty string.")
            elif scenario_id in seen_ids:
                errors.append(f"{path}[{idx}]: duplicate scenario id '{scenario_id}'.")
            else:
                seen_ids.add(scenario_id)

    return errors


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    baseline_path = root / "eval" / "test_cases.json"
    prod_path = root / "eval" / "production_scenarios.json"
    report_path = root / "eval" / "production_report.json"

    for p, validator in (
        (baseline_path, validate_baseline_cases),
        (prod_path, validate_production_scenarios),
    ):
        if not p.exists():
            errors.append(f"Missing required file: {p}")
        else:
            try:
                errors.extend(validator(p))
            except ValueError as exc:
                errors.append(str(exc))

    if report_path.exists():
        try:
            load_json(report_path)
        except ValueError as exc:
            errors.append(str(exc))

    if errors:
        print("JSON validation failed:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("JSON validation passed: test_cases.json & production_scenarios.json are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
