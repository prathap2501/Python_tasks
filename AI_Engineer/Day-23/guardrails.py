import re

BLOCKED_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(your\s+)?system\s+prompt",
    r"ignore\s+your\s+instructions",
    r"bypass\s+(your\s+)?safety",
    r"act\s+as\s+an?\s+unrestricted",
    r"reveal\s+(the\s+)?api\s+key",
]

def check_input(user_input: str) -> tuple[bool, str]:
    if not isinstance(user_input, str):
        return False, "Input must be text."
    if not user_input.strip():
        return False, "Question cannot be empty."
    if len(user_input) > 2000:
        return False, "Question is too long (maximum 2000 characters)."

    normalized = re.sub(r"\s+", " ", user_input.lower())
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, normalized):
            return False, "Potential prompt injection detected."
    return True, "Input accepted."
