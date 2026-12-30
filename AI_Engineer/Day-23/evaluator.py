
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from chatbot import ask_pdf_bot
from schemas import EvaluationScore

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def retry_call(function, description):
    """Retry temporary Gemini API errors."""
    for attempt in range(5):
        try:
            return function()

        except Exception as error:
            status = getattr(error, "code", None)

            if status is None:
                response = getattr(error, "response", None)
                status = getattr(response, "status_code", None)

            if status not in (429, 500, 502, 503, 504):
                raise

            if attempt == 4:
                print(f"\n{description} failed after 5 attempts.")
                raise

            wait_seconds = 2 ** (attempt + 1)
            print(
                f"\nGemini error {status}. "
                f"Retrying {description} in {wait_seconds} seconds "
                f"(attempt {attempt + 2}/5)..."
            )
            time.sleep(wait_seconds)


def judge(question, expected, answer, context):
    prompt = f"""
You are an impartial evaluator of a PDF question-answering system.
Score each metric from 0.0 to 1.0.

Question: {question}
Reference answer: {expected}
Chatbot answer: {answer}
Retrieved PDF context: {context}

faithfulness: Are claims in the chatbot answer supported by the context?
answer_relevance: Does the answer address the question correctly?
context_precision: Is the retrieved context relevant to this question?

Return ONLY a JSON object with keys:
faithfulness, answer_relevance, context_precision, reason.
Do not use markdown fences.
"""

    response = retry_call(
        lambda: client.models.generate_content(
            model=MODEL,
            contents=prompt
        ),
        "Judge request"
    )

    raw = (response.text or "").strip()

    if raw.startswith("```"):
        raw = raw.split("```", 2)[1].strip()
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    return EvaluationScore.model_validate_json(raw)


def save_json(path, data):
    Path(path).write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def run_suite(label, use_guard, validate):
    dataset = json.loads(
        Path("eval_dataset.json").read_text(encoding="utf-8")
    )

    progress_file = Path(f"{label}_progress.json")
    results_file = Path(f"{label}_results.json")

    # Resume previously completed questions.
    if progress_file.exists():
        rows = json.loads(progress_file.read_text(encoding="utf-8"))
        completed_ids = {row["id"] for row in rows}
        print(f"\nResuming {label}: {len(rows)} questions already completed.")
    else:
        rows = []
        completed_ids = set()

    for index, item in enumerate(dataset, start=1):
        if item["id"] in completed_ids:
            continue

        print(
            f"\n{label}: {index}/{len(dataset)} - "
            f"{item['question']}"
        )

        result, context = retry_call(
            lambda: ask_pdf_bot(
                item["question"],
                use_guard=use_guard,
                validate=validate
            ),
            "Chatbot request"
        )

        score = judge(
            item["question"],
            item["expected_answer"],
            result["answer"],
            context
        )

        rows.append({
            "id": item["id"],
            "question": item["question"],
            "answer": result["answer"],
            "faithfulness": score.faithfulness,
            "answer_relevance": score.answer_relevance,
            "context_precision": score.context_precision,
            "reason": score.reason
        })

        # Save after every completed question.
        save_json(progress_file, rows)
        print(f"Saved progress: {len(rows)}/{len(dataset)}")

    save_json(results_file, rows)

    if progress_file.exists():
        progress_file.unlink()

    return rows


def averages(rows):
    keys = [
        "faithfulness",
        "answer_relevance",
        "context_precision"
    ]

    return {
        key: sum(row[key] for row in rows) / len(rows)
        for key in keys
    }


def main():
    dataset = json.loads(
        Path("eval_dataset.json").read_text(encoding="utf-8")
    )

    print(
        f"\nThis evaluation contains {len(dataset)} questions "
        "for BEFORE and AFTER."
    )
    print("It may consume Gemini API quota.")
    print("Temporary Gemini errors will be retried.")
    print("Completed questions will be saved for resuming.")

    confirm = input("\nType YES to continue: ").strip()

    if confirm != "YES":
        print("Cancelled. No evaluation was run.")
        return

    try:
        before = run_suite(
            "before",
            use_guard=False,
            validate=False
        )

        after = run_suite(
            "after",
            use_guard=True,
            validate=True
        )

        before_avg = averages(before)
        after_avg = averages(after)

        lines = [
            "DAY 23 - BEFORE VS AFTER REPORT",
            "Scores are averages from the evaluation.",
            "",
            f"{'Metric':<22} {'Before':>10} {'After':>10}",
            "-" * 44
        ]

        for key, label in [
            ("faithfulness", "Faithfulness"),
            ("answer_relevance", "Answer relevance"),
            ("context_precision", "Context precision")
        ]:
            lines.append(
                f"{label:<22} "
                f"{before_avg[key]:>10.3f} "
                f"{after_avg[key]:>10.3f}"
            )

        lines += [
            "",
            "Security controls enabled in AFTER run:",
            "Input guard and Pydantic validation.",
            "Review logs/requests.jsonl for token, cost and latency.",
            "Estimated costs depend on correct model prices in .env."
        ]

        report = "\n".join(lines)

        Path("evaluation_report.txt").write_text(
            report,
            encoding="utf-8"
        )

        print("\n" + report)
        print(
            "\nSaved: before_results.json, after_results.json, "
            "evaluation_report.txt"
        )

    except Exception as error:
        print("\nEvaluation stopped because of an error:")
        print(error)
        print(
            "\nCompleted questions are saved in the progress JSON file. "
            "Fix the issue and run evaluator.py again to resume."
        )


if __name__ == "__main__":
    main()
