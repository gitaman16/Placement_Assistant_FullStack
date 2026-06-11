from fastapi import APIRouter, Depends, HTTPException

from app.ai_client import ask_gemini_json
from app.schemas import AnalyzeRequest
from app.security import verify_internal_key

router = APIRouter(dependencies=[Depends(verify_internal_key)])

ANALYZE_PROMPT = """You are an ATS (Applicant Tracking System) expert.
Compare the resume and the job description below.

Resume:
{resume}

Job description:
{jd}

Reply with ONLY valid JSON in exactly this shape:
{{
  "ats_score": <number 0-100>,
  "required_skills": ["skill", ...],
  "matching_skills": ["skill", ...],
  "missing_skills": ["skill", ...]
}}

Rules:
- required_skills: skills the job description asks for
- matching_skills: required skills the resume already shows
- missing_skills: required skills the resume does NOT show
- ats_score: overall match of the resume against the job description"""


@router.post("/analyze")
async def analyze(body: AnalyzeRequest):
    prompt = ANALYZE_PROMPT.format(resume=body.resume_text, jd=body.jd_text)
    try:
        result = await ask_gemini_json(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="AI analysis failed")

    return {
        "ats_score": result.get("ats_score", 0),
        "required_skills": result.get("required_skills", []),
        "matching_skills": result.get("matching_skills", []),
        "missing_skills": result.get("missing_skills", []),
    }
