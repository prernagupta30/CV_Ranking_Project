import os
import csv
from typing import List, Dict

def write_results_csv(results: List[Dict], output_dir: str, CSV_COLUMNS: list, LLM1_MODEL: str, LLM2_MODEL: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, "resume_rankings.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in results:
            writer.writerow({
                "Rank":                r["rank"],
                "Resume File":         r["filename"],
                "Final Score":         f"{r['final_score']:.1f}",
                "LLM 1 Score":         f"{r['llm1_raw']:.1f}",
                "LLM 1 Model":         LLM1_MODEL,
                "LLM 1 Matched Skills": r["llm1_skills_summary"],
                "LLM 1 Normalized":    f"{r['llm1_norm']:.4f}",
                "LLM 2 Score":         f"{r['llm2_raw']:.1f}",
                "LLM 2 Model":         LLM2_MODEL,
                "LLM 2 Matched Skills": r["llm2_skills_summary"],
                "LLM 2 Normalized":    f"{r['llm2_norm']:.4f}",
                "Strengths":           r["strengths"],
                "Weaknesses":          r["weaknesses"],
                "Absolute Assessment": r["absolute_assessment"],
                "Relative Assessment": r["relative_assessment"],
                "Personalized Feedback": r["personalized_feedback"],
            })
    return csv_path
