from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    resume_text: str
    jd_text: str


class RoadmapRequest(BaseModel):
    resume_text: str
    jd_text: str
    missing_skills: list[str]


class QuestionsRequest(BaseModel):
    jd_text: str


class AnswerItem(BaseModel):
    question: str
    answer: str


class RateRequest(BaseModel):
    jd_text: str
    items: list[AnswerItem]


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    resume_text: str
    jd_text: str
    recent_messages: list[ChatMessage]
    message: str
