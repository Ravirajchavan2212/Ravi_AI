
from core import orchestrator


def test_calculation_task():
    result = orchestrator.run_task("Calculate 25 * 4")

    assert result["status"] == "completed"
    assert result["tool_name"] == "calculator"
    assert result["tool_result"]["result"] == 100


def test_general_task_needs_no_tool():
    result = orchestrator.run_task("Hello Ravi")

    assert result["status"] == "no_tool_required"


def test_unsupported_tool():
    result = orchestrator.run_task("Write a Python program")

    assert result["status"] == "tool_unavailable"
    assert "python" in result["unsupported_tools"]


def test_approval_required():
    result = orchestrator.run_task("Delete an important file")

    assert result["status"] == "approval_required"


def test_research_task(monkeypatch):
    def fake_execute_tool(tool_name, arguments, approved=False):
        return {
            "success": True,
            "results": [{"title": "Test result"}]
        }

    monkeypatch.setattr(
        orchestrator,
        "execute_tool",
        fake_execute_tool
    )

    result = orchestrator.run_task(
        "Find Python internships in India"
    )

    assert result["status"] == "completed"
    assert result["tool_name"] == "web_search"
    assert result["tool_result"]["success"] is True


def test_empty_task():
    result = orchestrator.run_task("")

    assert result["status"] == "invalid"
