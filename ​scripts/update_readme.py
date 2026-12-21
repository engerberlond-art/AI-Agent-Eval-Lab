​from __future__ import annotations

import glob
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
LOGS_GLOB = str(ROOT / "logs" / "eval_report_*.json")
PROD_REPORT_PATH = ROOT / "eval" / "production_report.json"

START_MARKER = "<!-- AUTO-EVAL:START -->"
END_MARKER = "<!-- AUTO-EVAL:END -->"


def load_latest_eval_report() -> tuple[str, dict]:
    files = sorted(glob.glob(LOGS_GLOB))
    if not files:
        raise FileNotFoundError("No eval_report_*.json found in logs/")
    latest = Path(files[-1])
    with latest.open("r", encoding="utf-8") as f:
        return latest.relative_to(ROOT).as_posix(), json.load(f)


def load_prod_report() -> dict | None:
    if not PROD_REPORT_PATH.exists():
        return None
    with PROD_REPORT_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_section() -> str:
    rel_report, report = load_latest_eval_report()
    summary = report.get("summary", {})
    total = summary.get("total_cases", 0)
    passed = summary.get("passed_cases", 0)
    rate = summary.get("pass_rate_percent", 0.0)
    avg_ms = summary.get("avg_duration_ms", 0.0)
    p50_ms = summary.get("p50_duration_ms", 0.0)
    p95_ms = summary.get("p95_duration_ms", 0.0)
    run_number = os.getenv("GITHUB_RUN_NUMBER", "local")
    timestamp = report.get("generated_at", "N/A")

    by_cat = summary.get("by_category", {})
    cat_parts = [
        f"`{cat}` ({vals.get('passed', 0)}/{vals.get('total', 0)})"
        for cat, vals in by_cat.items()
    ]
    breakdown = ", ".join(cat_parts) if cat_parts else "N/A"

    lines = [
        START_MARKER,
        "## Latest Evaluation Sync",
        f"- **Pipeline Run:** `#{run_number}`",
        f"- **Result:** `{passed}/{total} passed ({rate}%)`",
        f"- **Timestamp:** `{timestamp}`",
        f"- **Breakdown:** {breakdown}",
        f"- **Latency:** `avg: {avg_ms} ms`, `p50: {p50_ms} ms`, `p95: {p95_ms} ms`",
        f"- **Report Artifact:** `{rel_report}`",
    ]

    prod = load_prod_report()
    if isinstance(prod, dict) and "summary" in prod:
        ps = prod["summary"]
        lines.append(
            f"- **Production Simulation:** `{ps.get('passed_cases', 0)}/{ps.get('total_cases', 0)} passed` "
            f"(`avg: {ps.get('avg_duration_ms', 'N/A')} ms`, `p95: {ps.get('p95_duration_ms', 'N/A')} ms`)"
        )

    lines.append(END_MARKER)
    return "\n".join(lines)


def main() -> None:
    content = README_PATH.read_text(encoding="utf-8")
    section = build_section()

    if START_MARKER in content and END_MARKER in content:
        start_idx = content.index(START_MARKER)
        end_idx = content.index(END_MARKER) + len(END_MARKER)
        updated = content[:start_idx] + section + content[end_idx:]
    else:
        updated = content.rstrip() + "\n\n" + section + "\n"

    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")
        print("README.md updated.")
    else:
        print("README.md already up to date.")


if __name__ == "__main__":
    main()
