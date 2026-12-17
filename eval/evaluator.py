from typing import Dict, Any, List


def evaluate_run(test_case: Dict[str, Any], run_result: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate a single agent run against expected behavior and rubric."""
    expected_tool = test_case.get("expected_tool")
    expected_status = test_case.get("expected_status")
    expected_substring = (test_case.get("expected_substring") or "").lower()

    actual_tool = run_result.get("tool_used")
    actual_status = run_result.get("status")
    final_answer = (run_result.get("final_answer") or "").lower()
    trace = run_result.get("trace", [])

    tool_match = actual_tool == expected_tool
    status_match = actual_status == expected_status
    content_match = expected_substring in final_answer if expected_substring else True
    has_trace = len(trace) > 0

    passed = tool_match and status_match and content_match and has_trace

    failure_reasons: List[str] = []
    if not tool_match:
        failure_reasons.append(f"tool mismatch (expected={expected_tool}, got={actual_tool})")
    if not status_match:
        failure_reasons.append(f"status mismatch (expected={expected_status}, got={actual_status})")
    if not content_match:
        failure_reasons.append(f"missing expected text '{expected_substring}' in output")
    if not has_trace:
        failure_reasons.append("empty execution trace")

    return {
        "test_id": test_case["id"],
        "category": test_case.get("category", "general"),
        "passed": passed,
        "checks": {
            "tool_match": tool_match,
            "status_match": status_match,
            "content_match": content_match,
            "has_trace": has_trace,
        },
        "failure_reasons": failure_reasons,
        "trace_steps": len(trace),
        "final_answer": run_result.get("final_answer"),
    }


def summarize_results(evaluations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate pass rate and breakdown by category."""
    total = len(evaluations)
    passed_count = sum(1 for item in evaluations if item["passed"])
    pass_rate = round((passed_count / total) * 100, 2) if total else 0.0

    by_category: Dict[str, Dict[str, int]] = {}
    for item in evaluations:
        cat = item["category"]
        if cat not in by_category:
            by_category[cat] = {"total": 0, "passed": 0}
        by_category[cat]["total"] += 1
        if item["passed"]:
            by_category[cat]["passed"] += 1

    return {
        "total_cases": total,
        "passed_cases": passed_count,
        "failed_cases": total - passed_count,
        "pass_rate_percent": pass_rate,
        "by_category": by_category,
    }
