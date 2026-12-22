from http import HTTPStatus

# FastAPI is the backend web framework we use to build our REST API.
from fastapi import Depends, FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models
from app.database import Base, engine, get_db
from app.routers import claims, items, users

# Create all database tables defined in `models.py` if they do not exist yet.
Base.metadata.create_all(bind=engine)

# Create the main FastAPI application instance.
# Uvicorn will look for this variable (`app`) to run the server.
# The title, description, and version appear automatically in Swagger UI.
app = FastAPI(
    title="Campus Lost & Found Management System",
    description="A beginner-friendly REST API for reporting lost and found campus items and managing ownership claims.",
    version="0.6.0",
)


# -------------------- Global Exception Handlers (Phase 6) --------------------


def _http_status_phrase(status_code: int) -> str:
    """Return a human-readable HTTP reason phrase such as 'Not Found' or 'Conflict'."""
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return "HTTP Error"


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Format all HTTP errors (400, 403, 404, 405, 409) in a consistent JSON structure."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": _http_status_phrase(exc.status_code),
            "status_code": exc.status_code,
            "detail": exc.detail,
            "path": request.url.path,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Convert Pydantic/FastAPI validation errors into clean, readable field-level messages."""
    formatted_errors = []
    for err in exc.errors():
        location = ".".join(str(part) for part in err.get("loc", []))
        formatted_errors.append(
            {
                "field": location,
                "message": err.get("msg", "Invalid value."),
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "error": "Validation Error",
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "detail": "One or more input fields are invalid.",
            "errors": formatted_errors,
            "path": request.url.path,
        },
    )


@app.exception_handler(IntegrityError)
async def database_integrity_exception_handler(request: Request, exc: IntegrityError):
    """Catch database constraint violations safely without exposing raw SQL errors."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "Database Conflict",
            "status_code": status.HTTP_409_CONFLICT,
            "detail": "Operation conflicts with existing data or references a missing record.",
            "path": request.url.path,
        },
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    """Fallback handler so unexpected bugs return clean JSON instead of a raw crash."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "detail": "An unexpected server error occurred.",
            "path": request.url.path,
        },
    )

# Register modular routers so their endpoints become part of the main API.
app.include_router(users.router)
app.include_router(items.router)
app.include_router(claims.router)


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
