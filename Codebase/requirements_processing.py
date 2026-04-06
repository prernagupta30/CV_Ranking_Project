from typing import List, Tuple, Dict
from text_helpers import truncate_text, _parse_numbered_list
from ollama_helpers import ollama_generate

def extract_all_requirements(model: str, jd_text: str, EXTRACT_ALL_REQUIREMENTS_PROMPT: str, MAX_JD_CHARS_EXTRACT: int, OLLAMA_BASE_URL: str) -> List[str]:
    prompt = EXTRACT_ALL_REQUIREMENTS_PROMPT.format(
        jd_text=truncate_text(jd_text, MAX_JD_CHARS_EXTRACT),
    )
    raw = ollama_generate(model, prompt, OLLAMA_BASE_URL, temperature=0.0, max_tokens=2048)
    skills = _parse_numbered_list(raw)
    print(f"LLM extracted {len(skills)} requirements from JD")
    return skills

def classify_requirements(
    model: str, requirements: List[str], CLASSIFY_REQUIREMENTS_PROMPT: str, OLLAMA_BASE_URL: str
) -> Tuple[List[str], List[str]]:
    if not requirements:
        return [], []
    numbered = "\n".join(
        f"{i+1}. {r}" for i, r in enumerate(requirements)
    )
    prompt = CLASSIFY_REQUIREMENTS_PROMPT.format(
        numbered_requirements=numbered,
    )
    response = ollama_generate(
        model, prompt, OLLAMA_BASE_URL, temperature=0.0, max_tokens=512,
    )
    print(f"[DEBUG] Raw classification response:\n{response[:800]}")
    broad: List[str] = []
    specific: List[str] = []
    classified: set = set()
    classification_map: Dict[int, str] = {}
    for line in response.strip().split("\n"):
        line_clean = line.strip()
        if not line_clean:
            continue
        import re
        m = re.match(
            r"(\d+)\s*[\.\:\)\-\]]*\s*\**\s*(broad|specific)\b",
            line_clean,
            re.IGNORECASE,
        )
        if m:
            idx = int(m.group(1)) - 1
            if 0 <= idx < len(requirements) and idx not in classified:
                classified.add(idx)
                label = m.group(2).upper()
                classification_map[idx] = label
                if label == "BROAD":
                    broad.append(requirements[idx])
                else:
                    specific.append(requirements[idx])
            continue
        m2 = re.match(r"(\d+)\D", line_clean)
        if m2:
            idx = int(m2.group(1)) - 1
            if 0 <= idx < len(requirements) and idx not in classified:
                lower = line_clean.lower()
                if "broad" in lower:
                    classified.add(idx)
                    classification_map[idx] = "BROAD"
                    broad.append(requirements[idx])
                elif "specific" in lower:
                    classified.add(idx)
                    classification_map[idx] = "SPECIFIC"
                    specific.append(requirements[idx])
    for i, r in enumerate(requirements):
        if i not in classified:
            classification_map[i] = "SPECIFIC (unclassified)"
            specific.append(r)
    print("")
    print("REQUIREMENT CLASSIFICATION (verify correctness below)")
    print("")
    for i, r in enumerate(requirements):
        label = classification_map.get(i, "???")
        marker = "B" if "BROAD" in label else "S"
        if "unclassified" in label:
            marker = "!"
        print(f"    {marker} {i+1:>2}. [{label:<22}] {r[:60]}")
    return broad, specific

def select_requirements(
    broad: List[str], specific: List[str],
    num_broad: int, num_specific: int,
    fallback_broad: List[str], fallback_specific: List[str],
) -> Tuple[List[str], List[str]]:
    selected_broad = broad[:num_broad]
    selected_specific = specific[:num_specific]
    borrowed_to_broad = 0
    borrowed_to_specific = 0
    fallback_broad_count = 0
    fallback_specific_count = 0
    if len(selected_broad) < num_broad:
        extra_specific = specific[num_specific:]
        for s in extra_specific:
            if len(selected_broad) >= num_broad:
                break
            selected_broad.append(s)
            borrowed_to_broad += 1
    if len(selected_specific) < num_specific:
        extra_broad = broad[num_broad:]
        for b in extra_broad:
            if len(selected_specific) >= num_specific:
                break
            selected_specific.append(b)
            borrowed_to_specific += 1
    existing = {r.lower() for r in selected_broad + selected_specific}
    if len(selected_broad) < num_broad:
        for fb in fallback_broad:
            if fb.lower() not in existing:
                selected_broad.append(fb)
                existing.add(fb.lower())
                fallback_broad_count += 1
            if len(selected_broad) >= num_broad:
                break
    if len(selected_specific) < num_specific:
        for fb in fallback_specific:
            if fb.lower() not in existing:
                selected_specific.append(fb)
                existing.add(fb.lower())
                fallback_specific_count += 1
            if len(selected_specific) >= num_specific:
                break
    dropped_broad = max(0, len(broad) - num_broad)
    dropped_specific = max(0, len(specific) - num_specific)
    print("")
    print("SELECTION SUMMARY")
    print(f"BROAD  : {len(broad)} available -> selected top {len(selected_broad[:num_broad])}, dropped {dropped_broad}")
    if borrowed_to_broad:
        print(f"    + {borrowed_to_broad} borrowed from specific overflow")
    if fallback_broad_count:
        print(f"    + {fallback_broad_count} from generic fallbacks")
    print(f"SPECIFIC: {len(specific)} available -> selected top {len(selected_specific[:num_specific])}, dropped {dropped_specific}")
    if borrowed_to_specific:
        print(f"    + {borrowed_to_specific} borrowed from broad overflow")
    if fallback_specific_count:
        print(f"    + {fallback_specific_count} from generic fallbacks")
    if dropped_broad > 0:
        print("Dropped broad requirements (lower priority):")
        for r in broad[num_broad:]:
            print(f"      {r[:70]}")
    if dropped_specific > 0:
        print("Dropped specific requirements (lower priority):")
        for r in specific[num_specific:]:
            print(f"      {r[:70]}")
    return selected_broad[:num_broad], selected_specific[:num_specific]
