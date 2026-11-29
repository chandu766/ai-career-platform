"""Resume parsing utilities: extract skills, experience, and structured text."""

from __future__ import annotations

import io
import re
from typing import List, Tuple

try:
    import pdfplumber

    _HAS_PDFPLUMBER = True
except Exception:
    _HAS_PDFPLUMBER = False

try:
    from docx import Document

    _HAS_DOCX = True
except Exception:
    _HAS_DOCX = False

from app.core.config import settings


# ============================================================
# SKILL TAXONOMY
# ============================================================

SKILL_TAXONOMY = {
    # Programming
    "python",
    "javascript",
    "typescript",
    "java",
    "kotlin",
    "swift",
    "c++",
    "c#",
    "go",
    "golang",
    "rust",
    "ruby",
    "php",
    "scala",
    "r",
    "matlab",

    # Web
    "react",
    "vue",
    "angular",
    "svelte",
    "next.js",
    "nextjs",
    "nuxt",
    "tailwind",
    "html",
    "css",
    "sass",
    "redux",
    "graphql",
    "rest",
    "rest api",
    "webpack",
    "vite",

    # Backend
    "fastapi",
    "flask",
    "django",
    "express",
    "nestjs",
    "spring",
    "rails",
    "laravel",
    "node.js",
    "nodejs",
    "deno",

    # Databases
    "postgresql",
    "postgres",
    "mysql",
    "mariadb",
    "sqlite",
    "mongodb",
    "redis",
    "elasticsearch",
    "dynamodb",
    "cassandra",
    "snowflake",
    "bigquery",

    # Cloud / DevOps
    "aws",
    "azure",
    "gcp",
    "google cloud",
    "kubernetes",
    "k8s",
    "docker",
    "terraform",
    "ansible",
    "jenkins",
    "github actions",
    "ci/cd",
    "prometheus",
    "grafana",
    "linux",
    "bash",

    # Data / AI / ML
    "numpy",
    "pandas",
    "scikit-learn",
    "sklearn",
    "pytorch",
    "tensorflow",
    "keras",
    "spacy",
    "nlp",
    "machine learning",
    "deep learning",
    "llm",
    "transformers",
    "huggingface",
    "computer vision",
    "data analysis",
    "data analytics",
    "statistics",
    "etl",
    "airflow",
    "spark",
    "kafka",

    # Office / Business
    "microsoft excel",
    "excel",
    "advanced excel",
    "microsoft powerpoint",
    "powerpoint",
    "microsoft word",
    "word",
    "ms office",
    "office 365",
    "power bi",
    "tableau",

    # CRM / Operations
    "crm",
    "in4suite",
    "in4suite crm",
    "mis",
    "mis reporting",
    "kpi",
    "kpi dashboards",
    "report generation",
    "project management",
    "project coordination",
    "operations management",
    "business operations",

    # HR
    "hr",
    "human resources",
    "hr operations",
    "hr management",
    "payroll",
    "hr payroll",
    "recruitment",
    "talent acquisition",

    # Finance / Business
    "p&l",
    "profit and loss",
    "sales",
    "sales reporting",
    "sales kpi",
    "quotation",
    "customer quotations",

    # Legal / Real Estate
    "legal documentation",
    "legal document coordination",
    "land management",
    "land survey",
    "survey management",
    "real estate",
    "compliance",
    "vendor management",
    "mou",
    "e-swathu",
    "khata",
    "khata records",

    # Mobile
    "ios",
    "android",
    "react native",
    "flutter",

    # Methodologies
    "agile",
    "scrum",
    "kanban",
    "microservices",
    "system design",

    # Security
    "oauth",
    "jwt",
    "rbac",
    "penetration testing",
    "cryptography",
}


# ============================================================
# SPACY
# ============================================================

_NLP = None


def _get_nlp():
    """Lazy-load spaCy. Returns None if model is unavailable."""
    global _NLP

    if _NLP is not None:
        return _NLP

    try:
        import spacy

        _NLP = spacy.load(
            settings.spacy_model,
            disable=["parser", "tagger", "lemmatizer"],
        )
    except Exception:
        _NLP = None

    return _NLP


