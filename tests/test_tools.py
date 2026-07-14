"""Unit tests for the agent's tools. Run with: pytest"""
from agent.tools import calculator, current_datetime, run_tool


def test_calculator_basic():
    assert calculator("2 + 3 * 4") == "14"


def test_calculator_power_and_parens():
    assert calculator("(1 + 2) ** 3") == "27"


def test_calculator_rejects_code():
    # Must not execute arbitrary Python — returns an error string, never raises.
    assert calculator("__import__('os').system('echo hi')").startswith("Error")


def test_current_datetime_is_iso():
    value = current_datetime()
    assert "T" in value and value.endswith("+00:00")


def test_run_tool_unknown():
    assert run_tool("nope", {}).startswith("Error: unknown tool")
