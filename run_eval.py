import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from agent.core import SimpleEvalAgent
from eval.evaluator import evaluate_run, summarize_results


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = math.ceil((pct / 100.0) * len(ordered)) - 1
    idx = max(0, min(idx, len(ordered) - 1))
    return round(ordered[idx], 3)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    test_cases_path = base_dir / "eval" / "test_cases.json"
    logs_dir = base_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    with test_cases_path.open("r", encoding="utf-8") as f:
        test_cases = json.load(f)

    agent = SimpleEvalAgent(name="BaselineAgent")
    detailed_results = []
    evaluations = []
    latencies_ms: list[float] = []

    for case in test_cases:
        task_text = (
            case.get("task")
            or case.get("prompt")
            or case.get("input")
            or case.get("query")
            or ""
        )
        start = perf_counter()
        run_output = agent.run(task_text)
        elapsed_ms = round((perf_counter() - start) * 1000, 3)

        if isinstance(run_output, dict):
            existing_latency = run_output.get("latency_ms")
            if not isinstance(existing_latency, (int, float)) or existing_latency <= 0:
                run_output["latency_ms"] = elapsed_ms
            existing_duration = run_output.get("duration_ms")
            if not isinstance(existing_duration, (int, float)) or existing_duration <= 0:
                run_output["duration_ms"] = run_output["latency_ms"]
            latencies_ms.append(float(run_output["duration_ms"]))

        eval_output = evaluate_run(case, run_output)
        if isinstance(eval_output, dict) and isinstance(run_output, dict):
            eval_output.setdefault("latency_ms", run_output["latency_ms"])
            eval_output.setdefault("duration_ms", run_output["duration_ms"])
        evaluations.append(eval_output)
        detailed_results.append(
            {
                "test_case": case,
                "agent_run": run_output,
                "evaluation": eval_output,
            }
        )

    summary = summarize_results(evaluations)
    if isinstance(summary, dict) and latencies_ms:
        summary.setdefault("avg_duration_ms", round(sum(latencies_ms) / len(latencies_ms), 3))
        summary.setdefault("p50_duration_ms", _percentile(latencies_ms, 50))
        summary.setdefault("p95_duration_ms", _percentile(latencies_ms, 95))

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_path = logs_dir / f"eval_report_{timestamp}.json"

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "evaluations": evaluations,
        "runs": detailed_results,
    }

    with report_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(
        f"Summary: {summary['passed_cases']}/{summary['total_cases']} passed "
        f"({summary['pass_rate_percent']}%)"
    )
    for item in evaluations:
        mark = "PASS" if item["passed"] else "FAIL"
        latency_val = item.get("latency_ms", item.get("duration_ms", 0.0))
        print(
            f"[{mark}] {item['test_id']} ({item['category']}) [{latency_val} ms] -> "
            f"{item['final_answer']}"
        )
        for reason in item["failure_reasons"]:
            print(f"  Reason: {reason}")

    display_path = os.path.relpath(report_path, base_dir).replace("\\", "/")
    print(f"Report saved to: {display_path}")


if __name__ == "__main__":
    main()
