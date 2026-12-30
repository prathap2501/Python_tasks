import csv
from llm_client import generate_answer

prompts = [
    "What is artificial intelligence?",
    "Explain machine learning with a simple example.",
    "What is deep learning?",
    "Explain natural language processing.",
    "What is a large language model?",
    "What is the difference between AI and machine learning?",
    "Explain Python programming in simple words.",
    "What is a neural network?",
    "Explain RAG with a practical example.",
    "What is the difference between fine-tuning and RAG?"
]

results = []

for number, prompt in enumerate(prompts, start=1):
    print(f"\n{'=' * 65}")
    print(f"QUESTION {number}: {prompt}")

    for provider in ["ollama", "gemini"]:
        print(f"\n--- {provider.upper()} ---")
        try:
            result = generate_answer(prompt, provider)
            print(result["answer"])
            print("Latency:", result["latency_seconds"], "seconds")
            print("Input tokens:", result["input_tokens"])
            print("Output tokens:", result["output_tokens"])
            print("Estimated cost (USD):", result["estimated_cost_usd"])

            results.append({
                "question_number": number,
                "question": prompt,
                "provider": provider,
                "answer": result["answer"],
                "latency_seconds": result["latency_seconds"],
                "input_tokens": result["input_tokens"],
                "output_tokens": result["output_tokens"],
                "estimated_cost_usd": result["estimated_cost_usd"],
                "quality_score_1_to_5": ""
            })
        except Exception as error:
            print("Could not run this provider:", error)
            results.append({
                "question_number": number,
                "question": prompt,
                "provider": provider,
                "answer": "ERROR: " + str(error),
                "latency_seconds": "",
                "input_tokens": "",
                "output_tokens": "",
                "estimated_cost_usd": "",
                "quality_score_1_to_5": ""
            })

output_file = "comparison_results.csv"
with open(output_file, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=list(results[0].keys()))
    writer.writeheader()
    writer.writerows(results)

print(f"\nFinished. Results saved to: {output_file}")
print("Open the CSV in Excel and manually score answer quality from 1 to 5.")
