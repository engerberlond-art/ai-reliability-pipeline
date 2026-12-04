import json
from typing import Any, Dict, List


def audit_output(raw_text: str, rules: Dict[str, Any]) -> Dict[str, Any]:
    issues: List[str] = []
    text = (raw_text or "").strip()

    if not text:
        return {"passed": False, "issues": ["Empty response"], "parsed": None}

    words = text.split()
    word_count = len(words)

    min_words = rules.get("min_words", 1)
    max_words = rules.get("max_words", 1000)

    if word_count < min_words:
        issues.append(f"Word count too low ({word_count} < {min_words})")
    if word_count > max_words:
        issues.append(f"Word count too high ({word_count} > {max_words})")

    lower_text = text.lower()
    for phrase in rules.get("forbidden_phrases", []):
        if phrase.lower() in lower_text:
            issues.append(f"Forbidden or low-confidence phrase detected: '{phrase}'")

    parsed_data = None
    if rules.get("require_json", False):
        try:
            parsed_data = json.loads(text)
            if isinstance(parsed_data, dict):
                for key in rules.get("required_keys", []):
                    if key not in parsed_data:
                        issues.append(f"Missing required JSON key: '{key}'")
            else:
                issues.append("JSON root must be an object")
        except json.JSONDecodeError as exc:
            issues.append(f"Invalid JSON format: {exc}")

    return {
        "passed": len(issues) == 0,
        "issues": issues,
        "parsed": parsed_data,
    }
