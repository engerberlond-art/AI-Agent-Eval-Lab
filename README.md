 # AI-Agent-Eval-Lab

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)
![Tests](https://img.shields.io/badge/Eval%20Suite-8%2F8%20Passed%20(100%25)-success?style=flat-square)
![Regression](https://img.shields.io/badge/Regression%20Check-Automated-informational?style=flat-square)
![Latency](https://img.shields.io/badge/Latency%20Tracking-Enabled-blueviolet?style=flat-square)

An engineering-focused evaluation laboratory for testing AI agent reliability, tool routing, edge-case resilience, execution latency, and regression behavior across runs.

---

## Architecture & Evaluation Flow

```text
+-----------------------+
| eval/test_cases.json  |  (8 structured test cases across categories)
+-----------+-----------+
            |
            v
+-----------+-----------+      +-----------------------+
|      run_eval.py      |----->|  agent/core.py        |
| (Orchestrator & CLI)  |<-----|  (SimpleEvalAgent +   |
+-----------+-----------+      |   duration_ms timer)  |
            |                  +-----------------------+
            v
+-----------+-----------+
|  eval/evaluator.py    |  (Checks tool, status, & expected output)
+-----------+-----------+
            |
            +-------------------------------+
            |                               |
            v                               v
+-----------+-----------+       +-----------+-----------+
| Compare vs Previous   |       | logs/eval_report_*.json|
| Regression/Improvement|       | (Structured JSON audit)|
+-----------------------+       +-----------------------+

## Key Capabilities

* **8-Case Evaluation Suite:** Covers happy paths, edge cases, and ambiguous prompts to test both routing accuracy and safe failure handling.
* **Latency Instrumentation:** Measures per-task execution time (`duration_ms`) in `agent/core.py` and aggregates average latency (`Avg latency`) in `run_eval.py`.
* **Automated Regression & Improvement Detection:** Compares the current evaluation run against the latest report in `logs/` to flag newly broken tests (`[REGRESSION ALERT]`) or newly fixed ones (`[IMPROVEMENT]`).
* **Auditable JSON Reports:** Saves timestamped run artifacts under `logs/eval_report_<timestamp>.json` containing summary metrics, per-test evaluations, and full execution traces.
*
## Quick Start 
python run_eval.py

## Project Structure
AI-Agent-Eval-Lab/
├── agent/
│   ├── core.py
│   └── tools.py
├── eval/
│   ├── evaluator.py
│   └── test_cases.json
├── logs/
├── run_eval.py
└── README.md
