from web_tools import get_search_results
from tool_executor import calculate
from computer_agent import open_application
from file_agent import (
    manage_files,
    create_file,
    _CREATE_AUTH_TOKEN
)
def search_web(query):

    try:
        results = get_search_results(
            query,
            max_results=5
        )

        return {
            "success": True,
            "results": results
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }

from tool_executor import calculate

def manage_computer(arguments):
    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Invalid application request."
        }

    return open_application(
        arguments.get("application_name", "")
    )
# Central registry of all available tools
TOOL_REGISTRY = {

    "calculator": {
        "description": "Performs mathematical calculations.",
        "function": calculate,
        "requires_approval": False
    },
    "computer_agent": {
    "description": "Opens approved Windows applications.",
    "function": manage_computer,
    "requires_approval": False
},

    "web_search": {
        "description": "Searches the web for information.",
        "function": search_web,
        "requires_approval": False
    },
    "file_manager": {
        "description": "Lists, searches and reads files inside the approved workspace.",
        "function": manage_files,
        "requires_approval": False
    }

}


def get_available_tools():

    tools = []

    for name, details in TOOL_REGISTRY.items():

        tools.append({
            "name": name,
            "description": details["description"],
            "requires_approval": details["requires_approval"]
        })

    return tools


def execute_tool(tool_name, arguments, approved=False):

    if tool_name not in TOOL_REGISTRY:

        return {
            "success": False,
            "error": "Tool not found."
        }

    tool = TOOL_REGISTRY[tool_name]

    # Permission check
    if tool["requires_approval"] and not approved:

        return {
            "success": False,
            "approval_required": True,
            "message": "User approval is required."
        }

    try:

        return tool["function"](arguments)

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
def execute_approved_file_creation(arguments):
    """Execute file creation through the protected approval path."""

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Invalid file creation arguments."
        }

    return create_file(
        arguments.get("file_path", ""),
        arguments.get("content", ""),
        authorization=_CREATE_AUTH_TOKEN
    )