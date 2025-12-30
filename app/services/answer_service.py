from sqlalchemy.orm import Session
from ..models import Answer, Question, QuestionOption
from ..schemas import AnswerCreate
from fastapi import HTTPException, status


class AnswerService:
    """Service for answer operations"""
    
    @staticmethod
    def submit_answer(db: Session, answer: AnswerCreate, user_id: int) -> Answer:
        """Submit an answer to a question"""
        # Get question
        question = db.query(Question).filter(Question.id == answer.question_id).first()
        
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        # Get selected option
        option = db.query(QuestionOption).filter(
            QuestionOption.id == answer.selected_option_id,
            QuestionOption.question_id == answer.question_id
        ).first()
        
        if not option:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Option not found"
            )
        
        # Check if answer is correct
        is_correct = option.is_correct
        
        # Create answer record
        db_answer = Answer(
            question_id=answer.question_id,
            user_id=user_id,
            selected_option_id=answer.selected_option_id,
            is_correct=is_correct
        )
        
        db.add(db_answer)
        db.commit()
        db.refresh(db_answer)
        
        return db_answer
    
    @staticmethod
    def get_user_answers(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        """Get all answers submitted by user"""
        return db.query(Answer).filter(
            Answer.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_quiz_results(db: Session, quiz_id: int):
        """Get results for a quiz"""
        answers = db.query(Answer).join(Question).filter(
            Question.quiz_id == quiz_id
        ).all()
        
        return answers
