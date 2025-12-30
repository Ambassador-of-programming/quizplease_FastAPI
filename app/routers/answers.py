from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.database import get_db
from ..schemas import AnswerCreate, AnswerResponse
from ..services.answer_service import AnswerService
from .auth import get_current_user_from_token
from ..models import User

router = APIRouter(prefix="/api/answers", tags=["answers"])


@router.post("/submit", response_model=AnswerResponse)
def submit_answer(
    answer: AnswerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Submit an answer to a quiz question"""
    return AnswerService.submit_answer(db, answer, current_user.id)


@router.get("/my-answers", response_model=list[AnswerResponse])
def get_my_answers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get all answers submitted by current user"""
    return AnswerService.get_user_answers(db, current_user.id, skip, limit)


@router.get("/quiz/{quiz_id}/results", response_model=list[AnswerResponse])
def get_quiz_results(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get results for a quiz"""
    return AnswerService.get_quiz_results(db, quiz_id)
