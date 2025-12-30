from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..db.database import get_db
from ..schemas import TeamCreate, TeamUpdate, TeamResponse, TeamWithUsers
from ..services.team_service import TeamService
from .auth import get_current_user_from_token
from ..models import User

router = APIRouter(prefix="/api/teams", tags=["teams"])


@router.post("/", response_model=TeamResponse)
def create_team(
    team: TeamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Create a new team"""
    return TeamService.create_team(db, team, current_user)


@router.get("/{team_id}", response_model=TeamWithUsers)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get team by ID"""
    team = TeamService.get_team_by_id(db, team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return team


@router.get("/", response_model=list[TeamResponse])
def list_teams(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get list of all teams"""
    return TeamService.get_all_teams(db, skip, limit)


@router.put("/{team_id}", response_model=TeamResponse)
def update_team(
    team_id: int,
    team: TeamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Update team"""
    return TeamService.update_team(db, team_id, team)


@router.post("/{team_id}/join", response_model=TeamWithUsers)
def join_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Join a team"""
    return TeamService.add_user_to_team(db, team_id, current_user)


@router.post("/{team_id}/leave", response_model=TeamWithUsers)
def leave_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Leave a team"""
    return TeamService.remove_user_from_team(db, team_id, current_user)
