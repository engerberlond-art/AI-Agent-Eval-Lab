# AI Agent Eval Lab

A lightweight Python framework and evaluation harness for testing AI agent tool selection, edge-case and error handling, execution traces, and pass/fail rubrics.

## Overview
Building an agent loop is only part of shipping reliable AI systems—systematic evaluation and step-by-step trace inspection are essential for catching failures early. This repository provides:
- **Tool-Using Agent (`agent/`):** A baseline agent with arithmetic and policy-lookup tools (`agent/tools.py`) and step-by-step execution traces (`plan` -> `execute_tool` -> `finalize`) in `agent/core.py`.
- **Evaluation Suite & Rubric (`eval/`):** Structured test cases (`eval/test_cases.json`) spanning happy paths, edge cases (empty input, division by zero, missing policy topics), and unmatched tasks, scored automatically by `eval/evaluator.py`.
- **Batch Runner & Logs (`run_eval.py`, `logs/`):** Executes all test cases, prints a pass/fail summary with failure reasons, and writes timestamped JSON evaluation reports under `logs/`.

## Project Structure
```text
ai-agent-eval-lab/
├── README.md
├── requirements.txt
├── run_eval.py
├── agent/
│   ├── __init__.py
│   ├── tools.py
│   └── core.py
├── eval/
│   ├── __init__.py
│   ├── test_cases.json
│   └── evaluator.py
└── logs/
