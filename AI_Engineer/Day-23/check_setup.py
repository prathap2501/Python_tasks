import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
print("Python setup check")
print("------------------")
print("PDF exists:", Path("AI_ML_Basics.pdf").exists())
print("API key configured:", bool(os.getenv("GEMINI_API_KEY")) and
      os.getenv("GEMINI_API_KEY") != "PASTE_YOUR_GEMINI_API_KEY_HERE")
print("Model:", os.getenv("GEMINI_MODEL", "gemini-3.5-flash"))
if not Path("AI_ML_Basics.pdf").exists():
    print("\nACTION: Copy your Day-20 AI_ML_Basics.pdf into this folder.")
if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "PASTE_YOUR_GEMINI_API_KEY_HERE":
    print("\nACTION: Copy .env.example to .env and add your Gemini API key.")
