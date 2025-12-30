from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


# User schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserWithTeams(UserResponse):
    teams: List['TeamResponse'] = []


# Team schemas
class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None


class TeamCreate(TeamBase):
    pass


class TeamUpdate(TeamBase):
    pass


class TeamEventSignup(BaseModel):
    """Schema for team registration on an event"""
    name: str
    description: Optional[str] = None
    captain_name: Optional[str] = None
    captain_email: Optional[str] = None
    captain_phone: Optional[str] = None
    team_size: Optional[int] = None
    source: Optional[str] = None
    first_time: bool = True
    pay_at_event: bool = False


class TeamResponse(TeamBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class TeamWithUsers(TeamResponse):
    users: List[UserResponse] = []


# Quiz schemas
class QuestionOptionBase(BaseModel):
    option_text: str = Field(..., example="Париж")
    is_correct: bool = Field(default=False, example=True)


class QuestionOptionCreate(QuestionOptionBase):
    pass


class QuestionOptionResponse(QuestionOptionBase):
    id: int
    question_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class QuestionBase(BaseModel):
    question_text: str = Field(..., example="Столица Франции?")


class QuestionCreate(QuestionBase):
    options: List[QuestionOptionCreate] = Field(
        default=[],
        description="Варианты ответов на вопрос"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "question_text": "Столица Франции?",
                "options": [
                    {"option_text": "Лондон", "is_correct": False},
                    {"option_text": "Париж", "is_correct": True},
                    {"option_text": "Берлин", "is_correct": False},
                    {"option_text": "Мадрид", "is_correct": False}
                ]
            }
        }


class QuestionResponse(QuestionBase):
    id: int
    quiz_id: int
    created_at: datetime
    options: List[QuestionOptionResponse] = Field(
        default=[],
        example=[
            {"id": 1, "question_id": 1, "option_text": "Лондон", "is_correct": False, "created_at": "2025-12-24T10:00:00"},
            {"id": 2, "question_id": 1, "option_text": "Париж", "is_correct": True, "created_at": "2025-12-24T10:00:00"},
            {"id": 3, "question_id": 1, "option_text": "Берлин", "is_correct": False, "created_at": "2025-12-24T10:00:00"},
            {"id": 4, "question_id": 1, "option_text": "Мадрид", "is_correct": False, "created_at": "2025-12-24T10:00:00"}
        ]
    )
    
    class Config:
        from_attributes = True


class QuizBase(BaseModel):
    title: str = Field(..., example="Разминка по географии")
    description: Optional[str] = Field(None, example="Вопросы о столицах мира")


class QuizCreate(QuizBase):
    questions: List[QuestionCreate] = Field(default=[])


class QuizResponse(QuizBase):
    id: int
    creator_id: int
    team_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    questions: List[QuestionResponse] = []
    
    class Config:
        from_attributes = True


class QuizWithCreator(QuizResponse):
    creator: UserResponse


# Answer schemas
class AnswerCreate(BaseModel):
    question_id: int = Field(..., example=1)
    selected_option_id: int = Field(..., example=2)


class AnswerResponse(BaseModel):
    id: int
    question_id: int
    user_id: int
    selected_option_id: int
    is_correct: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class TokenData(BaseModel):
    username: Optional[str] = None


# Event schemas
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    location: str
    start_time: datetime
    end_time: Optional[datetime] = None
    cost: float = 0.0
    max_teams: Optional[int] = None


class EventCreate(EventBase):
    pass


class EventUpdate(EventBase):
    pass


class EventResponse(EventBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class EventWithTeams(EventResponse):
    teams: List['TeamResponse'] = []
