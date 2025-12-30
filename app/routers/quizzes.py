from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..db.database import get_db
from ..schemas import QuizCreate, QuizResponse, QuizWithCreator, QuestionCreate, QuestionResponse
from ..services.quiz_service import QuizService
from .auth import get_current_user_from_token
from ..models import User

router = APIRouter(prefix="/api/quizzes", tags=["quizzes"])


@router.post("/", response_model=QuizResponse)
def create_quiz(
    quiz: QuizCreate,
    team_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Create a new quiz"""
    return QuizService.create_quiz(db, quiz, current_user, team_id)


@router.get("/{quiz_id}", response_model=QuizWithCreator)
def get_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get quiz by ID"""
    quiz = QuizService.get_quiz_by_id(db, quiz_id)
    
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    return quiz


@router.get("/", response_model=list[QuizResponse])
def list_quizzes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get list of all active quizzes"""
    return QuizService.get_all_quizzes(db, skip, limit)


@router.get("/user/my-quizzes", response_model=list[QuizResponse])
def get_my_quizzes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get quizzes created by current user"""
    return QuizService.get_user_quizzes(db, current_user.id, skip, limit)


@router.get("/team/{team_id}", response_model=list[QuizResponse])
def get_team_quizzes(
    team_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get quizzes for a team"""
    return QuizService.get_team_quizzes(db, team_id, skip, limit)


@router.put("/{quiz_id}", response_model=QuizResponse)
def update_quiz(
    quiz_id: int,
    title: str,
    description: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Update quiz"""
    return QuizService.update_quiz(db, quiz_id, title, description)


@router.post("/{quiz_id}/deactivate", response_model=QuizResponse)
def deactivate_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Deactivate quiz"""
    return QuizService.deactivate_quiz(db, quiz_id)


@router.post("/{quiz_id}/questions", response_model=dict)
def add_question_to_quiz(
    quiz_id: int,
    question: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Add question to quiz"""
    result = QuizService.add_question(db, quiz_id, question)
    return {
        "message": "Question added",
        "question": QuestionResponse.model_validate(result)
    }
