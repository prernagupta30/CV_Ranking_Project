from config import (
    # Import all configuration constants and prompt templates
    RESUMES_DIR, JOB_DESC_FILE, RESULTS_DIR,
    OLLAMA_BASE_URL, LLM1_MODEL, LLM2_MODEL,
    W_LLM1, W_LLM2, NUM_LLM1_QUESTIONS, NUM_LLM2_QUESTIONS,
    MAX_JD_CHARS, MAX_JD_CHARS_EXTRACT, MAX_RESUME_CHARS, MAX_RESUME_CHARS_SKILL,
    EXTRACT_ALL_REQUIREMENTS_PROMPT, CLASSIFY_REQUIREMENTS_PROMPT,
    FALLBACK_BROAD, FALLBACK_SPECIFIC, BATCH_SKILL_CHECK_PROMPT,
    STRENGTHS_PROMPT, WEAKNESSES_PROMPT, FEEDBACK_PROMPT,
    ABSOLUTE_TEMPLATE, RELATIVE_TEMPLATE, CSV_COLUMNS
)

from resume_parsing import parse_pdf, parse_docx, parse_resume, collect_resumes  # Resume file parsing utilities
from ollama_helpers import check_ollama_connection, check_model_available, ollama_generate  # LLM API helpers
from text_helpers import truncate_text, _parse_numbered_list  # Text processing helpers
from requirements_processing import extract_all_requirements, classify_requirements, select_requirements  # JD requirements extraction and classification
from skill_evaluation import batch_check_skills  # Resume skill evaluation
from feedback_generation import generate_feedback  # Feedback generation for resumes
from assessment import generate_absolute_assessment, generate_relative_assessment, _build_skills_summary  # Assessment and summary helpers
from csv_export import write_results_csv  # CSV export utility

from typing import List, Tuple, Dict
import sys

def load_job_description(path: str) -> str:
    """
    Load job description text from a file.
    """
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def normalize_scores(scores: List[float]) -> List[float]:
    """
    Normalize scores to [0, 1] range for fair comparison.
    Handles edge case where all scores are equal.
    """
    lo, hi = min(scores), max(scores)
    if hi - lo < 1e-9:
        return [min(s / 10.0, 1.0) for s in scores]
    return [(s - lo) / (hi - lo) for s in scores]

