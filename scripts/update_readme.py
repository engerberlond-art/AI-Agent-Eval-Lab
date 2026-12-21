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
        return {"file": "none", "status": "no logs"}
    latest = files[-1]
    data = load_json(latest)
    return {
        "file": os.path.basename(latest),
        "keys": list(data.keys()) if isinstance(data, dict) else type(data).__name__,
    }


def build_section() -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    log_info = latest_log_summary()
    prod_report = load_json("eval/production_report.json")

    lines = [
        START_MARKER,
        "### Latest Evaluation Sync",
        f"- **Last synced:** {now}",
        f"- **Latest log:** `{log_info.get('file', 'none')}`",
    ]

    if isinstance(prod_report, dict):
        summary = prod_report.get("summary") or prod_report
        lines.append(f"- **Production report:** `{json.dumps(summary, ensure_ascii=False)[:240]}`")
    else:
        lines.append("- **Production report:** not available")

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
