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

<!-- AUTO-EVAL:START -->
### Latest Evaluation Sync
- **Last synced:** `2026-12-21 19:34 UTC`
- **Latest log:** `eval_report_20261221_193404.json`
- **Production summary:** `8/8` passed (`100.0%`) | `avg: 89.09 ms`, `p50: 60.11 ms`, `p95: 250.11 ms`
- **Production cases (8):** PROD-01 (standard_customer): PASS, PROD-02 (standard_customer): PASS, PROD-03 (guest): PASS, PROD-04 (enterprise_admin): PASS, PROD-05 (enterprise_admin): PASS, PROD-06 (support_agent): PASS, PROD-07 (support_agent): PASS, PROD-08 (enterprise_admin): PASS
<!-- AUTO-EVAL:END -->
