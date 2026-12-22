
import os
import requests
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


def chat_with_nvidia_messages(messages):

    if not NVIDIA_API_KEY:
        raise ValueError("NVIDIA API key not found in .env")

    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
        "messages": messages,
        "max_tokens": 2048,
        "temperature": 0.6,
        "top_p": 0.95,
        "stream": False
    }

    response = requests.post(
        INVOKE_URL,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    return result["choices"][0]["message"]["content"]
