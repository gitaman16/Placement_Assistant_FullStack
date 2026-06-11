from fastapi import APIRouter, Depends, HTTPException

from app.ai_client import ask_gemini_json
from app.schemas import QuestionsRequest, RateRequest
from app.security import verify_internal_key

router = APIRouter(dependencies=[Depends(verify_internal_key)])

QUESTIONS_PROMPT = """You are a technical interviewer. Based on this job description:

{jd}

Generate 6 interview questions a candidate should be able to answer.
Mix technical and conceptual questions. Keep each question to 1-2 sentences.

Reply with ONLY valid JSON in exactly this shape:
{{ "questions": ["question 1", "question 2", ...] }}"""

RATE_PROMPT = """You are an interviewer evaluating a candidate's answers for this job:

{jd}

Questions and answers:
{qa}

Rate every answer honestly. Point out anything wrong or weak in the feedback.
An empty answer must get a rating of 0.

Reply with ONLY valid JSON in exactly this shape:
{{
  "ratings": [
    {{ "rating": <number 0-10>, "feedback": "<short, specific feedback>" }}
  ]
}}
The ratings array must have exactly {count} items, in the same order as the questions."""


@router.post("/interview/questions")
async def questions(body: QuestionsRequest):
    prompt = QUESTIONS_PROMPT.format(jd=body.jd_text)
    try:
        result = await ask_gemini_json(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="Question generation failed")

    return {"questions": result.get("questions", [])}


@router.post("/interview/rate")
async def rate(body: RateRequest):
    qa_text = "\n\n".join(
        f"Q{i + 1}: {item.question}\nAnswer: {item.answer or '(no answer given)'}"
        for i, item in enumerate(body.items)
    )
    prompt = RATE_PROMPT.format(jd=body.jd_text, qa=qa_text, count=len(body.items))

    try:
        result = await ask_gemini_json(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="Answer rating failed")

    ratings = result.get("ratings", [])

    # make sure we always return one rating per question
    while len(ratings) < len(body.items):
        ratings.append({"rating": None, "feedback": "Could not rate this answer."})

    return {"ratings": ratings[: len(body.items)]}
