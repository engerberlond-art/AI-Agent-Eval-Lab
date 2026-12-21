import glob
import json
import os
from datetime import datetime, timezone

README_PATH = "README.md"
START_MARKER = "<!-- AUTO-EVAL:START -->"
END_MARKER = "<!-- AUTO-EVAL:END -->"


def load_json(path: str):
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def latest_log_summary() -> dict:
    files = sorted(glob.glob("logs/*.json"))
    if not files:
        return {"file": "none"}
    latest = files[-1]
    return {"file": os.path.basename(latest)}


def _case_passed(case: dict) -> bool:
    if not isinstance(case, dict):
        return False
    if isinstance(case.get("passed"), bool):
        return case["passed"]
    if isinstance(case.get("match"), bool):
        return case["match"]
    actual = case.get("actual")
    if isinstance(actual, dict):
        if isinstance(actual.get("passed"), bool):
            return actual["passed"]
        if actual.get("status") == "PASS":
            return True
    return case.get("status") == "PASS"


def format_production_summary(prod_report: dict | None) -> list[str]:
    if not isinstance(prod_report, dict):
        return ["- **Production report:** not available"]

    total = prod_report.get("total_scenarios", 0)
    passed = prod_report.get("passed", 0)
    pass_rate = prod_report.get("pass_rate_pct", 0.0)
    avg_ms = prod_report.get("avg_latency_ms", 0.0)
    p50_ms = prod_report.get("p50_latency_ms", 0.0)
    p95_ms = prod_report.get("p95_latency_ms", 0.0)

    lines = [
        f"- **Production summary:** `{passed}/{total}` passed (`{pass_rate}%`) | "
        f"`avg: {avg_ms} ms`, `p50: {p50_ms} ms`, `p95: {p95_ms} ms`"
    ]

    results = prod_report.get("results")
    if isinstance(results, list) and results:
        compact = [
            f"{r.get('id', 'CASE')} ({r.get('role', 'n/a')}): {'PASS' if _case_passed(r) else 'FAIL'}"
            for r in results
            if isinstance(r, dict)
        ]
        lines.append(f"- **Production cases ({len(compact)}):** " + ", ".join(compact))

    return lines


def build_section() -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    log_info = latest_log_summary()
    prod_report = load_json("eval/production_report.json")

    lines = [
        START_MARKER,
        "### Latest Evaluation Sync",
        f"- **Last synced:** `{now}`",
        f"- **Latest log:** `{log_info.get('file', 'none')}`",
    ]
    lines.extend(format_production_summary(prod_report))
    lines.append(END_MARKER)
    return "\n".join(lines)


def main() -> None:
    if not os.path.exists(README_PATH):
        raise FileNotFoundError("README.md not found in workspace")

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()

    section = build_section()

    if START_MARKER in readme and END_MARKER in readme:
        start_idx = readme.index(START_MARKER)
        end_idx = readme.index(END_MARKER) + len(END_MARKER)
        updated = readme[:start_idx] + section + readme[end_idx:]
    else:
        updated = readme.rstrip() + "\n\n" + section + "\n"

    if updated != readme:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
        print("README.md updated.")
    else:
        print("README.md already up to date.")


if __name__ == "__main__":
    main()
