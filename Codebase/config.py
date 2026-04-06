
# Configuration constants and prompt templates for the resume ranking pipeline

# Directory paths
RESUMES_DIR = "./resumes"  # Directory containing resume files
JOB_DESC_FILE = "job_description.txt"  # Job description file
RESULTS_DIR = "./results"  # Output directory for results

# Ollama LLM server configuration
OLLAMA_BASE_URL = "http://localhost:11434"

# LLM model names
LLM1_MODEL = "gemma2:2b"
LLM2_MODEL = "llama3"

# Weighting for final score calculation
W_LLM1 = 0.40
W_LLM2 = 0.60

# Number of requirements/questions for each LLM
NUM_LLM1_QUESTIONS = 5
NUM_LLM2_QUESTIONS = 10

# Character limits for prompts and resume parsing
MAX_JD_CHARS = 2000
MAX_JD_CHARS_EXTRACT = 3000
MAX_RESUME_CHARS = 2000
MAX_RESUME_CHARS_SKILL = 4000

# Prompt templates for LLM interactions
EXTRACT_ALL_REQUIREMENTS_PROMPT = (
    "You are an expert recruiter analyzing a job description. "
    "Extract ALL important requirements, skills, and qualifications "
    "that a candidate must have for this role.\n\n"
    "Job Description:\n{jd_text}\n\n"
    "Instructions:\n"
    "- List EVERY requirement you can identify\n"
    "- Number each requirement (1, 2, 3, ...)\n"
    "- LIST IN ORDER OF IMPORTANCE\n"
    "- Include technical/hard skills, soft skills, experience levels, "
    "education, certifications, and personal qualities\n"
    "- Be specific and actionable\n"
    "- Each requirement should be a clear, evaluable criterion\n"
    "- Do NOT invent requirements not mentioned or implied in the "
    "job description\n"
    "- Extract as many as you can find\n\n"
    "Requirements (most important first):"
)

CLASSIFY_REQUIREMENTS_PROMPT = (
    "You are an expert recruiter. Below is a list of job requirements. "
    "Classify each one as either BROAD or SPECIFIC.\n\n"
    "BROAD = general career-fit qualities\n\n"
    "SPECIFIC = concrete technical skills, tools, technologies, "
    "certifications, domain knowledge, or measurable competencies\n\n"
    "Requirements:\n{numbered_requirements}\n\n"
    "For each requirement, reply with ONLY the number followed by "
    "BROAD or SPECIFIC. Example:\n"
    "1. BROAD\n"
    "2. SPECIFIC\n"
    "3. SPECIFIC\n"
    "4. BROAD\n\n"
    "Your classification:"
)

# Fallback requirements if LLM extraction fails
FALLBACK_BROAD = [
    "relevant professional experience for this kind of role",
    "required educational background or qualifications",
    "demonstrated ability to work effectively in teams",
    "strong communication skills (written and verbal)",
    "problem-solving and analytical thinking ability",
]

FALLBACK_SPECIFIC = [
    "hands-on experience with tools or technologies relevant to the role",
    "project work or portfolio demonstrating relevant capabilities",
    "industry-specific knowledge or domain expertise",
    "leadership, mentoring, or supervisory experience",
    "attention to detail and commitment to quality",
    "ability to manage deadlines and prioritize work",
    "continuous learning and professional development",
    "relevant certifications or specialized training",
    "cross-functional collaboration experience",
    "adaptability and willingness to learn new skills",
]

BATCH_SKILL_CHECK_PROMPT = (
    "You are a strict recruiter evaluating a resume against job "
    "requirements. Be critical — only answer YES if the resume "
    "provides CLEAR, DIRECT evidence.\n\n"
    "Resume:\n{resume_text}\n\n"
    "Requirements:\n{numbered_requirements}\n\n"
    "Rules:\n"
    "- Answer YES only if the resume EXPLICITLY demonstrates the skill "
    "or has closely related experience\n"
    "- Answer NO if the skill is not mentioned, only vaguely implied, "
    "or the evidence is weak\n"
    "- When in doubt, answer NO\n"
    "- Do NOT assume skills that are not written in the resume\n\n"
    "IMPORTANT: Reply with ONLY the number and YES or NO. "
    "No explanations. No extra text. Exactly like this:\n"
    "1. YES\n"
    "2. NO\n"
    "3. NO\n"
    "4. YES\n\n"
    "Your answers:"
)

STRENGTHS_PROMPT = (
    "You are an expert recruiter evaluating a candidate for a specific "
    "role. Analyze the candidate's strengths relative to the job "
    "requirements.\n\n"
    "Job Description:\n{jd_text}\n\n"
    "Candidate's Resume:\n{resume_text}\n\n"
    "List 3-5 specific strengths this candidate has for this role. "
    "For each strength:\n"
    "- Reference actual skills, experiences, or achievements from their "
    "resume\n"
    "- Explain WHY it's relevant to this particular role\n"
    "- Be specific — cite concrete examples from the resume\n\n"
    "Keep each point concise (1-2 sentences). Do not invent information "
    "not present in the resume."
)

WEAKNESSES_PROMPT = (
    "You are an expert recruiter evaluating a candidate for a specific "
    "role. Identify gaps between the candidate's profile and the job "
    "requirements.\n\n"
    "Job Description:\n{jd_text}\n\n"
    "Candidate's Resume:\n{resume_text}\n\n"
    "List 3-5 specific gaps or weaknesses this candidate has relative "
    "to this role. For each gap:\n"
    "- Identify a required skill, qualification, or experience that is "
    "missing or insufficient\n"
    "- Be specific about what the job needs vs. what the candidate "
    "offers\n"
    "- Be constructive — focus on factual gaps, not personal criticism\n\n"
    "Keep each point concise (1-2 sentences). Only mention gaps relevant "
    "to this specific role."
)

FEEDBACK_PROMPT = (
    "You are a career coach providing personalized advice to a job "
    "applicant. Help them strengthen their application for this specific "
    "role.\n\n"
    "Job Description:\n{jd_text}\n\n"
    "Candidate's Resume:\n{resume_text}\n\n"
    "Provide 4-6 specific, actionable recommendations for this candidate. "
    "Include advice on:\n"
    "- Skills or certifications they should acquire or highlight\n"
    "- Experiences they should emphasize or seek out\n"
    "- Resume presentation improvements they should make\n"
    "- How to better position their existing qualifications for this "
    "role\n\n"
    "Be encouraging but honest. Tailor every recommendation to their "
    "specific background and this specific job. Do not give generic "
    "advice."
)

# Templates for assessment summaries
ABSOLUTE_TEMPLATE = (
    "Final Score {final_score:.1f}/10 — {grade}. {explanation} "
    "LLM 1 ({llm1_name}) scored {llm1_score:.1f}/10. "
    "LLM 2 ({llm2_name}) scored {llm2_score:.1f}/10."
)

RELATIVE_TEMPLATE = (
    "Ranked #{rank} out of {total} candidates. "
    "Better than {percentile:.0f}% of applicants in this pool. "
    "{tier} {gap} {avg_note}"
)

# CSV column headers for export
CSV_COLUMNS = [
    "Rank",
    "Resume File",
    "Final Score",
    "LLM 1 Score",
    "LLM 1 Model",
    "LLM 1 Matched Skills",
    "LLM 1 Normalized",
    "LLM 2 Score",
    "LLM 2 Model",
    "LLM 2 Matched Skills",
    "LLM 2 Normalized",
    "Strengths",
    "Weaknesses",
    "Absolute Assessment",
    "Relative Assessment",
    "Personalized Feedback",
]
