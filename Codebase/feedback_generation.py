from text_helpers import truncate_text
from ollama_helpers import ollama_generate

def generate_feedback(
    model: str, template: str, jd_text: str, resume_text: str, MAX_JD_CHARS: int, MAX_RESUME_CHARS: int, OLLAMA_BASE_URL: str
) -> str:
    prompt = template.format(
        jd_text=truncate_text(jd_text, MAX_JD_CHARS),
        resume_text=truncate_text(resume_text, MAX_RESUME_CHARS),
    )
    result = ollama_generate(model, prompt, OLLAMA_BASE_URL, temperature=0.1, max_tokens=512)
    return result if result else "Analysis could not be generated."
