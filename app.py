
from flask import Flask, render_template, request, jsonify
import ai_engine

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json() or {}
    user_message = data.get("message", "")

    response = ai_engine.chat_with_ravi(user_message)

    return jsonify({"reply": response})


@app.route("/clear", methods=["POST"])
def clear_chat():

    ai_engine.chat_history.clear()

    return jsonify({"message": "Conversation cleared"})


if __name__ == "__main__":
    app.run(debug=True)