def main():
    print("Resume Ranking Pipeline (Ollama LLM-powered)")
    # Step 0: Check Ollama connection and models
    print("Checking Ollama connection...")
    # Ensure Ollama server is running and models are available
    if not check_ollama_connection(OLLAMA_BASE_URL):
        print("Cannot connect to Ollama.")
        print("Install Ollama : https://ollama.com")
        print("Start server   : ollama serve")
        sys.exit(1)
    print("Ollama is running")
    for model_name in [LLM1_MODEL, LLM2_MODEL]:
        if not check_model_available(model_name, OLLAMA_BASE_URL):
            print(f"Model '{model_name}' is not available.")
            print(f"Pull it first : ollama pull {model_name}")
            sys.exit(1)
        print(f"Model '{model_name}' is available")
    # Step 1: Load job description from file
    print("Loading job description...")
    job_desc = load_job_description(JOB_DESC_FILE)
    print(f"Job description loaded ({len(job_desc)} chars)")
    # Step 2: Parse resumes from directory
    print("Parsing resumes...")
    resumes = collect_resumes(RESUMES_DIR)
    print(f"Total resumes parsed: {len(resumes)}")
    filenames = [r[0] for r in resumes]
    texts     = [r[1] for r in resumes]
    # Step 3: Extract requirements from job description using LLM
    print("Extracting requirements from JD...")
    all_requirements = extract_all_requirements(
        LLM1_MODEL, job_desc, EXTRACT_ALL_REQUIREMENTS_PROMPT, MAX_JD_CHARS_EXTRACT, OLLAMA_BASE_URL
    )
    if len(all_requirements) == 0:
        print("LLM returned no requirements — using fallbacks")
        all_requirements = FALLBACK_BROAD + FALLBACK_SPECIFIC
    # Classify requirements as broad or specific
    broad_reqs, specific_reqs = classify_requirements(
        LLM1_MODEL, all_requirements, CLASSIFY_REQUIREMENTS_PROMPT, OLLAMA_BASE_URL
    )
    print(f"Found {len(broad_reqs)} broad + {len(specific_reqs)} specific requirements")
    # Select top requirements for each LLM
    llm1_skills, llm2_skills = select_requirements(
        broad_reqs, specific_reqs,
        NUM_LLM1_QUESTIONS, NUM_LLM2_QUESTIONS,
        FALLBACK_BROAD, FALLBACK_SPECIFIC,
    )
    print(f"LLM 1 requirements: {len(llm1_skills)}")
    print(f"LLM 2 requirements: {len(llm2_skills)}")
    # Step 4: Score resumes with LLM 1
    print("Scoring resumes with LLM 1...")
    llm1_scores: List[float] = []
    llm1_matched: List[List[str]] = []
    llm1_missing: List[List[str]] = []
    for fname, text in resumes:
        # Evaluate each resume against LLM 1 requirements
        score, matched, missing = batch_check_skills(
            LLM1_MODEL, text, llm1_skills, BATCH_SKILL_CHECK_PROMPT, MAX_RESUME_CHARS_SKILL, OLLAMA_BASE_URL
        )
        llm1_scores.append(score)
        llm1_matched.append(matched)
        llm1_missing.append(missing)
        print(f"{fname}: {len(matched)}/{len(llm1_skills)} -> {score:.1f}/10")
    # Step 5: Score resumes with LLM 2
    print("Scoring resumes with LLM 2...")
    llm2_scores: List[float] = []
    llm2_matched: List[List[str]] = []
    llm2_missing: List[List[str]] = []
    for fname, text in resumes:
        # Evaluate each resume against LLM 2 requirements
        score, matched, missing = batch_check_skills(
            LLM2_MODEL, text, llm2_skills, BATCH_SKILL_CHECK_PROMPT, MAX_RESUME_CHARS_SKILL, OLLAMA_BASE_URL
        )
        llm2_scores.append(score)
        llm2_matched.append(matched)
        llm2_missing.append(missing)
        print(f"{fname}: {len(matched)}/{len(llm2_skills)} skills -> {score:.1f}/10")
    # Step 6: Generate feedback for each resume
    print("Generating per-resume feedback with LLM 2...")
    feedback_data: List[Dict[str, str]] = []
    for fname, text in resumes:
        print(f"Analysing: {fname}...")
        strengths = generate_feedback(
            LLM2_MODEL, STRENGTHS_PROMPT, job_desc, text, MAX_JD_CHARS, MAX_RESUME_CHARS, OLLAMA_BASE_URL
        )
        weaknesses = generate_feedback(
            LLM2_MODEL, WEAKNESSES_PROMPT, job_desc, text, MAX_JD_CHARS, MAX_RESUME_CHARS, OLLAMA_BASE_URL
        )
        feedback = generate_feedback(
            LLM2_MODEL, FEEDBACK_PROMPT, job_desc, text, MAX_JD_CHARS, MAX_RESUME_CHARS, OLLAMA_BASE_URL
        )
        feedback_data.append({
            "strengths":  strengths,
            "weaknesses": weaknesses,
            "feedback":   feedback,
        })
    # Step 7: Combine scores and rank resumes
    print("Computing final scores...")
    llm1_norm = normalize_scores(llm1_scores)
    llm2_norm = normalize_scores(llm2_scores)
    results: List[Dict] = []
    for i, fname in enumerate(filenames):
        # Weighted combination of LLM scores
        combined = W_LLM1 * llm1_norm[i] + W_LLM2 * llm2_norm[i]
        final_10 = round(combined * 10, 1)
        llm1_summary = _build_skills_summary(
            llm1_matched[i], llm1_missing[i], len(llm1_skills)
        )
        llm2_summary = _build_skills_summary(
            llm2_matched[i], llm2_missing[i], len(llm2_skills)
        )
        results.append({
            "filename":              fname,
            "llm1_raw":              llm1_scores[i],
            "llm1_norm":             llm1_norm[i],
            "llm1_skills_summary":   llm1_summary,
            "llm2_raw":              llm2_scores[i],
            "llm2_norm":             llm2_norm[i],
            "llm2_skills_summary":   llm2_summary,
            "final_score":           final_10,
            "strengths":             feedback_data[i]["strengths"],
            "weaknesses":            feedback_data[i]["weaknesses"],
            "personalized_feedback": feedback_data[i]["feedback"],
        })
    # Sort resumes by final score (descending)
    results.sort(key=lambda r: r["final_score"], reverse=True)
    for rank_idx, r in enumerate(results, start=1):
        r["rank"] = rank_idx
    all_finals = [r["final_score"] for r in results]
    top_score = max(all_finals) if all_finals else 0
    avg_score = sum(all_finals) / len(all_finals) if all_finals else 0
    # Generate absolute and relative assessments for each resume
    for r in results:
        r["absolute_assessment"] = generate_absolute_assessment(
            r["final_score"], r["llm1_raw"], r["llm2_raw"], ABSOLUTE_TEMPLATE, LLM1_MODEL, LLM2_MODEL
        )
        r["relative_assessment"] = generate_relative_assessment(
            r["rank"], len(results), r["final_score"], top_score, avg_score, RELATIVE_TEMPLATE
        )
    # Step 8: Export results to CSV
    print("Exporting CSV...")
    csv_path = write_results_csv(results, RESULTS_DIR, CSV_COLUMNS, LLM1_MODEL, LLM2_MODEL)
    print(f"Results saved to: {csv_path}")
    print("Run the dashboard with: streamlit run dashboard.py")

if __name__ == "__main__":
    main()
