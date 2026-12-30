import json
import re
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "requests.jsonl"

def mask_pii(text: str) -> str:
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', '[EMAIL_REDACTED]', text)
    text = re.sub(r'\b\d{10}\b', '[PHONE_REDACTED]', text)
    return text

def log_request(question, status, input_tokens, output_tokens, latency_seconds,
                input_price_per_million=0.0, output_price_per_million=0.0):
    total_tokens = int(input_tokens or 0) + int(output_tokens or 0)
    estimated_cost = (
        int(input_tokens or 0) * float(input_price_per_million)
        + int(output_tokens or 0) * float(output_price_per_million)
    ) / 1_000_000

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": mask_pii(str(question)),
        "status": status,
        "input_tokens": int(input_tokens or 0),
        "output_tokens": int(output_tokens or 0),
        "total_tokens": total_tokens,
        "latency_seconds": round(float(latency_seconds), 3),
        "estimated_cost_usd": round(estimated_cost, 8)
    }
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record
