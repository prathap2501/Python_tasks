import requests

MODEL = "qwen2.5:1.5b"

print("Checking whether Ollama is running...")
try:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODEL,
            "prompt": "Explain artificial intelligence in simple words.",
            "stream": False
        },
        timeout=180
    )
    response.raise_for_status()
    data = response.json()
    print("\nQWEN ANSWER:\n")
    print(data.get("response", "No answer returned."))
    print("\nSUCCESS: Python connected to Ollama.")
except requests.exceptions.ConnectionError:
    print("\nERROR: Cannot connect to Ollama.")
    print("Install/start Ollama, then try again.")
except requests.exceptions.HTTPError as error:
    print("\nHTTP ERROR:", error)
    print("Check that the model is downloaded:")
    print("ollama pull qwen2.5:1.5b")
except Exception as error:
    print("\nERROR:", error)
