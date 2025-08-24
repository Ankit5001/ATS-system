# Compatibility scoring + ATS checks
from dataclasses import dataclass
from typing import List, Dict
from core.llm_utils import call_llm, extract_json_block

@dataclass
class Extraction:
    skills: List[str]
    education: List[str]
    experience_summary: str
    keywords: List[str]

@dataclass
class ScoreReport:
    score: int
    missing_skills: List[str]
    suggestions: List[str]
    keyword_coverage: Dict[str, bool]
    reasoning: str

@dataclass
class ATSReport:
    is_ats_friendly: bool
    issues: List[str]
    warnings: List[str]
    length_words: int

SYSTEM_ANALYST = "You are an expert recruiter. Respond with valid JSON only."

PROMPT_EXTRACT = (
    "Extract skills, education, experience_summary, keywords from RESUME.\n"
    "Return JSON only.\nRESUME:\n{resume}\n"
)

PROMPT_SCORE = (
    "Compare RESUME to JOB DESCRIPTION. Return JSON with:\n"
    "score, missing_skills, suggestions, keyword_coverage, reasoning.\n\n"
    "RESUME:\n{resume}\n\nJD:\n{jd}\n"
)

PROMPT_ATS = (
    "Assess ATS-friendliness of RESUME. Return JSON with:\n"
    "is_ats_friendly, issues, warnings, length_words.\n\nRESUME:\n{resume}\n"
)

def llm_extract(resume_text: str, model="llama3-70b-8192", temperature=0.2) -> Extraction:
    messages = [
        {"role": "system", "content": SYSTEM_ANALYST},
        {"role": "user", "content": PROMPT_EXTRACT.format(resume=resume_text[:6000])},
    ]
    out = call_llm(messages, model=model, temperature=temperature)
    data = extract_json_block(out) or {}
    return Extraction(
        skills=[s for s in data.get("skills", []) if isinstance(s, str)],
        education=[s for s in data.get("education", []) if isinstance(s, str)],
        experience_summary=str(data.get("experience_summary", "")),
        keywords=[s for s in data.get("keywords", []) if isinstance(s, str)],
    )

def llm_score(resume_text: str, jd_text: str, model="llama3-70b-8192", temperature=0.2) -> ScoreReport:
    messages = [
        {"role": "system", "content": SYSTEM_ANALYST},
        {"role": "user", "content": PROMPT_SCORE.format(resume=resume_text[:6000], jd=jd_text[:4000])},
    ]
    out = call_llm(messages, model=model, temperature=temperature)
    data = extract_json_block(out) or {}
    return ScoreReport(
        score=int(data.get("score", 50)),
        missing_skills=[s for s in data.get("missing_skills", []) if isinstance(s, str)],
        suggestions=[s for s in data.get("suggestions", []) if isinstance(s, str)],
        keyword_coverage={k: bool(v) for k, v in data.get("keyword_coverage", {}).items()},
        reasoning=str(data.get("reasoning", "")),
    )

def llm_ats(resume_text: str, model="llama3-70b-8192", temperature=0.2) -> ATSReport:
    messages = [
        {"role": "system", "content": SYSTEM_ANALYST},
        {"role": "user", "content": PROMPT_ATS.format(resume=resume_text[:6000])},
    ]
    out = call_llm(messages, model=model, temperature=temperature)
    data = extract_json_block(out) or {}
    return ATSReport(
        is_ats_friendly=bool(data.get("is_ats_friendly", False)),
        issues=[s for s in data.get("issues", []) if isinstance(s, str)],
        warnings=[s for s in data.get("warnings", []) if isinstance(s, str)],
        length_words=int(data.get("length_words", len(resume_text.split()))),
    )
