from pydantic import BaseModel
from typing import Optional, List

class AskRequest(BaseModel):
    question: str

class AnswerRequest(BaseModel):
    session_id: str
    student_answer: str

class ReviewRequest(BaseModel):
    session_id: str
    reviewer_id: str
    override: bool = False
    human_score: Optional[int] = None
    human_feedback: Optional[str] = None

class AskResponse(BaseModel):
    session_id: str
    question: str
    ai_answer: str
    sources: List[str]

class AnswerResponse(BaseModel):
    session_id: str
    student_answer: str
    ai_score: int
    ai_grade: str
    ai_feedback: str
    strengths: List[str]
    improvements: List[str]
    status: str

class ReviewResponse(BaseModel):
    session_id: str
    question: str
    ai_answer: str
    student_answer: str
    ai_score: int
    ai_feedback: str
    final_score: int
    final_grade: str
    final_feedback: str
    decision: str
    reviewed_by: str
    sources: List[str]
