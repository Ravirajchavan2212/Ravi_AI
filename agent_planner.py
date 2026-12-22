

def classify_task(user_input):
    """Identify the type of task requested by the user."""

    task = user_input.lower().strip()
    # Computer control tasks
    computer_keywords = [
    "open notepad",
    "open calculator",
    "open vscode",
    "open vs code",
    "open visual studio code",
    "launch notepad",
    "launch calculator",
    "launch vscode",
    "launch vs code",
    "launch visual studio code"
]

    if any(task.startswith(word) for word in computer_keywords):
        return "computer_control"

    # Calculation tasks
    if any(word in task for word in [
        "calculate", "calculation", "arithmetic",
        "solve this expression"
    ]):
        return "calculation"

    # File management tasks
    file_keywords = [
    "list my files",
    "show my files",
    "list files",
    "show files",
    "read ",
    "open ",
    "find file ",
    "search file ",
    "search files "
]

    if any(task.startswith(keyword) for keyword in file_keywords):
        if task.startswith("find information"):
            pass
        else:
            return "file_management"

    # Research tasks
    if any(word in task for word in [
        "search", "research", "latest", "find information",
        "news", "compare", "internship", "internships",
        "job", "jobs", "career", "opportunities",
        "information about", "look up"
    ]):
        return "research"

    # Other file management tasks
    if any(word in task for word in [
        "file", "folder", "organize", "read document",
        "create folder"
    ]):
        return "file_management"

    # Coding tasks
    if any(word in task for word in [
        "python", "program", "code", "debug",
        "function", "script", "programming"
    ]):
        return "coding"

    return "general"

def check_approval(user_input):
    """Identify actions that should require user approval."""

    task = user_input.lower()

    sensitive_actions = [
        "delete", "remove", "overwrite", "install",
        "publish", "push to github", "send email",
        "send message", "make payment", "transfer money",
        "purchase", "buy", "run this code", "execute this code"
    ]

    matched_actions = [
        action for action in sensitive_actions
        if action in task
    ]

    return {
        "required": bool(matched_actions),
        "reasons": matched_actions
    }


def plan_task(user_input):
    """Create a step-by-step plan without executing anything."""

    user_input = user_input.strip()

    if not user_input:
        return {
            "goal": "",
            "category": "general",
            "tools": [],
            "steps": [],
            "approval_required": False,
            "approval_reasons": [],
            "status": "invalid",
            "message": "Please provide a task."
        }

    category = classify_task(user_input)

    plans = {
        "calculation": {
            "tools": ["calculator"],
            "steps": [
                "Understand the mathematical expression.",
                "Select the calculator tool.",
                "Execute the calculation.",
                "Check the result.",
                "Present the answer."
            ]
        },

        "coding": {
            "tools": ["python"],
            "steps": [
                "Understand the programming requirements.",
                "Prepare the code structure.",
                "Write the Python code.",
                "Review the code for possible errors.",
                "Explain how the code works."
            ]
        },

        "research": {
            "tools": ["web_search"],
            "steps": [
                "Understand the research question.",
                "Search for relevant information.",
                "Check the reliability of sources.",
                "Summarize the findings.",
                "Provide source links."
            ]
        },
        "computer_control": {
    "tools": ["computer_agent"],
    "steps": [
        "Understand the application requested.",
        "Select the Computer Agent.",
        "Verify the application is allowed.",
        "Launch the application.",
        "Report the result."
    ]
},

        "file_management": {
            "tools": ["file_manager"],
            "steps": [
                "Understand the file management request.",
                "Identify the relevant files or folders.",
                "Prepare the required file operations.",
                "Check whether approval is required.",
                "Report the planned changes."
            ]
        },

        "general": {
            "tools": [],
            "steps": [
                "Understand the user's goal.",
                "Break the task into smaller steps.",
                "Determine what resources are needed.",
                "Prepare a solution.",
                "Present the result to the user."
            ]
        }
    }

    selected_plan = plans[category]
    approval = check_approval(user_input)

    return {
        "goal": user_input,
        "category": category,
        "tools": selected_plan["tools"],
        "steps": selected_plan["steps"],
        "approval_required": approval["required"],
        "approval_reasons": approval["reasons"],
        "status": "planned",
        "message": "Task plan created successfully."
    }


if __name__ == "__main__":

    task = input("What task should Ravi AI plan? ")

    result = plan_task(task)

    print("\n========== RAVI AI TASK PLAN ==========")

    print("\nGoal:", result["goal"])
    print("Category:", result["category"])
    print("Required tools:", result["tools"])

    print("\nSteps:")

    for number, step in enumerate(result["steps"], start=1):
        print(f"{number}. {step}")

    print("\nApproval required:", result["approval_required"])
    print("Approval reasons:", result["approval_reasons"])

    print("\nStatus:", result["status"])
