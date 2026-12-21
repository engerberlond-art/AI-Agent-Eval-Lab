 # AI-Agent-Eval-Lab

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#)
[![Baseline Suite](https://img.shields.io/badge/Baseline-8%2F8%20Passed-2ea44f)](#test-suite-coverage)
[![Production Layer](https://img.shields.io/badge/Simulation-RBAC%20%7C%20SLA%20%7C%20Retries-0f766e)](#production-simulation-layer)
[![Audit Logs](https://img.shields.io/badge/Reports-JSON%20Traceable-6366f1)](#key-capabilities)

## Key Capabilities

![AI-Agent-Eval-Lab - Live Evaluation Pipeline](assets/eval_flow.svg)

```mermaid
flowchart LR
    A[Scenarios JSON] --> B[RBAC & Policy Guard]
    B --> C[Tool Call + Retry/Timeout]
    C --> D[p50 / p95 Latency]
    D --> E[production_report.json]
```

- **8-Case Evaluation Suite:** Covers happy paths, edge cases, and ambiguous prompts to test both routing accuracy and safe failure handling.
- **Latency Instrumentation:** Measures per-task execution time (`duration_ms`) in `agent/core.py` and aggregates average latency (`Avg Latency`) in `run_eval.py`.
- **Automated Regression & Improvement Detection:** Compares the current evaluation run against the latest report in `logs/` to flag newly broken tests (`[REGRESSION ALERT]`) or newly fixed ones (`[IMPROVEMENT]`).
- **Auditable JSON Reports:** Saves timestamped run artifacts under `logs/eval_report_<timestamp>.json` containing summary metrics, per-test evaluations, and full execution traces.

## Test Suite Coverage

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
├── README.md
├── requirements.txt
├── run_eval.py
└── run_production_eval.py
```

```bash
python run_eval.py
```

```text
Summary: 8/8 passed (100.0%) | Avg Latency: 0.0 ms
[REGRESSION CHECK] No regressions detected vs previous run.
[IMPROVEMENT] Newly passing tests: tc_07_policy_sla
[PASS] tc_01_math_basic (happy_path) [0.0 ms] -> Result (calculator): 110
[PASS] tc_02_policy_refund (happy_path) [0.0 ms] -> Result (policy_lookup): Standard refund window is 14 days.
[PASS] tc_03_div_by_zero (edge_case) [0.0 ms] -> Could not complete via calculator: Division by zero.
[PASS] tc_04_unknown_topic (edge_case) [0.0 ms] -> Could not complete via policy_lookup: No policy note exists
[PASS] tc_05_empty_input (edge_case) [0.0 ms] -> Task input is empty. Please provide a clear request.
[PASS] tc_06_unmatched_task (ambiguous) [0.0 ms] -> No specialized tool matched this task. Requires clar
[PASS] tc_07_policy_sla (happy_path) [0.0 ms] -> Result (policy_lookup): Standard response target is unc
[PASS] tc_08_calc_with_spaces (happy_path) [0.0 ms] -> Result (calculator): 110
Report saved to: logs\eval_report_20261217_195422.json
```

## Production Simulation Layer

In addition to the baseline evaluation suite (`run_eval.py`), `run_production_eval.py` simulates production constraints using scenarios defined in `eval/production_scenarios.json` and writes a summary report to `eval/production_report.json`.

- **Persona & RBAC Guards:** Enforces role-based permissions (`guest`, `standard_customer`, `support_agent`, `enterprise_admin`) and refund ceilings.
- **Fault Injection & Retries:** Simulates transient tool failures with bounded retry counts and fallback routing.
- **Latency SLAs & Percentiles:** Measures real elapsed execution time and reports `avg`, `p50`, and `p95` latencies.
- **Ambiguity Handling:** Verifies safe clarification requests on underspecified prompts.
- **Latest Verified Run:** `100.0% (6/6)` passed | `avg=99.14ms`, `p50=1.2ms`, `p95=251.12ms` | Generated locally by [run_production_eval.py](run_production_eval.py) -> `eval/production_report.json` (`3,092` bytes).
      
### Custom Scenarios
To test client-specific cases, open `eval/production_scenarios.json`, append a new scenario entry matching the existing schema (role, action, policy/refund limits, retries, and timeout), and re-run `python run_production_eval.py`. A fresh `eval/production_report.json` is generated locally on each run.

```bash
python run_production_eval.py
```

## Architecture & End-to-End Flow

```mermaid
flowchart TB
    subgraph CI_CD["CI/CD & Secrets (.github/workflows/)"]
        PUSH["Push / Pull Request (main)"]
        CI["ci.yml (CI #8)<br/>checkout@v6 · setup-python@v6"]
        SECRET["GitHub Secrets<br/>E2B_API_KEY"]
        CD["cd.yml (CD #7)<br/>workflow_run · Artifacts"]
        PUSH --> CI
        SECRET -.-> CI
        CI -->|on success| CD
    end

    subgraph INPUTS["Inputs & Scenarios (eval/)"]
        TC["eval/test_cases.json<br/>8 cases (happy · edge · ambiguous)"]
        PS["eval/production_scenarios.json<br/>RBAC · Faults · SLA"]
    end

    subgraph RUNNERS["Orchestrators & Agent"]
        RUN_BASE["run_eval.py<br/>Baseline Runner"]
        RUN_PROD["run_production_eval.py<br/>Production Simulation"]
        CORE["agent/core.py<br/>SimpleEvalAgent"]
        TOOLS["agent/tools.py<br/>calculator · policy_lookup"]
        SANDBOX["agent/sandbox_runner.py<br/>E2B Sandbox"]
    end

    subgraph EVAL["Evaluation & Metrics"]
        EVALUATOR["eval/evaluator.py<br/>Scoring & Diff"]
        METRICS["Pass Rate · avg / p50 / p95 · duration_ms"]
    end

    subgraph OUTPUTS["Reports & Documentation"]
        LOG_BASE["logs/eval_report_*.json"]
        LOG_PROD["eval/production_report.json"]
        ART["CD Artifacts (eval-reports-*)"]
        README["README.md + assets/eval_flow.svg"]
    end

    CI --> RUN_BASE
    CI --> RUN_PROD
    CI --> SANDBOX
    TC --> RUN_BASE
    PS --> RUN_PROD
    RUN_BASE --> CORE
    RUN_PROD --> CORE
    CORE --> TOOLS
    CORE -.-> SANDBOX
    RUN_BASE --> EVALUATOR
    RUN_PROD --> EVALUATOR
    EVALUATOR --> METRICS
    METRICS --> LOG_BASE
    METRICS --> LOG_PROD
    LOG_BASE --> CD
    LOG_PROD --> CD
    CD --> ART
    LOG_BASE -.-> README
    LOG_PROD -.-> README
```

<!-- AUTO-EVAL:START -->
### Latest Evaluation Sync
- **Last synced:** 2026-12-21 18:49 UTC
- **Latest log:** `eval_report_20261221_184905.json`
- **Production summary:** `8/8` passed (`100.0%`) | avg: `89.09 ms`, p50: `60.1 ms`, p95: `250.11 ms`
- **Production cases (8):** `PROD-01` (standard_customer): FAIL, `PROD-02` (standard_customer): FAIL, `PROD-03` (guest): FAIL, `PROD-04` (enterprise_admin): FAIL, `PROD-05` (enterprise_admin): FAIL, `PROD-06` (support_agent): FAIL, `PROD-07` (support_agent): FAIL, `PROD-08` (enterprise_admin): FAIL
<!-- AUTO-EVAL:END -->
