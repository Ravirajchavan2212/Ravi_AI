
from tool_executor import execute_tool


def test_multiplication():
    result = execute_tool("calculator", "250 * 4")

    assert result["success"] is True
    assert result["result"] == 1000


def test_division():
    result = execute_tool("calculator", "100 / 5")

    assert result["success"] is True
    assert result["result"] == 20


def test_division_by_zero():
    result = execute_tool("calculator", "10 / 0")

    assert result["success"] is False
    assert result["error"] == "Cannot divide by zero."


def test_unknown_tool():
    result = execute_tool("unknown_tool", "10 + 5")

    assert result["success"] is False


def test_invalid_expression():
    result = execute_tool("calculator", "hello")

    assert result["success"] is False


def test_addition():
    result = execute_tool("calculator", "50 + 25")

    assert result["success"] is True
    assert result["result"] == 75
