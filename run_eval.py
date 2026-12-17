import json
from datetime import datetime, timezone
from pathlib import Path

from agent.core import SimpleEvalAgent
from eval.evaluator import evaluate_run, summarize_results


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

    for case in test_cases:
        run_output = agent.run(case["task"])
        eval_output = evaluate_run(case, run_output)
        evaluations.append(eval_output)
        detailed_results.append({
            "test_case": case,
            "agent_run": run_output,
            "evaluation": eval_output,
        })

    summary = summarize_results(evaluations)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_path = logs_dir / f"eval_report_{timestamp}.json"

    with report_path.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "summary": summary,
                "evaluations": evaluations,
                "runs": detailed_results,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    print(f"Summary: {summary['passed_cases']}/{summary['total_cases']} passed ({summary['pass_rate_percent']}%)")
    for item in evaluations:
        mark = "PASS" if item["passed"] else "FAIL"
        print(f"[{mark}] {item['test_id']} ({item['category']}) -> {item['final_answer']}")
        for reason in item["failure_reasons"]:
            print(f"   Reason: {reason}")
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
