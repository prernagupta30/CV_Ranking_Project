import os
import glob
from typing import List, Tuple
import PyPDF2
from docx import Document

def parse_pdf(filepath: str) -> str:
    text_parts: List[str] = []
    with open(filepath, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)

def parse_docx(filepath: str) -> str:
    doc = Document(filepath)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

def parse_resume(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return parse_pdf(filepath)
    elif ext == ".docx":
        return parse_docx(filepath)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

def collect_resumes(directory: str) -> List[Tuple[str, str]]:
    files = sorted(
        glob.glob(os.path.join(directory, "*.pdf"))
        + glob.glob(os.path.join(directory, "*.docx"))
    )
    if not files:
        print(f"No PDF/DOCX files found in '{directory}/'")
        sys.exit(1)
    resumes: List[Tuple[str, str]] = []
    for fp in files:
        try:
            text = parse_resume(fp)
            resumes.append((os.path.basename(fp), text))
            print(f"Parsed: {os.path.basename(fp)}  ({len(text)} chars)")
        except Exception as e:
            print(f"Skipping {fp}: {e}")
    return resumes
