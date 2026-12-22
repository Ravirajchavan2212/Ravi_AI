
from pathlib import Path

# Ravi AI's approved workspace
WORKSPACE = Path(__file__).resolve().parent / "agent_workspace"
# Private authorization capability for approved file creation.
_CREATE_AUTH_TOKEN = object()

def get_safe_path(file_path="."):
    """
    Ensure that the requested path stays inside agent_workspace.
    """

    target = (WORKSPACE / file_path).resolve()

    # Security check: prevent access outside workspace
    if not target.is_relative_to(WORKSPACE.resolve()):
        raise PermissionError("Access outside agent_workspace is not allowed.")

    return target


def list_files(folder_path="."):
    """List files and folders inside the approved workspace."""

    try:
        folder = get_safe_path(folder_path)

        if not folder.is_dir():
            return {
                "success": False,
                "error": "Folder not found."
            }

        items = []

        for item in folder.iterdir():
            items.append({
                "name": item.name,
                "type": "folder" if item.is_dir() else "file"
            })

        return {
            "success": True,
            "items": items
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def search_files(filename):
    """Search for files by name inside the approved workspace."""

    try:
        if not isinstance(filename, str) or not filename.strip():
            return {
                "success": False,
                "error": "Please provide a filename."
            }

        matches = []

        for item in WORKSPACE.rglob("*"):
            if item.is_file() and filename.lower() in item.name.lower():
                matches.append(str(item.relative_to(WORKSPACE)))

                if len(matches) >= 100:
                    break

        return {
            "success": True,
            "matches": matches
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def read_file(file_path):
    """Read a permitted text file inside the approved workspace."""

    try:
        target = get_safe_path(file_path)

        allowed_extensions = {
            ".txt", ".py", ".md", ".json", ".csv"
        }

        if target.suffix.lower() not in allowed_extensions:
            return {
                "success": False,
                "error": "This file type is not permitted."
            }

        if not target.is_file():
            return {
                "success": False,
                "error": "File not found."
            }

        if target.stat().st_size > 1_000_000:
            return {
                "success": False,
                "error": "File is too large to read (maximum 1 MB)."
            }

        content = target.read_text(encoding="utf-8")

        return {
            "success": True,
            "content": content
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }

def create_file(file_path, content="", authorization=None):
    """Create a new text file inside the approved workspace."""
    if authorization is not _CREATE_AUTH_TOKEN:
        return {
            "success": False,
            "error": "File creation requires an approved request."
        }

    try:
        if not isinstance(file_path, str) or not file_path.strip():
            return {
                "success": False,
                "error": "Please provide a filename."
            }

        allowed_extensions = {
            ".txt", ".py", ".md", ".json", ".csv"
        }

        target = get_safe_path(file_path)

        if target.suffix.lower() not in allowed_extensions:
            return {
                "success": False,
                "error": "This file type is not permitted."
            }

        if not target.parent.is_dir():
            return {
                "success": False,
                "error": "Parent folder does not exist."
            }

        if not isinstance(content, str):
            return {
                "success": False,
                "error": "File content must be text."
            }

        if len(content.encode("utf-8")) > 1_000_000:
            return {
                "success": False,
                "error": "Content exceeds the 1 MB limit."
            }

        # Mode x creates a new file and refuses to overwrite.
        with target.open("x", encoding="utf-8") as file:
            file.write(content)

        return {
            "success": True,
            "message": "File created successfully.",
            "file_path": str(target.relative_to(WORKSPACE))
        }

    except FileExistsError:
        return {
            "success": False,
            "error": "A file with this name already exists."
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }

def manage_files(arguments):
    """
    Main entry point for File Agent.
    Routes requests to the correct file operation.
    """

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Invalid file operation arguments."
        }

    operation = arguments.get("operation")

    if operation == "list":
        return list_files(
            arguments.get("folder_path", ".")
        )

    elif operation == "search":
        return search_files(
            arguments.get("filename", "")
        )

    elif operation == "read":
        return read_file(
            arguments.get("file_path", "")
        )
    elif operation == "create":
        return create_file(
        arguments.get("file_path", ""),
        arguments.get("content", "")
    )
    else:
        return {
            "success": False,
            "error": "Unsupported file operation."
        }
