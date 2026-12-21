# FastAPI is the backend web framework we use to build our REST API.
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.routers import items, users

# Create all database tables defined in `models.py` if they do not exist yet.
Base.metadata.create_all(bind=engine)

# Create the main FastAPI application instance.
# Uvicorn will look for this variable (`app`) to run the server.
# The title, description, and version appear automatically in Swagger UI.
app = FastAPI(
    title="Campus Lost & Found Management System",
    description="A beginner-friendly REST API for reporting lost and found campus items and managing ownership claims.",
    version="0.4.0",
)

# Register modular routers so their endpoints become part of the main API.
app.include_router(users.router)
app.include_router(items.router)


# A decorator (`@app.get("/")`) tells FastAPI:
# "When someone sends an HTTP GET request to the root URL '/', run the function below."
@app.get("/")
def read_root():
    """
    Root endpoint (health check / welcome route).
    Returns a simple JSON message confirming that the backend server is running.
    """
    return {
        "message": "Welcome to the Campus Lost & Found Management System API",
        "status": "running",
        "docs_url": "/docs",
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """
    Database health-check endpoint.
    Verifies SQLite connectivity and returns the current number of rows in each table.
    """
    db.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "database": "connected",
        "tables": {
            "users": db.query(models.User).count(),
            "items": db.query(models.Item).count(),
            "claims": db.query(models.Claim).count(),
        },
    }
