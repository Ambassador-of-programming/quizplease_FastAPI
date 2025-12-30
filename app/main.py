from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .db.database import Base, engine
from .routers import auth, teams, quizzes, answers, menu, events

# Create tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(teams.router)
app.include_router(quizzes.router)
app.include_router(answers.router)
app.include_router(menu.router)
app.include_router(events.router)


@app.get("/")
def read_root():
    """API health check"""
    return {
        "message": "Welcome to QuizPlease API",
        "status": "online",
        "version": settings.VERSION
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "QuizPlease API"
    }
