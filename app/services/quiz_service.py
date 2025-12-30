from sqlalchemy.orm import Session
from ..models import Quiz, Question, QuestionOption, User
from ..schemas import QuizCreate, QuestionCreate
from fastapi import HTTPException, status


class QuizService:
    """Service for quiz operations"""
    
    @staticmethod
    def create_quiz(db: Session, quiz: QuizCreate, creator: User, team_id: int = None) -> Quiz:
        """Create a new quiz"""
        db_quiz = Quiz(
            title=quiz.title,
            description=quiz.description,
            creator_id=creator.id,
            team_id=team_id
        )
        
        db.add(db_quiz)
        db.flush()
        
        # Add questions
        for question in quiz.questions:
            db_question = Question(
                quiz_id=db_quiz.id,
                question_text=question.question_text
            )
            db.add(db_question)
            db.flush()
            
            # Add options for this question
            for option in question.options:
                db_option = QuestionOption(
                    question_id=db_question.id,
                    option_text=option.option_text,
                    is_correct=option.is_correct
                )
                db.add(db_option)
        
        db.commit()
        db.refresh(db_quiz)
        
        return db_quiz
    
    @staticmethod
    def get_quiz_by_id(db: Session, quiz_id: int) -> Quiz:
        """Get quiz by ID"""
        return db.query(Quiz).filter(Quiz.id == quiz_id).first()
    
    @staticmethod
    def get_all_quizzes(db: Session, skip: int = 0, limit: int = 100):
        """Get all active quizzes"""
        return db.query(Quiz).filter(Quiz.is_active == True).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_user_quizzes(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        """Get quizzes created by user"""
        return db.query(Quiz).filter(
            Quiz.creator_id == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_team_quizzes(db: Session, team_id: int, skip: int = 0, limit: int = 100):
        """Get quizzes for a team"""
        return db.query(Quiz).filter(
            Quiz.team_id == team_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_quiz(db: Session, quiz_id: int, title: str, description: str) -> Quiz:
        """Update quiz"""
        db_quiz = QuizService.get_quiz_by_id(db, quiz_id)
        
        if not db_quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )
        
        db_quiz.title = title
        db_quiz.description = description
        
        db.commit()
        db.refresh(db_quiz)
        
        return db_quiz
    
    @staticmethod
    def deactivate_quiz(db: Session, quiz_id: int) -> Quiz:
        """Deactivate quiz"""
        db_quiz = QuizService.get_quiz_by_id(db, quiz_id)
        
        if not db_quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )
        
        db_quiz.is_active = False
        db.commit()
        db.refresh(db_quiz)
        
        return db_quiz
    
    @staticmethod
    def add_question(db: Session, quiz_id: int, question: QuestionCreate) -> Question:
        """Add question to quiz with options"""
        db_quiz = QuizService.get_quiz_by_id(db, quiz_id)
        
        if not db_quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )
        
        db_question = Question(
            quiz_id=quiz_id,
            question_text=question.question_text
        )
        
        db.add(db_question)
        db.flush()
        
        # Add options for this question
        for option in question.options:
            db_option = QuestionOption(
                question_id=db_question.id,
                option_text=option.option_text,
                is_correct=option.is_correct
            )
            db.add(db_option)
        
        db.commit()
        db.refresh(db_question)
        
        return db_question
