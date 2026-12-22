
import tool_manager
from tool_manager import get_available_tools, execute_tool


# Test 1: Discover available tools
def test_available_tools():

    tools = get_available_tools()

    tool_names = [tool["name"] for tool in tools]

    assert "calculator" in tool_names
    assert "web_search" in tool_names


# Test 2: Execute calculator through Tool Manager
def test_calculator_execution():

    result = execute_tool("calculator", "250 * 4")

    assert result["success"] is True
    assert result["result"] == 1000


# Test 3: Try an unavailable tool
def test_unknown_tool():

    result = execute_tool("unknown_tool", "test")

    assert result["success"] is False
    assert result["error"] == "Tool not found."


# Test 4: Successful web search using mock
def test_web_search_success(monkeypatch):

    def fake_search(query, max_results=5):

        return [
            {
                "title": "Python Tutorial",
                "description": "Learn Python programming.",
                "url": "https://example.com"
            }
        ]

    monkeypatch.setattr(
        tool_manager,
        "get_search_results",
        fake_search
    )

    result = execute_tool("web_search", "Python programming")

    assert result["success"] is True
    assert len(result["results"]) == 1
    assert result["results"][0]["title"] == "Python Tutorial"


# Test 5: Web search failure using mock
def test_web_search_failure(monkeypatch):

    def fake_search(query, max_results=5):

        raise Exception("Internet connection failed.")

    monkeypatch.setattr(
        tool_manager,
        "get_search_results",
        fake_search
    )

    result = execute_tool("web_search", "Python programming")

    assert result["success"] is False
    assert result["error"] == "Internet connection failed."


# Test 6: Approval required for protected tool
def test_tool_requires_approval(monkeypatch):

    monkeypatch.setitem(
        tool_manager.TOOL_REGISTRY,
        "protected_tool",
        {
            "description": "A protected test tool.",
            "function": lambda arguments: {
                "success": True,
                "result": arguments
            },
            "requires_approval": True
        }
    )

    result = execute_tool("protected_tool", "test")

    assert result["success"] is False
    assert result["approval_required"] is True


# Test 7: Execute protected tool after approval
def test_approved_tool_execution(monkeypatch):

    monkeypatch.setitem(
        tool_manager.TOOL_REGISTRY,
        "protected_tool",
        {
            "description": "A protected test tool.",
            "function": lambda arguments: {
                "success": True,
                "result": arguments
            },
            "requires_approval": True
        }
    )

    result = execute_tool(
        "protected_tool",
        "approved task",
        approved=True
    )

    assert result["success"] is True
    assert result["result"] == "approved task"
