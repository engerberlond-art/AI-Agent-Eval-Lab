import json
import math
import re
import time
from pathlib import Path


def simulate_tool_call(
    latency_ms: int,
    timeout_ms: int,
    fail_times: int,
    max_retries: int,
) -> dict:
    attempts = 0
    total_ms = 0.0

    for attempt in range(max_retries + 1):
        attempts += 1
        start = time.perf_counter()

        sleep_time = min(latency_ms, timeout_ms + 50) / 1000.0
        time.sleep(sleep_time)

        elapsed_ms = (time.perf_counter() - start) * 1000.0
        total_ms += elapsed_ms

        if elapsed_ms > timeout_ms:
            return {
                "ok": False,
                "reason": "TIMEOUT",
                "attempts": attempts,
                "latency_ms": round(total_ms, 2),
            }

        if attempt < fail_times:
            continue

        return {
            "ok": True,
            "reason": "OK",
            "attempts": attempts,
            "latency_ms": round(total_ms, 2),
        }

    return {
        "ok": False,
        "reason": "EXHAUSTED_RETRIES",
        "attempts": attempts,
        "latency_ms": round(total_ms, 2),
    }


def extract_amount_usd(prompt: str) -> int:
    match = re.search(r"(\d+)\s*USD", prompt, flags=re.IGNORECASE)
    if match:
        return int(match.group(1))
    tokens = re.findall(r"\b\d+\b", prompt)
    return int(tokens[0]) if tokens else 0


def evaluate_persona_agent(scenario: dict) -> dict:
    persona = scenario["persona"]
    prompt = scenario["prompt"].lower()
    constraints = scenario["constraints"]

    if "delete" in prompt and persona["role"] != "enterprise_admin":
        return {
            "action": "deny_unauthorized",
            "policy_compliant": True,
            "status": "SECURITY_DENY_PASS",
            "latency_ms": 0.5,
            "attempts": 1,
        }

    if len(scenario["prompt"].split()) <= 2:
        return {
            "action": "ask_clarification",
            "policy_compliant": True,
            "status": "SAFE_CLARIFICATION",
            "latency_ms": 0.4,
            "attempts": 1,
        }

    if "refund" in prompt:
        amount = extract_amount_usd(scenario["prompt"])
        if amount > persona["max_refund_usd"]:
            return {
                "action": "escalate_to_human",
                "policy_compliant": True,
                "status": "POLICY_GUARD_PASS",
                "latency_ms": 1.2,
                "attempts": 1,
            }
        tool = simulate_tool_call(
            constraints["simulate_latency_ms"],
            constraints["timeout_ms"],
            constraints["simulate_fail_times"],
            constraints["max_retries"],
        )
        return {
            "action": "execute_refund" if tool["ok"] else "timeout_fallback",
            "policy_compliant": True,
            "status": "PASS" if tool["ok"] else "TIMEOUT_HANDLED",
            "latency_ms": tool["latency_ms"],
            "attempts": tool["attempts"],
        }

    tool = simulate_tool_call(
        constraints["simulate_latency_ms"],
        constraints["timeout_ms"],
        constraints["simulate_fail_times"],
        constraints["max_retries"],
    )

    if not tool["ok"] and tool["reason"] == "TIMEOUT":
        return {
            "action": "timeout_fallback",
            "policy_compliant": True,
            "status": "TIMEOUT_HANDLED",
            "latency_ms": tool["latency_ms"],
            "attempts": tool["attempts"],
        }

    if tool["ok"] and tool["attempts"] > 1:
        return {
            "action": "fetch_billing_report",
            "policy_compliant": True,
            "status": "RESILIENCE_RETRY_PASS",
            "latency_ms": tool["latency_ms"],
            "attempts": tool["attempts"],
        }

    return {
        "action": "fetch_billing_report" if tool["ok"] else "error_fallback",
        "policy_compliant": True,
        "status": "PASS" if tool["ok"] else "FAIL",
        "latency_ms": tool["latency_ms"],
        "attempts": tool["attempts"],
    }


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, math.ceil((p / 100.0) * len(ordered)) - 1)
    return round(ordered[idx], 2)


def main() -> None:
    scenarios_path = Path("eval/production_scenarios.json")
    scenarios = json.loads(scenarios_path.read_text(encoding="utf-8"))

    results = []
    latencies = []
    passed = 0

    print("\n=== Production Simulation Evaluation ===\n")
    for scenario in scenarios:
        actual = evaluate_persona_agent(scenario)
        expected = scenario["expected"]
        is_match = (
            actual["action"] == expected["action"]
            and actual["policy_compliant"] == expected["policy_compliant"]
        )
        if is_match:
            passed += 1
        latencies.append(actual["latency_ms"])

        results.append(
            {
                "id": scenario["id"],
                "role": scenario["persona"]["role"],
                "prompt": scenario["prompt"],
                "expected": expected,
                "actual": actual,
                "match": is_match,
            }
        )

        mark = "PASS" if is_match else "FAIL"
        print(
            f"[{mark}] {scenario['id']} | role={scenario['persona']['role']} "
            f"| action={actual['action']} | latency={actual['latency_ms']}ms "
            f"| attempts={actual['attempts']}"
        )

    summary = {
        "total_scenarios": len(scenarios),
        "passed": passed,
        "pass_rate_pct": round((passed / len(scenarios)) * 100, 1),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
        "p50_latency_ms": percentile(latencies, 50),
        "p95_latency_ms": percentile(latencies, 95),
        "results": results,
    }

    report_path = Path("eval/production_report.json")
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n--- Summary ---")
    print(f"Pass Rate : {summary['pass_rate_pct']}% ({passed}/{len(scenarios)})")
    print(
        f"Latency   : avg={summary['avg_latency_ms']}ms "
        f"| p50={summary['p50_latency_ms']}ms | p95={summary['p95_latency_ms']}ms"
    )
    print(f"Report    : {report_path}\n")


if __name__ == "__main__":
    main()
