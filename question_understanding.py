
import json

from ai_engine import generate_ai_response


def understand_question(user_input, chat_history=None):

    chat_history = chat_history or []

    recent_context = []

    for message in chat_history[-6:]:
        role = message.get("role", "")
        text = " ".join(
            part.get("text", "")
            for part in message.get("parts", [])
        )

        if text.strip():
            recent_context.append(f"{role}: {text}")

    conversation = "\n".join(recent_context)

    prompt = f"""
You are the question understanding engine of Ravi AI.

Your job is to understand what the user actually means.

Handle:
1. Incomplete questions.
2. Spelling and grammar mistakes.
3. Different wording with the same meaning.
4. Roundabout questions.
5. Follow-up questions using previous conversation.
6. References such as he, she, it, that and his latest one.
7. Do not assume every question about a public figure
   requires web search.

8. General biography, background, education and
   historical achievements can use normal AI knowledge.

9. Use web search only when the user asks for current,
   latest, recent, today's or changing information.

10. A question mentioning a person's name alone
    does not mean web search is required.

11. If the question is broad, answer its general meaning
    without unnecessarily searching the internet.
Do not answer the user's question.

Return ONLY valid JSON:

{{
    "understood_question": "Clear version of the user's question",
    "intent": "The user's actual intent",
    "needs_web_search": true,
    "search_query": "Specific search query if needed"
}}

If web search is unnecessary, use false and an empty search_query.

Previous conversation:
{conversation}

Current user question:
{user_input}
"""

    try:
        response = generate_ai_response(
            "You are a precise question understanding engine. Return valid JSON only.",
            [{
                "role": "user",
                "parts": [{"text": prompt}]
            }]
        )

        response = response.strip()

        if response.startswith("```"):
            response = response.replace("```json", "", 1)
            response = response.replace("```", "").strip()

        result = json.loads(response)

        return {
            "understood_question": result.get(
                "understood_question", user_input
            ),
            "intent": result.get("intent", "general question"),
            "needs_web_search": bool(
                result.get("needs_web_search", False)
            ),
            "search_query": str(
                result.get("search_query", "")
            ).strip()
        }

    except Exception as error:
        print("Question understanding error:", error)

        return {
            "understood_question": user_input,
            "intent": "general question",
            "needs_web_search": False,
            "search_query": ""
        }
