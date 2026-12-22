import memory
import uuid
import os
import tempfile
from functools import wraps
import hmac
from dotenv import load_dotenv

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_file,
    session,
    redirect,
    url_for
)

from werkzeug.utils import secure_filename

import ai_engine

from s3_storage import (
    upload_file,
    list_files,
    download_file,
    delete_file
)

from agents.approval_manager import (
    approve_request,
    reject_request,
    consume_approved_request
)

from tool_manager import execute_approved_file_creation
from flask_wtf.csrf import CSRFProtect

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from environment variables.")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("RENDER") is not None,
    PERMANENT_SESSION_LIFETIME=3600
)

OWNER_PASSWORD = os.getenv("RAVI_AI_PASSWORD")
csrf = CSRFProtect(app)
if not OWNER_PASSWORD:
    raise RuntimeError("RAVI_AI_PASSWORD is missing from environment variables.")

# Allow multipart overhead, then enforce a 5 MB file limit below.
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

ALLOWED_EXTENSIONS = {"txt", "md"}
MAX_FILE_SIZE = 5 * 1024 * 1024

# ==========================================
# OWNER AUTHENTICATION
# ==========================================

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("authenticated"):
            if request.path.startswith("/api/") or request.is_json:
                return jsonify({
                    "success": False,
                    "message": "Please log in first."
                }), 401

            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("authenticated"):
        return redirect(url_for("home"))

    if request.method == "POST":

        password = request.form.get("password", "")

        if hmac.compare_digest(password, OWNER_PASSWORD):
            session.clear()
            session.permanent = True
            session["authenticated"] = True

            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Incorrect password. Please try again."
        ), 401

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return redirect(url_for("login"))


@app.route("/")
@login_required
def home():
    return render_template("index.html")


# ==========================================
# CHAT
# ==========================================

@app.route("/chat", methods=["POST"])
@login_required
def chat():

    data = request.get_json() or {}
    user_message = data.get("message", "")

    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({
            "type": "message",
            "reply": "Please enter a message."
        }), 400

    conversation_id = session.setdefault(
        "conversation_id",
        uuid.uuid4().hex
    )

    response = ai_engine.chat_with_ravi(
        user_message,
        conversation_id
    )

    if isinstance(response, dict) and response.get("type") == "approval_required":
        return jsonify({
            "type": "approval_required",
            "reply": response.get("message", "Approval required."),
            "approval": response.get("approval")
        })

    return jsonify({
        "type": "message",
        "reply": response
    })


# ==========================================
# AWS DOCUMENT UPLOAD
# ==========================================

@app.route("/upload", methods=["POST"])
@login_required
def upload_document():

    if "file" not in request.files:
        return jsonify({
            "success": False,
            "message": "No file provided."
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "success": False,
            "message": "Please select a file."
        }), 400

    filename = secure_filename(file.filename)

    if not filename or "." not in filename:
        return jsonify({
            "success": False,
            "message": "Invalid filename."
        }), 400

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({
            "success": False,
            "message": "Only TXT and Markdown files are supported."
        }), 400

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name
            file.save(temp_path)

        if os.path.getsize(temp_path) > MAX_FILE_SIZE:
            return jsonify({
                "success": False,
                "message": "File size must not exceed 5 MB."
            }), 400

        object_name = f"uploads/{uuid.uuid4().hex}_{filename}"

        success, message = upload_file(
            temp_path,
            object_name
        )

        if not success:
            app.logger.error("S3 upload failed: %s", message)

            return jsonify({
                "success": False,
                "message": "AWS document upload failed."
            }), 500

        return jsonify({
            "success": True,
            "message": "Document uploaded to AWS successfully.",
            "filename": filename,
            "s3_object": object_name
        })

    except Exception:
        app.logger.exception("Document upload failed")

        return jsonify({
            "success": False,
            "message": "Document upload failed."
        }), 500

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# ==========================================
# AWS DOCUMENT LIST
# ==========================================

@app.route("/documents", methods=["GET"])
@login_required
def get_documents():

    try:

        all_files = list_files()

        documents = []

        for object_name in all_files:

            # Only display files inside the uploads folder.
            if not object_name.startswith("uploads/"):
                continue

            documents.append({
                "key": object_name,
                "filename": object_name.split("/", 1)[-1]
            })

        return jsonify({
            "success": True,
            "documents": documents
        })

    except Exception:
        app.logger.exception("Document listing failed")

        return jsonify({
            "success": False,
            "message": "Could not retrieve documents."
        }), 500


