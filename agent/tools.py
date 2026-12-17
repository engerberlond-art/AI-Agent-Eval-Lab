from typing import Dict, Any


def calculate_expression(expression: str) -> Dict[str, Any]:
    """Safely evaluate basic arithmetic expressions."""
    allowed_chars = set("0123456789+-*/(). ")
    if not expression or not set(expression).issubset(allowed_chars):
        return {
            "ok": False,
            "error": "Unsupported characters or empty expression.",
            "result": None,
        }

    try:
        value = eval(expression, {"__builtins__": {}}, {})
        return {"ok": True, "error": None, "result": value}
    except ZeroDivisionError:
        return {"ok": False, "error": "Division by zero.", "result": None}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "result": None}


def lookup_policy_note(topic: str) -> Dict[str, Any]:
    """Look up sample internal notes for testing retrieval and edge cases."""
    notes = {
        "refund": "Standard refund window is 14 days for unused digital plans.",
        "sla": "Standard response target is under 4 business hours for priority tickets.",
        "api_limit": "Default rate limit is 60 requests per minute per API key.",
    }
    key = topic.strip().lower()
    if key in notes:
        return {"ok": True, "error": None, "result": notes[key]}
    return {
        "ok": False,
        "error": f"No policy note found for topic '{topic}'.",
        "result": None,
    }


TOOLS = {
    "calculator": calculate_expression,
    "policy_lookup": lookup_policy_note,
}
