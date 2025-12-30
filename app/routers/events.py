from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from ..db.database import get_db
from ..schemas import EventCreate, EventResponse, EventWithTeams, TeamEventSignup
from ..models import Event, Team, User
from .auth import get_current_user_from_token

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("/", response_model=EventResponse)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Create a new event/quiz game"""
    db_event = Event(
        title=event.title,
        description=event.description,
        location=event.location,
        start_time=event.start_time,
        end_time=event.end_time,
        cost=event.cost,
        max_teams=event.max_teams,
        is_active=True
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


@router.get("/{event_id}", response_model=EventWithTeams)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get event by ID"""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    return event


@router.get("/", response_model=list[EventResponse])
def list_events(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get list of all active events"""
    events = db.query(Event).filter(Event.is_active == True).offset(skip).limit(limit).all()
    return events


@router.get("/upcoming/all", response_model=list[EventResponse])
def get_upcoming_events(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get upcoming events (after now)"""
    now = datetime.utcnow()
    events = db.query(Event).filter(
        Event.is_active == True,
        Event.start_time >= now
    ).offset(skip).limit(limit).all()
    return events


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_update: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Update event"""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    event.title = event_update.title
    event.description = event_update.description
    event.location = event_update.location
    event.start_time = event_update.start_time
    event.end_time = event_update.end_time
    event.cost = event_update.cost
    event.max_teams = event_update.max_teams
    
    db.commit()
    db.refresh(event)
    return event


@router.post("/{event_id}/deactivate", response_model=EventResponse)
def deactivate_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Deactivate event"""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    event.is_active = False
    db.commit()
    db.refresh(event)
    return event


@router.post("/{event_id}/signup", response_model=dict)
def signup_team_to_event(
    event_id: int,
    team_data: TeamEventSignup,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Register team for an event"""
    print(f"\n[DEBUG signup] === Starting signup for event {event_id} ===")
    print(f"[DEBUG signup] Raw team_data: {team_data}")
    print(f"[DEBUG signup] team_data.name: {team_data.name!r}")
    print(f"[DEBUG signup] team_data.captain_name: {team_data.captain_name!r}")
    print(f"[DEBUG signup] team_data.captain_email: {team_data.captain_email!r}")
    print(f"[DEBUG signup] team_data.captain_phone: {team_data.captain_phone!r}")
    print(f"[DEBUG signup] team_data.team_size: {team_data.team_size!r}")
    print(f"[DEBUG signup] team_data.source: {team_data.source!r}")
    print(f"[DEBUG signup] team_data.first_time: {team_data.first_time!r}")
    print(f"[DEBUG signup] team_data.pay_at_event: {team_data.pay_at_event!r}")
    
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    if not event.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event is not active"
        )
    
    # Check if max teams limit reached
    if event.max_teams:
        current_teams = len(event.teams)
        if current_teams >= event.max_teams:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Event is full"
            )
    
    # Create new team
    print(f"[DEBUG signup] Team data received: {team_data}")
    print(f"[DEBUG signup] captain_name={team_data.captain_name}, captain_email={team_data.captain_email}, captain_phone={team_data.captain_phone}")
    
    db_team = Team(
        name=team_data.name,
        description=team_data.description or "",
        captain_name=team_data.captain_name,
        captain_email=team_data.captain_email,
        captain_phone=team_data.captain_phone,
        team_size=team_data.team_size,
        source=team_data.source,
        first_time=team_data.first_time,
        pay_at_event=team_data.pay_at_event,
    )
    print(f"[DEBUG signup] Team object created: name={db_team.name}, captain_name={db_team.captain_name}, captain_email={db_team.captain_email}")
    
    db.add(db_team)
    db.flush()
    
    # Add team to event
    event.teams.append(db_team)
    db.commit()
    
    # Verify data was saved
    db.refresh(db_team)
    print(f"[DEBUG signup] After commit - team_id={db_team.id}, captain_name={db_team.captain_name}, captain_email={db_team.captain_email}, captain_phone={db_team.captain_phone}")
    
    return {
        "message": "Team registered for event successfully",
        "team_id": db_team.id,
        "event_id": event_id
    }


@router.get("/{event_id}/teams", response_model=list[dict])
def get_event_teams(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    """Get teams registered for an event"""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    teams = event.teams
    return [
        {
            "id": team.id,
            "name": team.name,
            "captain_name": team.captain_name,
            "team_size": team.team_size
        }
        for team in teams
    ]
