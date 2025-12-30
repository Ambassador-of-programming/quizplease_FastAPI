from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import Optional
from ..db.database import get_db
from .auth import get_current_user_from_token
from ..models import User
from ..services.quiz_service import QuizService

router = APIRouter(prefix="/api/menu", tags=["menu"])


@router.get("/main")
def main_menu(db: Session = Depends(get_db)):
    """
    Main menu endpoint - shows different options based on authentication status
    """
    # Not authenticated - return login/register options
    return {
        "status": "not_authenticated",
        "message": "Пожалуйста, войдите или зарегистрируйтесь",
        "options": [
            {
                "id": "login",
                "label": "Войти",
                "action": "/api/auth/login"
            },
            {
                "id": "register",
                "label": "Зарегистрироваться",
                "action": "/api/auth/register"
            }
        ]
    }


@router.get("/status")
def menu_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get user status and available menu options"""
    my_quizzes = QuizService.get_user_quizzes(db, current_user.id)
    user_teams = current_user.teams
    
    return {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "full_name": current_user.full_name
        },
        "stats": {
            "quizzes_created": len(my_quizzes),
            "teams_count": len(user_teams),
            "recent_quizzes": len(QuizService.get_all_quizzes(db, limit=5))
        }
    }
