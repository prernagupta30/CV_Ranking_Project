
# Resume assessment and summary utilities
from typing import List

def generate_absolute_assessment(
    final_score: float, llm1_score: float, llm2_score: float, ABSOLUTE_TEMPLATE: str, LLM1_MODEL: str, LLM2_MODEL: str
) -> str:
    """
    Generate an absolute assessment for a resume based on scores.
    Returns a formatted summary string.
    """
    if final_score >= 8.0:
        g, e = "EXCELLENT", (
            "This resume strongly addresses the job requirements "
            "across both LLM evaluations."
        )
    elif final_score >= 6.0:
        g, e = "GOOD", (
            "The resume covers many required skills and shows "
            "relevant domain experience."
        )
    elif final_score >= 4.0:
        g, e = "MODERATE", (
            "The resume has some relevant skills but notable gaps "
            "remain in key areas."
        )
    elif final_score >= 2.0:
        g, e = "WEAK", (
            "Limited alignment with the job requirements. Only "
            "peripheral skills match."
        )
    else:
        g, e = "POOR", (
            "The resume appears to target a different role/domain. "
            "Very little overlap with requirements."
        )
    return ABSOLUTE_TEMPLATE.format(
        final_score=final_score,
        grade=g,
        explanation=e,
        llm1_name=LLM1_MODEL,
        llm2_name=LLM2_MODEL,
        llm1_score=llm1_score,
        llm2_score=llm2_score,
    ).strip()

def generate_relative_assessment(
    rank: int, total: int, final_score: float,
    top_score: float, avg_score: float, RELATIVE_TEMPLATE: str
) -> str:
    """
    Generate a relative assessment for a resume based on ranking and scores.
    Returns a formatted summary string.
    """
    percentile = (total - rank) / total * 100 if total else 0
    if rank == 1:
        tier = "This is the TOP-RANKED candidate."
    elif rank <= max(1, int(total * 0.25)):
        tier = "In the top 25% of applicants."
    elif rank <= max(1, int(total * 0.50)):
        tier = "In the upper half of applicants."
    else:
        tier = "In the lower half of applicants."
    gap = ""
    if rank > 1 and top_score > 0:
        gap = (
            f"Scores {(top_score - final_score) / top_score * 100:.0f}% "
            f"below the top candidate."
        )
    if final_score > avg_score:
        avg_note = f"Above the pool average ({avg_score:.1f})."
    elif final_score < avg_score:
        avg_note = f"Below the pool average ({avg_score:.1f})."
    else:
        avg_note = f"At the pool average ({avg_score:.1f})."
    return RELATIVE_TEMPLATE.format(
        rank=rank, total=total, percentile=percentile,
        tier=tier, gap=gap, avg_note=avg_note,
    ).strip()

def _build_skills_summary(
    matched: List[str], missing: List[str], total: int
) -> str:
    """
    Build a summary string of matched and missing skills for a resume.
    """
    parts = []
    if matched:
        parts.append(
            f"YES ({len(matched)}/{total}): " + "; ".join(matched)
        )
    else:
        parts.append(f"YES (0/{total}): none")
    if missing:
        parts.append("NO: " + "; ".join(missing))
    return ". ".join(parts)
