import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()

def generate_answer(prompt, provider="ollama"):
    """Return a consistent result dictionary for Ollama or Gemini."""
    provider = provider.lower().strip()
    start = time.perf_counter()

    if provider == "ollama":
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=240
        )
        response.raise_for_status()
        data = response.json()
        answer = data.get("response", "")
        input_tokens = data.get("prompt_eval_count", 0) or 0
        output_tokens = data.get("eval_count", 0) or 0
        cost = 0.0

    elif provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing. Configure your .env file.")
        if not GEMINI_MODEL:
            raise ValueError("GEMINI_MODEL is missing. Configure your .env file.")

        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )
        answer = response.text or ""
        usage = getattr(response, "usage_metadata", None)
        input_tokens = getattr(usage, "prompt_token_count", 0) or 0
        output_tokens = getattr(usage, "candidates_token_count", 0) or 0

        input_rate = float(os.getenv("INPUT_COST_PER_1M", "0") or 0)
        output_rate = float(os.getenv("OUTPUT_COST_PER_1M", "0") or 0)
        cost = (
            input_tokens * input_rate + output_tokens * output_rate
        ) / 1_000_000

    else:
        raise ValueError("provider must be 'ollama' or 'gemini'")

    latency = time.perf_counter() - start
    return {
        "answer": answer,
        "provider": provider,
        "latency_seconds": round(latency, 3),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "estimated_cost_usd": round(cost, 8)
    }
