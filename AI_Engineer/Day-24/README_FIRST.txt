DAY 24 - BEGINNER STARTER ZIP
=============================

IMPORTANT:
This ZIP contains your Python project files and instructions.
It does NOT contain the Ollama Windows installer or the AI model.
Those must be installed/downloaded separately because they are large programs.

START HERE (Windows):
---------------------

PART A - Install Ollama (one time only)
1. Open this website:
   https://ollama.com/download/windows
2. Download Ollama for Windows.
3. Open the downloaded installer and complete installation.
4. Close PowerShell completely.
5. Open a NEW PowerShell window.
6. Type:
   ollama --version

If PowerShell says "ollama is not recognized":
- Restart your computer once.
- Open a new PowerShell window and try again.
- If it still fails, open the Ollama installer again and reinstall.
- You can also check whether this file exists:
  %LOCALAPPDATA%\Programs\Ollama\ollama.exe

PART B - Download the AI model
------------------------------
In PowerShell, type:

ollama pull qwen2.5:1.5b

Wait for the download to finish. Internet is required for this download.

Then test it:

ollama run qwen2.5:1.5b

Type:
Explain artificial intelligence in simple words.

To leave the model, type:
/bye

PART C - Open this project
--------------------------
1. Extract this ZIP file.
2. Move the extracted Day-24-Starter folder to a simple location, for example:
   C:\AI_Engineer\Day-24
   (You can keep it elsewhere if you prefer.)
3. Open that folder in VS Code.
4. In VS Code, choose Terminal > New Terminal.
5. Install the Python packages:

   py -m pip install -r requirements.txt

If "py" is not recognized, try:
   python -m pip install -r requirements.txt

PART D - Test Ollama from Python
--------------------------------
Make sure Ollama is installed and the model has been downloaded.
In the VS Code terminal, run:

python test_ollama.py

You should see an answer from Qwen.

PART E - Optional Gemini comparison
-----------------------------------
1. Make a copy of ".env.example".
2. Rename the copy to ".env".
3. Open .env and enter your Gemini API key and a Gemini model name
   that works with your API key.
4. Never share or upload .env.

Then run:

python compare_models.py

The script tests 10 example questions with Ollama and Gemini.
It saves the results in comparison_results.csv.

If you have not configured Gemini yet, the Ollama tests can still run.
Gemini rows will show an error until you configure .env.

IMPORTANT FOR YOUR 8 GB RAM COMPUTER:
-------------------------------------
- Start with qwen2.5:1.5b.
- Close unnecessary applications while the model runs.
- Do not download a 7B or 8B model for this first exercise.
- The first response may be slower because the model is loading.

FILES IN THIS ZIP:
------------------
test_ollama.py          - checks local Ollama
llm_client.py           - same Python interface for Ollama and Gemini
compare_models.py       - compares both models on 10 prompts
finetuning_data.jsonl   - small example training dataset
.env.example            - safe configuration template
requirements.txt        - Python packages
.gitignore              - prevents secrets and temporary files from GitHub

Do these tasks in order. First get "ollama --version" working.
