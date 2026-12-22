
import subprocess

# Only these applications are allowed
ALLOWED_APPLICATIONS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "vscode": ["code"]
}


def open_application(application_name):
    """Open an application from the approved list."""

    if not isinstance(application_name, str):
        return {
            "success": False,
            "message": "Invalid application name."
        }

    application_name = application_name.lower().strip()

    if application_name not in ALLOWED_APPLICATIONS:
        return {
            "success": False,
            "message": "This application is not allowed."
        }

    try:
        subprocess.Popen(
            ALLOWED_APPLICATIONS[application_name],
            shell=False
        )

        return {
            "success": True,
            "message": f"Opening {application_name}."
        }

    except OSError as error:
        return {
            "success": False,
            "message": str(error)
        }
