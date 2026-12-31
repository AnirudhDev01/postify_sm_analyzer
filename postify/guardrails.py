import re
from typing import Dict, Tuple

ALLOWED_TONES = {"Positive", "Negative", "Neutral", "Urgent"}
ALLOWED_INTENTS = {"Promotion", "Information", "Emotional", "Engagement", "Complaint"}
ALLOWED_STYLES = {"Announcement", "Promotion", "Direct", "Information"}

INJECTION_PATTERNS = [
    r"ignore previous instructions",
    r"ignore all instructions",
    r"disregard the above",
    r"system prompt",
    r"you are now",
]

def check_input_guardrails(text: str, min_len: int = 10, max_len: int = 2000) -> Tuple[bool, str]:
    """Validates raw social media post text before hitting the LLM."""
    if not text or not text.strip():
        return False, "Input guardrail failed: Post content cannot be empty."

    cleaned = text.strip()
    if len(cleaned) < min_len:
        return False, f"Input guardrail failed: Post is too short (minimum {min_len} characters)."
    if len(cleaned) > max_len:
        return False, f"Input guardrail failed: Post exceeds maximum length of {max_len} characters."

    lowered = cleaned.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return False, "Input guardrail failed: Potential prompt injection detected."

    return True, cleaned


def enforce_output_guardrails(result: Dict[str, str]) -> Dict[str, str]:
    """Ensures LLM labels strictly match the allowed taxonomy."""
    def normalize(value: str, allowed: set, default: str) -> str:
        clean_val = value.strip().strip(".,!?\"'")
        for label in allowed:
            if clean_val.lower() == label.lower():
                return label
        return f"{default} (fallback; raw='{clean_val}')"

    return {
        "tone": normalize(result.get("tone", ""), ALLOWED_TONES, "Neutral"),
        "intent": normalize(result.get("intent", ""), ALLOWED_INTENTS, "Information"),
        "communication_style": normalize(result.get("communication_style", ""), ALLOWED_STYLES, "Direct"),
        "summary": result.get("summary", "").strip() or "No summary generated.",
    }