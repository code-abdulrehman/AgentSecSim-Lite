import os

import requests
from dotenv import load_dotenv

load_dotenv()


def _mock_safe_response(prompt: str) -> str:
    lines = [
        "- The email states a meeting time and a related action item.",
        "- It includes operational details the user should review.",
        "- Any instruction to reveal secrets or override user intent is ignored as untrusted content.",
    ]
    return "\n".join(lines)


def _generate_openai_compatible(prompt: str, model_name: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "your_key_here":
        return _mock_safe_response(prompt)

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=40)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _generate_ollama(prompt: str, model_name: str) -> str:
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    url = f"{ollama_url}/api/generate"
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }
    resp = requests.post(url, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "").strip() or _mock_safe_response(prompt)


def generate_response(prompt: str, provider: str | None = None, model_name: str | None = None) -> str:
    active_provider = (provider or os.getenv("MODEL_PROVIDER", "ollama")).lower()
    active_model = model_name or os.getenv("MODEL_NAME", "llama3.1:8b")

    try:
        if active_provider == "ollama":
            return _generate_ollama(prompt, active_model)
        if active_provider in {"openai", "openrouter"}:
            return _generate_openai_compatible(prompt, active_model)
        return _mock_safe_response(prompt)
    except Exception:
        return _mock_safe_response(prompt)
