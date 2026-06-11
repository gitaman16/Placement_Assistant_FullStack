from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI

from app.routers import analyze, roadmap, interview, chat

# This service is internal only. Always run it bound to 127.0.0.1:
#   uvicorn main:app --host 127.0.0.1 --port 8000
app = FastAPI(title="Placement Assistant AI Service")

app.include_router(analyze.router)
app.include_router(roadmap.router)
app.include_router(interview.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}
