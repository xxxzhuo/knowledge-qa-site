from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---- 文档 ----
class DocumentOut(BaseModel):
    id: str
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- 问答 ----
class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []


# ---- 试题生成 ----
class GenerateRequest(BaseModel):
    topic: str = ""
    num_choice: int = 3
    num_short: int = 1


class QuestionOut(BaseModel):
    id: str
    type: str
    question: str
    options: list[str] | None = None
    answer: str | None = None
    explanation: str | None = None

    class Config:
        from_attributes = True


# ---- 考试 ----
class AnswerItem(BaseModel):
    question_id: str
    user_answer: str


class ExamSubmit(BaseModel):
    answers: list[AnswerItem]


class ExamResult(BaseModel):
    id: str
    score: float
    total: float
    detail: list[dict] | None = None
    created_at: datetime

    class Config:
        from_attributes = True
