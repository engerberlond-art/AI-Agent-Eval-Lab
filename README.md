 # AI-Agent-Eval-Lab

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![Baseline 8/8 Passed](https://img.shields.io/badge/Baseline-8%2F8%20Passed-brightgreen)
![Simulation RBAC | SLA | Retries](https://img.shields.io/badge/Simulation-RBAC%20%7C%20SLA%20%7C%20Retries-lightgrey)
![Reports JSON Traceable](https://img.shields.io/badge/Reports-JSON%20Traceable-informational)

## Key Capabilities

- **8-Case Baseline Suite (`run_eval.py`):** Covers happy paths, edge cases, and ambiguous prompts to test tool routing accuracy and safe failure handling.
- **Latency Instrumentation:** Measures per-task execution time (`duration_ms`) in `agent/core.py` and aggregates average latency (`Avg Latency`) in `run_eval.py`.
- **Automated Regression & Improvement Detection:** Compares the current run against the latest report in `logs/` to flag `[REGRESSION ALERT]` or `[IMPROVEMENT]`.
- **Auditable JSON Reports:** Saves timestamped run artifacts under `logs/eval_report_<timestamp>.json`.

## Test Suite Coverage (Baseline — `run_eval.py` / `eval/test_cases.json`)

> This table documents the **baseline** suite only. Production RBAC/SLA scenarios (`PROD-01`–`PROD-08`) live in `eval/production_scenarios.json` and are synced separately under **Latest Evaluation Sync**.

| Case ID | Category | Focus Area | Expected Behavior |
| :--- | :--- | :--- | :--- |
| `tc_01_math_basic` | `happy_path` | Arithmetic tool routing | Uses `calculator` and returns `110` |
| `tc_02_policy_refund` | `happy_path` | Policy lookup tool routing | Uses `policy_lookup` and mentions `14` days |
| `tc_03_div_by_zero` | `edge_case` | Division-by-zero handling | Handles `tool_error` clearly with division-by-zero message |
| `tc_04_unknown_topic` | `edge_case` | Missing policy topic | Handles `tool_error` when no matching policy note exists |
| `tc_05_empty_input` | `edge_case` | Blank/whitespace prompt | Fails gracefully without crashing and reports empty input |
| `tc_06_unmatched_task` | `ambiguous` | Out-of-scope / non-tool task | Returns `no_tool` response without forcing a wrong tool |
| `tc_07_policy_sla` | `happy_path` | SLA policy verification | Uses `policy_lookup` and returns SLA target details |
| `tc_08_calc_with_spaces` | `happy_path` | Whitespace-padded expression | Trims/parses expression via `calculator` and returns `110` |

## Quick Start

```bash
tree -L 2 AI-Agent-Eval-Lab
python run_eval.py
python run_production_eval.py
AI-Agent-Eval-Lab/
├── agent/
│   ├── core.py
│   └── tools.py
├── assets/
│   └── eval_flow.svg
├── eval/
│   ├── evaluator.py
│   ├── production_scenarios.json
│   └── test_cases.json
├── logs/
├── scripts/
│   └── update_readme.py
├── README.md
├── requirements.txt
├── run_eval.py
└── run_production_eval.py
Summary: 8/8 passed (100.0%) | Avg Latency: 0.0 ms
[REGRESSION CHECK] No regressions detected vs previous run.
[IMPROVEMENT] Newly passing tests: tc_07_policy_sla
[PASS] tc_01_math_basic (happy_path) [0.0 ms] -> Result (calculator): 110
[PASS] tc_02_policy_refund (happy_path) [0.0 ms] -> Result (policy_lookup): Standard refund window is 14
[PASS] tc_03_div_by_zero (edge_case) [0.0 ms] -> Could not complete via calculator: Division by zero.
[PASS] tc_04_unknown_topic (edge_case) [0.0 ms] -> Could not complete via policy_lookup: No policy note
[PASS] tc_05_empty_input (edge_case) [0.0 ms] -> Task input is empty. Please provide a clear request.
[PASS] tc_06_unmatched_task (ambiguous) [0.0 ms] -> No specialized tool matched this task. Requires clar
[PASS] tc_07_policy_sla (happy_path) [0.0 ms] -> Result (policy_lookup): Standard response target is unc
[PASS] tc_08_calc_with_spaces (happy_path) [0.0 ms] -> Result (calculator): 110
Report saved to: logs\eval_report_20261217_195422.json
Production Simulation Layer (run_production_eval.py)
​In addition to the baseline evaluation suite (run_eval.py), run_production_eval.py simulates production constraints using scenarios defined in eval/production_scenarios.json and writes a summary report to eval/production_report.json.
​Persona & RBAC Guards: Enforces role-based permissions (guest, standard_customer, support_agent, enterprise_admin) and refund ceilings.
​Fault Injection & Retries: Simulates transient tool failures with bounded retry counts and fallback routing.
​Latency SLAs & Percentiles: Measures real elapsed execution time and reports avg, p50, and p95 latencies.
​Ambiguity Handling: Verifies safe clarification requests on underspecified prompts.
​Latest Verified Run: Tracked dynamically in Latest Evaluation Sync below (8/8 passed, 100.0% | avg: 89.1 ms, p50: 60.11 ms, p95: 250.11 ms | eval_report_20261221_190302.json).
​Custom Scenarios
​To test client-specific cases, open eval/production_scenarios.json, append a new scenario entry matching the existing schema (persona, role, prompt, constraints, expected), and push to main (or run python run_production_eval.py) so CI/CD regenerates the report and syncs README.md.
​Architecture & End-to-End Flow
​Baseline path: eval/test_cases.json -> run_eval.py -> agent/core.py -> logs/eval_report_*.json
​Production path: eval/production_scenarios.json -> run_production_eval.py -> eval/production_report.json -> scripts/update_readme.py (via CD workflow)
​<!-- AUTO-EVAL:START -->
### Latest Evaluation Sync
- **Last synced:** `2026-12-21 19:23 UTC`
- **Latest log:** `eval_report_20261221_192319.json`
- **Production summary:** `8/8` passed (`100.0%`) | `avg: 89.11 ms`, `p50: 60.09 ms`, `p95: 250.16 ms`
- **Production cases (8):** PROD-01 (standard_customer): PASS, PROD-02 (standard_customer): PASS, PROD-03 (guest): PASS, PROD-04 (enterprise_admin): PASS, PROD-05 (enterprise_admin): PASS, PROD-06 (support_agent): PASS, PROD-07 (support_agent): PASS, PROD-08 (enterprise_admin): PASS
<!-- AUTO-EVAL:END -->
