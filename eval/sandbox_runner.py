import os
from e2b_code_interpreter import Sandbox


def run_in_sandbox(code: str, timeout: int = 30) -> dict:
    api_key = os.getenv("E2B_API_KEY")
    if not api_key:
        return {
            "ok": False,
            "error": "Missing E2B_API_KEY environment variable",
            "stdout": [],
            "stderr": [],
        }

    with Sandbox.create(api_key=api_key, timeout=timeout) as sandbox:
        execution = sandbox.run_code(code)
        return {
            "ok": execution.error is None,
            "error": str(execution.error) if execution.error else None,
            "stdout": execution.logs.stdout,
            "stderr": execution.logs.stderr,
        }


if __name__ == "__main__":
    sample = "print('sandbox check:', 2 + 2)"
    print(run_in_sandbox(sample))