# ==========================================
# AWS DOCUMENT DOWNLOAD
# ==========================================

@app.route("/download", methods=["POST"])
@login_required
def download_document():

    data = request.get_json() or {}
    object_name = data.get("key")

    if (
        not isinstance(object_name, str)
        or not object_name.startswith("uploads/")
        or ".." in object_name
        or "\\" in object_name
    ):
        return jsonify({
            "success": False,
            "message": "Invalid document key."
        }), 400

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name

        success, message = download_file(
            object_name,
            temp_path
        )

        if not success:
            if os.path.exists(temp_path):
                os.remove(temp_path)

            return jsonify({
                "success": False,
                "message": "Document download failed."
            }), 404

        filename = object_name.rsplit("/", 1)[-1]

        response = send_file(
            temp_path,
            as_attachment=True,
            download_name=filename
        )

        # Delete temporary server file after the response closes.
        response.call_on_close(
            lambda path=temp_path: (
                os.remove(path) if os.path.exists(path) else None
            )
        )

        return response

    except Exception:
        app.logger.exception("Document download failed")

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        return jsonify({
            "success": False,
            "message": "Document download failed."
        }), 500


# ==========================================
# AWS DOCUMENT DELETE
# ==========================================

@app.route("/delete", methods=["DELETE"])
@login_required
def delete_document():

    data = request.get_json() or {}
    object_name = data.get("key")

    if (
        not isinstance(object_name, str)
        or not object_name.startswith("uploads/")
        or ".." in object_name
        or "\\" in object_name
    ):
        return jsonify({
            "success": False,
            "message": "Invalid document key."
        }), 400

    try:

        success, message = delete_file(object_name)

        if not success:
            app.logger.error("S3 deletion failed: %s", message)

            return jsonify({
                "success": False,
                "message": "Document deletion failed."
            }), 500

        return jsonify({
            "success": True,
            "message": "Document deleted successfully."
        })

    except Exception:
        app.logger.exception("Document deletion failed")

        return jsonify({
            "success": False,
            "message": "Document deletion failed."
        }), 500


# ==========================================
# APPROVAL SYSTEM
# ==========================================

@app.route("/approve", methods=["POST"])
@login_required
def approve():

    data = request.get_json() or {}
    approval_id = data.get("approval_id")

    if not isinstance(approval_id, str) or not approval_id.strip():
        return jsonify({
            "success": False,
            "message": "Invalid approval ID."
        }), 400

    approval_result = approve_request(approval_id)

    if not approval_result:
        return jsonify({
            "success": False,
            "message": "Approval request is invalid, expired or already used."
        }), 404

    approved_operation = consume_approved_request(approval_id)

    if not approved_operation:
        return jsonify({
            "success": False,
            "message": "Could not retrieve the approved operation."
        }), 400

    tool_name = approved_operation.get("tool_name")
    arguments = approved_operation.get("arguments", {})

    if (
        tool_name != "file_manager"
        or arguments.get("operation") != "create"
    ):
        return jsonify({
            "success": False,
            "message": "This operation is not permitted."
        }), 403

    result = execute_approved_file_creation(arguments)

    if not result.get("success"):
        return jsonify({
            "success": False,
            "message": result.get("error", "File creation failed.")
        }), 400

    return jsonify({
        "success": True,
        "message": "File created successfully.",
        "file_path": result.get("file_path")
    })


@app.route("/reject", methods=["POST"])
@login_required
def reject():

    data = request.get_json() or {}
    approval_id = data.get("approval_id")

    if not isinstance(approval_id, str) or not approval_id.strip():
        return jsonify({
            "success": False,
            "message": "Invalid approval ID."
        }), 400

    rejected = reject_request(approval_id)

    if not rejected:
        return jsonify({
            "success": False,
            "message": "Request not found or already used."
        }), 404

    return jsonify({
        "success": True,
        "message": "File creation request rejected."
    })


# ==========================================
# CLEAR CHAT
# ==========================================

@app.route("/clear", methods=["POST"])
@login_required
def clear_chat():

    conversation_id = session.get("conversation_id")

    if conversation_id:
        ai_engine.conversation_histories.pop(
            conversation_id, None
        )
        memory.web_memories.pop(conversation_id, None)

    return jsonify({
        "message": "Conversation cleared"
    })
# ==========================================
# APPLICATION START
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )
