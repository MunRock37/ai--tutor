from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
import uuid
import json
from db.session import get_session
from db.models import TutorSession, EvaluationRecord, HILDecision
from api.schemas import (
    AskRequest, AskResponse,
    AnswerRequest, AnswerResponse,
    ReviewRequest, ReviewResponse
)
from agents.orchestrator import run_ask_flow, run_answer_flow

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest, db: Session = Depends(get_session)):
    session_id = str(uuid.uuid4())
    
    try:
        result = run_ask_flow(session_id, request.question)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    db_session = TutorSession(
        session_id=session_id,
        question=request.question,
        ai_answer=result["ai_answer"],
        sources=json.dumps(result["sources"])
    )
    db.add(db_session)
    db.commit()
    
    return AskResponse(
        session_id=session_id,
        question=request.question,
        ai_answer=result["ai_answer"],
        sources=result["sources"]
    )

@router.post("/answer", response_model=AnswerResponse)
async def answer(request: AnswerRequest, db: Session = Depends(get_session)):
    tutor_session = db.query(TutorSession).filter(TutorSession.session_id == request.session_id).first()
    if not tutor_session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    try:
        evaluation = run_answer_flow(
            request.session_id, tutor_session.question, tutor_session.ai_answer, request.student_answer
        )
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Evaluation failed: {str(e)}")
        
    db_eval = EvaluationRecord(
        session_id=request.session_id,
        student_answer=request.student_answer,
        ai_score=evaluation["score"],
        ai_feedback=evaluation["feedback"]
    )
    db.add(db_eval)
    db.commit()
    
    return AnswerResponse(
        session_id=request.session_id,
        student_answer=request.student_answer,
        ai_score=evaluation["score"],
        ai_grade=evaluation.get("grade", ""),
        ai_feedback=evaluation["feedback"],
        strengths=evaluation.get("strengths", []),
        improvements=evaluation.get("improvements", []),
        status="awaiting_review"
    )

@router.post("/review", response_model=ReviewResponse)
async def review(request: ReviewRequest, db: Session = Depends(get_session)):
    tutor_session = db.query(TutorSession).filter(TutorSession.session_id == request.session_id).first()
    eval_record = db.query(EvaluationRecord).filter(EvaluationRecord.session_id == request.session_id).order_by(EvaluationRecord.id.desc()).first()
    
    if not tutor_session or not eval_record:
        raise HTTPException(status_code=404, detail="Session or Evaluation not found")
        
    if request.override:
        if request.human_score is None or request.human_feedback is None:
            raise HTTPException(status_code=422, detail="human_score and human_feedback required for override")
        final_score = request.human_score
        final_feedback = request.human_feedback
        decision = "overridden"
        human_score = request.human_score
        human_feedback = request.human_feedback
    else:
        final_score = eval_record.ai_score
        final_feedback = eval_record.ai_feedback
        decision = "accepted"
        human_score = None
        human_feedback = None
        
    if final_score >= 90: final_grade = "A"
    elif final_score >= 75: final_grade = "B"
    elif final_score >= 60: final_grade = "C"
    elif final_score >= 40: final_grade = "D"
    else: final_grade = "F"
        
    db_hil = HILDecision(
        session_id=request.session_id,
        original_ai_score=eval_record.ai_score,
        original_ai_feedback=eval_record.ai_feedback,
        human_score=human_score,
        human_feedback=human_feedback,
        final_score=final_score,
        final_feedback=final_feedback,
        reviewed_by=request.reviewer_id,
        decision=decision
    )
    db.add(db_hil)
    db.commit()
    
    return ReviewResponse(
        session_id=request.session_id,
        question=tutor_session.question,
        ai_answer=tutor_session.ai_answer,
        student_answer=eval_record.student_answer,
        ai_score=eval_record.ai_score,
        ai_feedback=eval_record.ai_feedback,
        final_score=final_score,
        final_grade=final_grade,
        final_feedback=final_feedback,
        decision=decision,
        reviewed_by=request.reviewer_id,
        sources=json.loads(tutor_session.sources)
    )
