
import json
import re
from pathlib import Path
from datetime import datetime

MEMORY_FILE = Path(__file__).resolve().parent / "memory.json"
# Separate personal memory for each web browser session
web_memories = {}


def load_web_memory(session_id):
    return web_memories.get(session_id, [])


def add_web_memory(session_id, information):
    information = information.strip()

    if not information:
        return "Please provide information to remember."

    memory = web_memories.setdefault(session_id, [])

    for item in memory:
        if item["content"].lower() == information.lower():
            return "I already remember this information."

    memory.append({
        "category": detect_category(information),
        "content": information,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    })

    return "I have saved this information to my personal memory."

def save_memory(memory):
    """Save structured memories permanently."""
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


def detect_category(information):
    """Automatically identify the memory category."""

    text = information.lower()

    if any(word in text for word in ["student", "college", "education", "degree", "e&tc"]):
        return "education"

    if any(word in text for word in ["learning", "python", "programming", "skill"]):
        return "skills"

    if any(word in text for word in ["building", "project", "developing", "created"]):
        return "projects"

    if any(word in text for word in ["prefer", "like", "dislike", "favourite"]):
        return "preferences"

    if any(word in text for word in ["goal", "career", "want to become", "aim"]):
        return "goals"

    if "name is" in text:
        return "personal"

    return "general"


def load_memory():
    """Load memories and migrate old text memories automatically."""

    if not MEMORY_FILE.exists():
        return []

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            memory = json.load(file)

        if not isinstance(memory, list):
            raise ValueError("Memory file must contain a list.")

        updated_memory = []
        migrated = False

        for item in memory:

            if isinstance(item, str):
                updated_memory.append({
                    "category": detect_category(item),
                    "content": item,
                    "created_at": datetime.now().strftime("%Y-%m-%d")
                })
                migrated = True

            elif isinstance(item, dict) and all(
                key in item for key in ["category", "content", "created_at"]
            ):
                updated_memory.append(item)

            else:
                raise ValueError("Invalid memory record found.")

        if migrated:
            save_memory(updated_memory)

        return updated_memory

    except json.JSONDecodeError as error:
        raise ValueError(
            "memory.json is corrupted. Restore it from backup."
        ) from error


def add_memory(information):
    """Add a new structured memory without duplicates."""

    information = information.strip()

    if not information:
        return "Please provide information to remember."

    memory = load_memory()

    for item in memory:
        if item["content"].lower() == information.lower():
            return "I already remember this information."

    new_memory = {
        "category": detect_category(information),
        "content": information,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }

    memory.append(new_memory)
    save_memory(memory)

    return "I have saved this information to my memory."


def search_memory(query, limit=5):
    """Find relevant memories using keyword matching."""

    memory = load_memory()

    stopwords = {
        "what", "who", "where", "when", "why", "how",
        "am", "is", "are", "the", "a", "an", "i",
        "my", "me", "do", "does", "did", "you",
        "can", "could", "tell", "about", "please",
        "and", "or", "in", "on", "to", "of",
        "which", "it", "for"
    }

    synonyms = {
        "studying": "student",
        "study": "student",
        "education": "student",
        "programming": "python",
        "language": "python",
        "learning": "learn"
    }

    words = set(re.findall(r"\b\w+\b", query.lower())) - stopwords

    words = {
        synonyms.get(word, word)
        for word in words
    }

    results = []

    for item in memory:

        content = item["content"].lower()
        item_words = set(re.findall(r"\b\w+\b", content))

        score = len(words.intersection(item_words))

        if score > 0:
            results.append((score, item["content"]))

    results.sort(key=lambda result: result[0], reverse=True)

    return [content for score, content in results[:limit]]


def delete_memory(information):
    """Delete a specific memory by its content."""

    memory = load_memory()

    updated_memory = [
        item for item in memory
        if item["content"].lower() != information.strip().lower()
    ]

    if len(updated_memory) == len(memory):
        return "I could not find that memory."

    save_memory(updated_memory)

    return "Memory deleted successfully."
