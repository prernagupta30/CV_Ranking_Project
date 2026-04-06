import re

def truncate_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    t = text[:max_chars]
    last_space = t.rfind(" ")
    if last_space > max_chars * 0.8:
        t = t[:last_space]
    return t + " ..."

def _parse_numbered_list(raw_text: str) -> list:
    items = []
    for line in raw_text.strip().split("\n"):
        cleaned = re.sub(r"^\s*\d+[\.\)\:]\s*", "", line)
        cleaned = re.sub(r"^\s*[-*•]\s*", "", cleaned)
        cleaned = cleaned.strip().rstrip(".")
        if cleaned and len(cleaned) > 3:
            items.append(cleaned)
    seen = set()
    unique = []
    for item in items:
        key = item.lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
