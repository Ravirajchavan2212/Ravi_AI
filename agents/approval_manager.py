
import copy
import time
import uuid
from threading import Lock

# Pending approval requests are stored temporarily in memory.
pending_approvals = {}

# Automatically expire requests after 5 minutes.
APPROVAL_TIMEOUT = 300

# Protect shared approval data from simultaneous requests.
approval_lock = Lock()

# Only explicitly allowed operations can request approval.
ALLOWED_ACTIONS = {
    ("file_manager", "create")
}


def create_approval(tool_name, arguments):
    """Create a pending approval for an allowed operation."""

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "message": "Invalid operation arguments."
        }

    operation = arguments.get("operation")

    if (tool_name, operation) not in ALLOWED_ACTIONS:
        return {
            "success": False,
            "message": "This operation is not allowed."
        }

    approval_id = str(uuid.uuid4())

    with approval_lock:
        pending_approvals[approval_id] = {
            "tool_name": tool_name,
            "arguments": copy.deepcopy(arguments),
            "created_at": time.monotonic(),
            "status": "pending"
        }

    return {
        "success": True,
        "approval_id": approval_id,
        "tool_name": tool_name,
        "operation": operation,
        "file_path": arguments.get("file_path"),
        "status": "pending",
        "message": "User approval is required."
    }


def get_approval(approval_id):
    """Get a valid pending approval."""

    with approval_lock:
        approval = pending_approvals.get(approval_id)

        if not approval:
            return None

        expired = (
            time.monotonic() - approval["created_at"]
            > APPROVAL_TIMEOUT
        )

        if expired:
            pending_approvals.pop(approval_id, None)
            return None

        if approval["status"] != "pending":
            return None

        return copy.deepcopy(approval)


def approve_request(approval_id):
    """Approve a pending request."""

    with approval_lock:
        approval = pending_approvals.get(approval_id)

        if not approval:
            return None

        expired = (
            time.monotonic() - approval["created_at"]
            > APPROVAL_TIMEOUT
        )

        if expired or approval["status"] != "pending":
            pending_approvals.pop(approval_id, None)
            return None

        approval["status"] = "approved"

        return {
            "success": True,
            "approval_id": approval_id,
            "status": "approved"
        }


def reject_request(approval_id):
    """Reject and remove a pending request."""

    with approval_lock:
        approval = pending_approvals.get(approval_id)

        if not approval:
            return False

        pending_approvals.pop(approval_id, None)
        return True


def consume_approved_request(approval_id):
    """Retrieve and remove an approved request exactly once."""

    with approval_lock:
        approval = pending_approvals.get(approval_id)

        if not approval:
            return None

        expired = (
            time.monotonic() - approval["created_at"]
            > APPROVAL_TIMEOUT
        )

        if expired or approval["status"] != "approved":
            pending_approvals.pop(approval_id, None)
            return None

        # Remove before returning to prevent reuse.
        return pending_approvals.pop(approval_id)
