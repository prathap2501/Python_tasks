
import os
import json

from dotenv import load_dotenv
from google import genai

from tools import web_search, calculate

load_dotenv()

# Connect Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash"

# Available tools
TOOLS = {
    "web_search": web_search,
    "calculator": calculate
}


def ask_llm(prompt):

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text


def run_agent(user_task):

    history = ""

    print("\nAI Agent Started...\n")

    for step in range(5):

        prompt = f"""
You are a helpful AI Agent.

Your task is to complete:
{user_task}

Available tools:

1. web_search
   Input: A search query.

2. calculator
   Input: A mathematical expression.

Instructions:
- First find the latest USD-INR exchange rate.
- Use the calculator to calculate 500 * rate.
- Never invent a search result.
- Use the search result as the rate.
- After completing the task, provide a final answer.
- Do not repeat a completed tool call.

Previous actions and observations:
{history}

Return ONLY valid JSON in one of these formats:

{{"action":"web_search","input":"USD INR exchange rate today"}}

{{"action":"calculator","input":"500 * 92.70"}}

{{"action":"finish","input":"Your final answer"}}
"""

        response = ask_llm(prompt)

        try:
            decision = json.loads(response)
            action = decision["action"]
            tool_input = decision["input"]

        except (json.JSONDecodeError, KeyError):
            print("Invalid AI response. Stopping.")
            break

        print(f"\nStep {step + 1}")
        print("Action:", action)

        if action == "finish":

            print("\nFINAL ANSWER:")
            print(tool_input)
            return

        if action not in TOOLS:
            print("Unknown tool. Stopping.")
            break

        try:
            result = TOOLS[action](tool_input)

            # Keep observations manageable
            observation = json.dumps(
                result,
                default=str
            )[:5000]

            print("Observation:", observation[:500])

            history += f"""
Action: {action}
Input: {tool_input}
Observation: {observation}
"""

        except Exception as error:
            print("Tool error:", error)

            history += f"""
Action: {action}
Error: {str(error)}
"""

    print("\nAgent stopped: maximum steps reached.")


if __name__ == "__main__":

    task = (
        "Find today's USD-INR exchange rate "
        "and calculate the cost of $500 in INR."
    )

    run_agent(task)
