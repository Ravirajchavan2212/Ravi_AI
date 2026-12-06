
from dotenv import load_dotenv
from google import genai
import os

from memory import load_memory, add_memory

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=api_key)

chat_history = []


def chat_with_ravi(user_input):

    global chat_history

    user_input = user_input.strip()

    if not user_input:
        return "Please enter a message."

    if user_input.lower().startswith("remember that "):

        information = user_input[14:].strip()

        if information:
            return add_memory(information)

        return "Please tell me what to remember."

    saved_memory = load_memory()

    memory_context = (
        "You are Ravi AI, a helpful personal AI assistant. "
        "Explain things clearly.\n"
        "Saved memory:\n"
        + str(saved_memory)
    )

    chat_history.append({
        "role": "user",
        "parts": [{"text": user_input}]
    })

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[memory_context] + chat_history
        )

        answer = response.text or "No response received."

        chat_history.append({
            "role": "model",
            "parts": [{"text": answer}]
        })

        return answer

    except Exception as e:

        chat_history.pop()

        return f"Error: {e}"
