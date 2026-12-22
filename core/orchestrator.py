import re

from agent_planner import plan_task

from tool_manager import (
    get_available_tools,
    execute_tool,
    execute_approved_file_creation
)

from agents.approval_manager import (
    create_approval,
    approve_request,
    reject_request,
    consume_approved_request
)

def extract_calculation(task):
    """Extract the mathematical expression from a user request."""

    expression = re.sub(
        r"^\s*(please\s+)?(calculate|compute|solve)\s+",
        "",
        task,
        flags=re.IGNORECASE
    )

    return expression.strip()


def extract_search_query(task):
    """Remove common search instructions from the query."""

    query = re.sub(
        r"^\s*(please\s+)?(research|search|look up|find information about|find)\s*",
        "",
        task,
        flags=re.IGNORECASE
    )

    return query.strip() or task.strip()
def extract_application_request(task):
    task = task.lower().strip()

    aliases = {
        "notepad": "notepad",
        "calculator": "calculator",
        "vscode": "vscode",
        "vs code": "vscode",
        "visual studio code": "vscode"
    }

    for name, application in aliases.items():
        if name in task:
            return {"application_name": application}

    return {"application_name": ""}
def extract_file_request(task):
    """Convert a user's file request into File Agent arguments."""

    task_lower = task.lower().strip()

    # Create a new file
    create_match = re.match(
        r"^\s*(?:please\s+)?create\s+(?:a\s+)?file\s+(.+?)"
        r"(?:\s+with\s+content\s+([\s\S]*))?\s*$",
        task,
        flags=re.IGNORECASE
    )

    if create_match:
        return {
            "operation": "create",
            "file_path": create_match.group(1).strip(),
            "content": (create_match.group(2) or "")
        }

    if "list" in task_lower or "show" in task_lower:
        return {
            "operation": "list",
            "folder_path": "."
        }

    elif "search" in task_lower or "find" in task_lower:
        filename = re.sub(
            r"^\s*(please\s+)?(search|find)\s+(for\s+)?",
            "",
            task,
            flags=re.IGNORECASE
        )

        return {
            "operation": "search",
            "filename": filename.strip()
        }

    elif "read" in task_lower or "open" in task_lower:
        file_path = re.sub(
            r"^\s*(please\s+)?(read|open)\s+",
            "",
            task,
            flags=re.IGNORECASE
        )

        return {
            "operation": "read",
            "file_path": file_path.strip()
        }

    return {
        "operation": "list",
        "folder_path": "."
    }
def extract_application_request(task):
    """Extract the application name for Computer Agent."""

    task = task.lower().strip()

    aliases = {
        "notepad": "notepad",
        "calculator": "calculator",
        "vscode": "vscode",
        "vs code": "vscode",
        "visual studio code": "vscode"
    }

    for name, application in aliases.items():
        if name in task:
            return {"application_name": application}

    return {"application_name": ""}
def run_task(user_input, approved=False):
    """
    Coordinate planning, tool selection and tool execution.

    Only registered tools can be executed.
    """

    # 1. Validate user input
    if not isinstance(user_input, str) or not user_input.strip():
        return {
            "status": "invalid",
            "message": "Please provide a valid task."
        }

    user_input = user_input.strip()

    # 2. Ask the planner to create a plan
    plan = plan_task(user_input)

    # 3. Check whether approval is required
    if plan.get("approval_required") and not approved:
        return {
            "status": "approval_required",
            "plan": plan,
            "message": "This task requires your approval."
        }

    # 4. Get the currently registered tools
    available_tools = get_available_tools()

    tool_registry = {
        tool["name"]: tool
        for tool in available_tools
    }

    planned_tools = plan.get("tools", [])

    # 5. Handle tasks that do not need a tool
    if not planned_tools:
        return {
            "status": "no_tool_required",
            "plan": plan,
            "message": "This task does not require a registered tool."
        }

    # 6. Find a supported tool
    tool_name = next(
        (name for name in planned_tools if name in tool_registry),
        None
    )

    if tool_name is None:
        return {
            "status": "tool_unavailable",
            "plan": plan,
            "message": "The required tool is not available yet.",
            "unsupported_tools": planned_tools
        }

    # 7. Check tool-specific approval requirements
    if tool_registry[tool_name].get("requires_approval") and not approved:
        return {
            "status": "approval_required",
            "plan": plan,
            "message": "The selected tool requires your approval."
        }

    # 8. Prepare arguments for the selected tool

    if tool_name == "calculator":
        arguments = extract_calculation(user_input)

    elif tool_name == "web_search":
        arguments = extract_search_query(user_input)

    elif tool_name == "file_manager":
        arguments = extract_file_request(user_input)
    elif tool_name == "computer_agent":
        arguments = extract_application_request(user_input)
    else:
        return {
            "status": "tool_unavailable",
            "plan": plan,
            "message": "No argument handler exists for this tool."
        }


    # 9. Request approval before creating a file
    if tool_name == "file_manager" and arguments.get("operation") == "create":

        approval = create_approval(
            tool_name,
            arguments
        )

        if not approval.get("success"):
            return {
                "status": "failed",
                "message": approval.get("message")
            }

        return {
            "status": "approval_required",
            "approval": approval,
            "message": "Please approve this file creation."
        }

    # 10. Execute operations that do not require approval
    result = execute_tool(
        tool_name,
        arguments,
        approved=approved
    )

    # 11. Return the execution result
    return {
        "status": "completed" if result.get("success") else "failed",
        "plan": plan,
        "tool_name": tool_name,
        "tool_result": result
    }

def approve_file_creation(approval_id):
    """Approve and execute one pending file creation request."""

    if not isinstance(approval_id, str) or not approval_id.strip():
        return {
            "success": False,
            "message": "Invalid approval ID."
        }

    # Approve the pending request.
    approval_result = approve_request(approval_id)

    if not approval_result:
        return {
            "success": False,
            "message": "Approval not found, expired, or already processed."
        }

    # Retrieve and consume the approved request exactly once.
    approval = consume_approved_request(approval_id)

    if not approval:
        return {
            "success": False,
            "message": "Approved request could not be retrieved."
        }

    if approval["tool_name"] != "file_manager":
        return {
            "success": False,
            "message": "Unsupported approved tool."
        }

    arguments = approval["arguments"]

    if arguments.get("operation") != "create":
        return {
            "success": False,
            "message": "Unsupported approved operation."
        }

    result = execute_approved_file_creation(arguments)

    return {
        "success": result.get("success", False),
        "approval_id": approval_id,
        "status": "completed" if result.get("success") else "failed",
        "tool_result": result
    }


def reject_file_creation(approval_id):
    """Reject a pending file creation request."""

    rejected = reject_request(approval_id)

    return {
        "success": rejected,
        "status": "rejected" if rejected else "not_found",
        "message": (
            "File creation request rejected."
            if rejected
            else "Approval not found or already processed."
        )
    }
