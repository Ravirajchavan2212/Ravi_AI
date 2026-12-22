
from agent_planner import plan_task


def test_coding_task():
    result = plan_task("Create a Python calculator")

    assert result["category"] == "coding"
    assert "python" in result["tools"]
    assert result["status"] == "planned"


def test_research_task():
    result = plan_task("Research VLSI internships in India")

    assert result["category"] == "research"
    assert "web_search" in result["tools"]


def test_file_management():
    result = plan_task("Organize my project folders")

    assert result["category"] == "file_management"
    assert "file_manager" in result["tools"]


def test_delete_requires_approval():
    result = plan_task("Delete my old files")

    assert result["approval_required"] is True
    assert "delete" in result["approval_reasons"]


def test_normal_task():
    result = plan_task("Explain artificial intelligence")

    assert result["category"] == "general"
    assert result["approval_required"] is False


def test_empty_task():
    result = plan_task("")

    assert result["status"] == "invalid"
def test_calculation_task():
    result = plan_task("Calculate 250 * 4")

    assert result["category"] == "calculation"
    assert "calculator" in result["tools"]
    assert result["approval_required"] is False

if __name__ == "__main__":

    test_coding_task()
    test_research_task()
    test_file_management()
    test_delete_requires_approval()
    test_normal_task()
    test_empty_task()
    test_calculation_task()

    print("\n========== ALL PLANNER TESTS PASSED ==========")