# ============================================================
# TEXT EXTRACTION
# ============================================================

def extract_text(filename: str, mime: str, raw: bytes) -> str:
    """Extract plain text from PDF / DOCX / DOC / TXT bytes."""

    name = filename.lower()

    # PDF
    if mime == "application/pdf" or name.endswith(".pdf"):
        if _HAS_PDFPLUMBER:
            try:
                with pdfplumber.open(io.BytesIO(raw)) as pdf:
                    return "\n".join(
                        (page.extract_text() or "")
                        for page in pdf.pages
                    )
            except Exception:
                return ""

        return ""

    # DOCX / DOC
    if (
        mime
        in (
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword",
        )
        or name.endswith((".docx", ".doc"))
    ):
        if _HAS_DOCX:
            try:
                doc = Document(io.BytesIO(raw))

                parts = []

                # Paragraphs
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        parts.append(paragraph.text)

                # Tables
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            if cell.text.strip():
                                parts.append(cell.text)

                return "\n".join(parts)

            except Exception:
                return ""

        return ""

    # TXT / fallback
    for encoding in ("utf-8", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue

    return raw.decode("utf-8", errors="ignore")


# ============================================================
# SKILL EXTRACTION
# ============================================================

def _skill_pattern(skill: str) -> str:
    """
    Create a regex that safely finds a skill.

    Handles:
    - python
    - c++
    - node.js
    - rest api
    - microsoft excel
    """

    escaped = re.escape(skill.lower())

    # Skills containing special characters need flexible boundaries.
    return rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"


def extract_skills(text: str) -> List[str]:
    """Extract skills from the resume using the skill taxonomy."""

    if not text:
        return []

    text_lower = text.lower()

    found = set()

    for skill in SKILL_TAXONOMY:
        pattern = _skill_pattern(skill)

        if re.search(pattern, text_lower, flags=re.IGNORECASE):
            found.add(skill)

    return sorted(found)


# ============================================================
# EXPERIENCE EXTRACTION
# ============================================================

YEARS_RE = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b",
    re.IGNORECASE,
)


DATE_RANGE_RE = re.compile(
    r"\b"
    r"(19\d{2}|20\d{2})"
    r"\s*"
    r"(?:-|–|—|to)"
    r"\s*"
    r"(19\d{2}|20\d{2}|present|current)"
    r"\b",
    re.IGNORECASE,
)


def extract_experience_years(text: str) -> float:
    """
    Estimate professional experience.

    Supports:
    - 5 years experience
    - 3+ years
    - 2021 - 2024
    - 2022 - Present
    """

    if not text:
        return 0.0

    experience_values = []

    # --------------------------------------------------------
    # 1. Explicit "N years" expressions
    # --------------------------------------------------------

    for match in YEARS_RE.findall(text):
        try:
            experience_values.append(float(match))
        except ValueError:
            pass

    # --------------------------------------------------------
    # 2. Date ranges such as 2022 - Present
    # --------------------------------------------------------

    import datetime

    current_year = datetime.datetime.now().year

    for start_year, end_year in DATE_RANGE_RE.findall(text):

        try:
            start = int(start_year)

            if end_year.lower() in ("present", "current"):
                end = current_year
            else:
                end = int(end_year)

            if end >= start:
                duration = end - start

                # Ignore obviously invalid ranges
                if 0 <= duration <= 50:
                    experience_values.append(float(duration))

        except ValueError:
            continue

    # --------------------------------------------------------
    # 3. Return the largest detected experience
    # --------------------------------------------------------

    if not experience_values:
        return 0.0

    return round(max(experience_values), 1)


# ============================================================
# MAIN PARSER
# ============================================================

def parse_resume(
    filename: str,
    mime: str,
    raw: bytes,
) -> Tuple[str, List[str], float]:
    """
    Full resume parsing:

    Returns:
        text
        skills
        estimated years of experience
    """

    text = extract_text(filename, mime, raw)

    skills = extract_skills(text)

    years = extract_experience_years(text)

    return text, skills, years