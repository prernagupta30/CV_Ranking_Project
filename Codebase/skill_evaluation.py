from typing import List, Tuple
from text_helpers import truncate_text
from ollama_helpers import ollama_generate

def batch_check_skills(
    model: str, resume_text: str, skills: List[str], BATCH_SKILL_CHECK_PROMPT: str, MAX_RESUME_CHARS_SKILL: int, OLLAMA_BASE_URL: str
) -> Tuple[float, List[str], List[str]]:
    numbered = "\n".join(f"{i+1}. {s}" for i, s in enumerate(skills))
    resume_trunc = truncate_text(resume_text, MAX_RESUME_CHARS_SKILL)
    prompt = BATCH_SKILL_CHECK_PROMPT.format(
        resume_text=resume_trunc,
        numbered_requirements=numbered,
    )
    response = ollama_generate(model, prompt, OLLAMA_BASE_URL, temperature=0.0, max_tokens=256)
    print(f"[DEBUG {model}] Raw response:\n{response[:500]}")
    matched: List[str] = []
    missing: List[str] = []
    answered: set = set()
    import re
    for line in response.strip().split("\n"):
        line_clean = line.strip()
        if not line_clean:
            continue
        m = re.match(
            r"(\d+)\s*[\.\:\)\-\]]*\s*\**\s*(yes|no)\b",
            line_clean,
            re.IGNORECASE,
        )
        if m:
            idx = int(m.group(1)) - 1
            if 0 <= idx < len(skills) and idx not in answered:
                answered.add(idx)
                if m.group(2).lower() == "yes":
                    matched.append(skills[idx])
                else:
                    missing.append(skills[idx])
            continue
        m2 = re.match(r"(\d+)\D", line_clean)
        if m2:
            idx = int(m2.group(1)) - 1
            if 0 <= idx < len(skills) and idx not in answered:
                lower = line_clean.lower()
                if re.search(r"\byes\b", lower):
                    answered.add(idx)
                    matched.append(skills[idx])
                elif re.search(r"\bno\b", lower):
                    answered.add(idx)
                    missing.append(skills[idx])
    for i, s in enumerate(skills):
        if i not in answered:
            missing.append(s)
    if len(answered) == 0:
        print("WARNING: Could not parse any YES/NO from response!")
    total = len(skills)
    score = (len(matched) / total) * 10.0 if total else 5.0
    return round(score, 1), matched, missing
