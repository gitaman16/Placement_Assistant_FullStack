from fastapi import APIRouter, Depends, HTTPException

from app.ai_client import ask_gemini
from app.schemas import RoadmapRequest
from app.security import verify_internal_key

router = APIRouter(dependencies=[Depends(verify_internal_key)])

ROADMAP_PROMPT = """You are a friendly career mentor for college students.
A student is preparing for this job:

{jd}

Their resume:
{resume}

Skills they are missing: {missing}

Write a practical, week-by-week learning roadmap (4-6 weeks) to cover the
missing skills. Keep it short, motivating and specific (topics, free
resources, small projects). Use plain text with simple headings and bullet
points, no markdown tables."""


@router.post("/roadmap")
async def roadmap(body: RoadmapRequest):
    prompt = ROADMAP_PROMPT.format(
        jd=body.jd_text,
        resume=body.resume_text,
        missing=", ".join(body.missing_skills) or "none listed",
    )
    try:
        text = await ask_gemini(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="Roadmap generation failed")

    return {"roadmap": text.strip()}
