 # AI-Agent-Eval-Lab

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Baseline 8/8 Passed](https://img.shields.io/badge/Baseline-8%2F8%20Passed-2ea44f)
![Simulation 8/8 Passed](https://img.shields.io/badge/Simulation-8%2F8%20Passed-2ea44f)
![CI/CD Automated](https://img.shields.io/badge/CI%2FCD-Automated-0969da)
![Reports JSON Traceable](https://img.shields.io/badge/Reports-JSON%20Traceable-6e7781)
![AI Agent Evaluation Pipeline](assets/eval_flow.svg)
> [!IMPORTANT]
> **Dual-Track Architecture:** Baseline routing checks (`run_eval.py`) and production RBAC/SLA simulations (`run_production_eval.py`) are documented and reported separately to prevent stale-snapshot confusion.

## Track Snapshot

| Track | Entrypoint | Input Suite | Latest Rate | Latency (`avg / p50 / p95`) | Artifacts |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Baseline** | `run_eval.py` | `eval/test_cases.json` | `8/8` (`100.0%`) | Static snapshot (`0.0 ms`) | `logs/eval_report_*.json` |
| **Production** | `run_production_eval.py` | `eval/production_scenarios.json` | `8/8` (`100.0%`) | `Auto-synced (CD)` | `eval/production_report.json` |

## Key Capabilities

- **8-Case Baseline Suite (`run_eval.py`):** Covers happy paths, edge cases, and ambiguous prompts to test tool routing accuracy and safe failure handling.
- **Latency Instrumentation:** Measures per-task execution time (`duration_ms`) in `agent/core.py` and aggregates average latency (`Avg Latency`) in `run_eval.py`.
- **Automated Regression & Improvement Detection:** Compares the current run against the latest report in `logs/` to flag `[REGRESSION ALERT]` or `[IMPROVEMENT]`.
- **Auditable JSON Reports:** Saves timestamped run artifacts under `logs/eval_report_<timestamp>.json`.
- **Sandboxed Execution (Optional):** Supports isolated code execution via `e2b-code-interpreter` (requires `E2B_API_KEY`).
## Test Suite Coverage (Baseline — `run_eval.py` / `eval/test_cases.json`)

> [!NOTE]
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
```

```text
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
```

<details>
<summary>Expand static baseline sample output (2026-12-17 — not auto-synced by CD)</summary>
 
 </details>

## Production Simulation Layer (`run_production_eval.py`)

- **Latest Verified Run:** Tracked dynamically in **Latest Evaluation Sync** below (auto-synced via CD from `eval/production_report.json`).

<!-- AUTO-EVAL:START -->
### Latest Evaluation Sync
- **Last synced:** `2026-12-21 21:42 UTC`
- **Latest log:** `eval_report_20261221_214251.json`
- **Production summary:** `8/8` passed (`100.0%`) | `avg: 89.09 ms`, `p50: 60.08 ms`, `p95: 250.11 ms`
- **Production cases (8):** PROD-01 (standard_customer): PASS, PROD-02 (standard_customer): PASS, PROD-03 (guest): PASS, PROD-04 (enterprise_admin): PASS, PROD-05 (enterprise_admin): PASS, PROD-06 (support_agent): PASS, PROD-07 (support_agent): PASS, PROD-08 (enterprise_admin): PASS
<!-- AUTO-EVAL:END -->
