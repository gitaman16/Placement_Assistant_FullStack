from fastapi import APIRouter, Depends, HTTPException

from app.ai_client import ask_gemini
from app.schemas import ChatRequest
from app.security import verify_internal_key

router = APIRouter(dependencies=[Depends(verify_internal_key)])

CHAT_PROMPT = """You are a helpful placement assistant chatbot.
Answer the user's question using ONLY the resume and job description below
as your knowledge. If the question is unrelated to them, politely say you
can only help with this resume and job description.
Keep answers short and friendly.

Resume:
{resume}

Job description:
{jd}

Recent conversation:
{conversation}

User question: {message}

Answer:"""


@router.post("/chat")
async def chat(body: ChatRequest):
    conversation = "\n".join(
        f"{'User' if m.role == 'user' else 'Assistant'}: {m.content}"
        for m in body.recent_messages
    ) or "(no previous messages)"

    prompt = CHAT_PROMPT.format(
        resume=body.resume_text,
        jd=body.jd_text,
        conversation=conversation,
        message=body.message,
    )

    try:
        reply = await ask_gemini(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="Chat reply failed")

    return {"reply": reply.strip()}
