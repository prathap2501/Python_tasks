import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

if not api_key:
    print("ERROR: API key not found")
else:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model,
            contents="Explain electric vehicles in two sentences."
        )

        print("Gemini API connection successful!")
        print(response.text)

    except Exception as e:
        print("Gemini API error:", e)