
import json
import os

MEMORY_FILE = "memory.json"


def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as file:
            return json.load(file)

    return []


def save_memory(memory):
    with open(MEMORY_FILE, "w") as file:
        json.dump(memory, file, indent=4)


def add_memory(information):
    memory = load_memory()

    if information not in memory:
        memory.append(information)
        save_memory(memory)

        return "I have saved this information to my memory."

    return "I already remember this information."
