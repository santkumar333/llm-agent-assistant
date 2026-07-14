"""Tools the agent can call. Each tool has a JSON schema (for the LLM) and an
implementation. Kept dependency-light and self-contained where possible."""
from __future__ import annotations

import ast
import datetime as _dt
import operator as _op

import requests

# --- Tool schemas advertised to the model (Anthropic tool-use format) ---
TOOL_SCHEMAS = [
    {
        "name": "calculator",
        "description": "Evaluate a basic arithmetic expression and return the result. "
        "Supports + - * / ** and parentheses.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "e.g. '(12 * 7) + 3**2'",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "current_datetime",
        "description": "Return the current UTC date and time in ISO format.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "wikipedia_search",
        "description": "Look up a topic on Wikipedia and return a short summary. "
        "Use this for facts you are unsure about.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The topic to look up."}
            },
            "required": ["query"],
        },
    },
]

# --- Safe arithmetic evaluation (no eval of arbitrary code) ---
_ALLOWED_OPS = {
    ast.Add: _op.add,
    ast.Sub: _op.sub,
    ast.Mult: _op.mul,
    ast.Div: _op.truediv,
    ast.Pow: _op.pow,
    ast.USub: _op.neg,
    ast.Mod: _op.mod,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported expression")


def calculator(expression: str) -> str:
    try:
        return str(_safe_eval(ast.parse(expression, mode="eval").body))
    except Exception as exc:  # noqa: BLE001 - surface the error to the model
        return f"Error: could not evaluate '{expression}' ({exc})"


def current_datetime() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def wikipedia_search(query: str) -> str:
    """Hit the public Wikipedia REST summary endpoint (no API key required)."""
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + query.replace(" ", "_")
        r = requests.get(url, timeout=10, headers={"User-Agent": "llm-agent-assistant"})
        if r.status_code == 200:
            return r.json().get("extract", "No summary found.")
        return f"No Wikipedia page found for '{query}'."
    except Exception as exc:  # noqa: BLE001
        return f"Error looking up '{query}': {exc}"


# Dispatch table used by the agent loop
TOOL_FUNCTIONS = {
    "calculator": lambda i: calculator(i["expression"]),
    "current_datetime": lambda i: current_datetime(),
    "wikipedia_search": lambda i: wikipedia_search(i["query"]),
}


def run_tool(name: str, tool_input: dict) -> str:
    if name not in TOOL_FUNCTIONS:
        return f"Error: unknown tool '{name}'"
    return TOOL_FUNCTIONS[name](tool_input)
