
from dotenv import load_dotenv
from google import genai
import os

from memory import load_memory, save_memory, add_memory

from rag.document_loader import load_text_file

content = load_text_file("sample.txt")

print(content)
# Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
    exit()


# Connect to Gemini
client = genai.Client(api_key=api_key)


# Load saved long-term memory
saved_memory = load_memory()


# Welcome screen
print("=" * 40)
print("       WELCOME TO RAVI AI")
print("=" * 40)

print("RAVI AI is ready!")
print("Type 'exit' to stop.")
print("Type 'remember that ...' to save information.\n")


# Short-term conversation memory
chat_history = []


# Main conversation loop
while True:

    user_input = input("You: ").strip()

    # Exit command
    if user_input.lower() == "exit":
        print("RAVI AI: Goodbye!")
        break


    # Save information to long-term memory
    if user_input.lower().startswith("remember that "):

        information = user_input[14:].strip()

        if information:
            result = add_memory(information)

            saved_memory = load_memory()

            print("\nRAVI AI:", result, "\n")
        else:
            print("\nRAVI AI: Please tell me what to remember.\n")

        continue


    # Add user message to conversation history
    chat_history.append({
        "role": "user",
        "parts": [{"text": user_input}]
    })


    try:

        # Give saved memory to Gemini
        memory_context = (
            "These are facts saved in your long-term memory:\n"
            + str(saved_memory)
            + "\nUse these facts when relevant."
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[memory_context] + chat_history
        )


        # Display AI response
        print("\nRAVI AI:", response.text, "\n")


        # Save AI response in short-term memory
        chat_history.append({
            "role": "model",
            "parts": [{"text": response.text}]
        })


    except Exception as e:

        print("Error:", e)

        # Remove failed user message
        chat_history.pop()
