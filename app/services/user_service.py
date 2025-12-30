from sqlalchemy.orm import Session
from ..models import User
from ..schemas import UserCreate, UserLogin
from ..core.security import verify_password, get_password_hash
from fastapi import HTTPException, status


class UserService:
    """Service for user operations"""
    
    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        """Create a new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == user.username) | (User.email == user.email)
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this username or email already exists"
            )
        
        # Hash password
        hashed_password = get_password_hash(user.password)
        
        # Create user
        db_user = User(
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            hashed_password=hashed_password
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def verify_credentials(db: Session, login: UserLogin) -> User:
        """Verify user credentials"""
        user = UserService.get_user_by_username(db, login.username)
        
        if not user or not verify_password(login.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is inactive"
            )
        
        return user
    
    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100):
        """Get all users"""
        return db.query(User).offset(skip).limit(limit).all()
