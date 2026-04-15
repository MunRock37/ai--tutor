from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime, timezone

def utcnow():
    return datetime.now(timezone.utc)

class TutorSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True, unique=True)
    question: str
    ai_answer: str
    sources: str  # JSON-serialised list of source doc names
    created_at: datetime = Field(default_factory=utcnow)

class EvaluationRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True, foreign_key="tutorsession.session_id")
    student_answer: str
    ai_score: int
    ai_feedback: str
    created_at: datetime = Field(default_factory=utcnow)

class HILDecision(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True, foreign_key="evaluationrecord.session_id")
    original_ai_score: int
    original_ai_feedback: str
    human_score: Optional[int] = None
    human_feedback: Optional[str] = None
    final_score: int
    final_feedback: str
    reviewed_by: str
    decision: str  # "accepted" | "overridden"
    reviewed_at: datetime = Field(default_factory=utcnow)
