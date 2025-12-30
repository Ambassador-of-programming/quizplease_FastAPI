from sqlalchemy.orm import Session
from ..models import Team, User
from ..schemas import TeamCreate, TeamUpdate
from fastapi import HTTPException, status


class TeamService:
    """Service for team operations"""
    
    @staticmethod
    def create_team(db: Session, team: TeamCreate, creator: User) -> Team:
        """Create a new team"""
        db_team = Team(
            name=team.name,
            description=team.description
        )
        db_team.users.append(creator)
        
        db.add(db_team)
        db.commit()
        db.refresh(db_team)
        
        return db_team
    
    @staticmethod
    def get_team_by_id(db: Session, team_id: int) -> Team:
        """Get team by ID"""
        return db.query(Team).filter(Team.id == team_id).first()
    
    @staticmethod
    def get_all_teams(db: Session, skip: int = 0, limit: int = 100):
        """Get all teams"""
        return db.query(Team).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_team(db: Session, team_id: int, team_update: TeamUpdate) -> Team:
        """Update team"""
        db_team = TeamService.get_team_by_id(db, team_id)
        
        if not db_team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        
        db_team.name = team_update.name
        db_team.description = team_update.description
        
        db.commit()
        db.refresh(db_team)
        
        return db_team
    
    @staticmethod
    def add_user_to_team(db: Session, team_id: int, user: User) -> Team:
        """Add user to team"""
        db_team = TeamService.get_team_by_id(db, team_id)
        
        if not db_team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        
        if user in db_team.users:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already in this team"
            )
        
        db_team.users.append(user)
        db.commit()
        db.refresh(db_team)
        
        return db_team
    
    @staticmethod
    def remove_user_from_team(db: Session, team_id: int, user: User) -> Team:
        """Remove user from team"""
        db_team = TeamService.get_team_by_id(db, team_id)
        
        if not db_team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        
        if user not in db_team.users:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not in this team"
            )
        
        db_team.users.remove(user)
        db.commit()
        db.refresh(db_team)
        
        return db_team
