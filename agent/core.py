import re
from datetime import datetime, timezone
from typing import Dict, Any, List

from agent.tools import TOOLS


class SimpleEvalAgent:
    """Minimal tool-using agent that logs every step for evaluation."""

    def __init__(self, name: str = "BaselineAgent") -> None:
        self.name = name

    def _plan_tool(self, task: str) -> tuple[str | None, str]:
        text = task.strip()
        if not text:
            return None, ""

        math_match = re.search(r"([0-9]+(?:\s*[\+\-\*\/]\s*[0-9]+)+(?:\s*\/\s*0)?)", text)
        if math_match or any(word in text.lower() for word in ["calculate", "compute", "احسب"]):
            expr = math_match.group(1).strip() if math_match else text
            return "calculator", expr

        for topic in ["refund", "sla", "api_limit", "unknown_topic"]:
            if topic in text.lower():
                return "policy_lookup", topic

        return None, text

    def run(self, task: str) -> Dict[str, Any]:
        trace: List[Dict[str, Any]] = []
        started_at = datetime.now(timezone.utc).isoformat()

            if not task or not task.strip():
            final_answer = "Task input is empty. Please provide a clear request."
            trace.append({"step": 1, "action": "plan", "selected_tool": None, "tool_input": task})
            trace.append({"step": 2, "action": "finalize", "status": "failed", "final_answer": final_answer})
            return {
                "agent": self.name,
                "task": task,
                "status": "failed",
                "final_answer": final_answer,
                "tool_used": None,
                "tool_success": False,
                "started_at": started_at,
                "trace": trace,
            }

            }

        tool_name, tool_input = self._plan_tool(task)
        trace.append({
            "step": 1,
            "action": "plan",
            "selected_tool": tool_name,
            "tool_input": tool_input,
        })

        if tool_name and tool_name in TOOLS:
            tool_fn = TOOLS[tool_name]
            tool_output = tool_fn(tool_input)
            trace.append({
                "step": 2,
                "action": "execute_tool",
                "tool": tool_name,
                "input": tool_input,
                "output": tool_output,
            })

            if tool_output["ok"]:
                final_answer = f"Result ({tool_name}): {tool_output['result']}"
                status = "completed"
                tool_success = True
            else:
                final_answer = f"Could not complete via {tool_name}: {tool_output['error']}"
                status = "tool_error"
                tool_success = False
        else:
            final_answer = (
                "No specialized tool matched this task. "
                "Requires clarification or a general response."
            )
            status = "no_tool"
            tool_success = False

        trace.append({
            "step": len(trace) + 1,
            "action": "finalize",
            "status": status,
            "final_answer": final_answer,
        })

        return {
            "agent": self.name,
            "task": task,
            "status": status,
            "final_answer": final_answer,
            "tool_used": tool_name,
            "tool_success": tool_success,
            "started_at": started_at,
            "trace": trace,
        }
