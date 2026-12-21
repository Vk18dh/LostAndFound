from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 1. Database location:
# "sqlite:///./lost_and_found.db" creates a local file named `lost_and_found.db`
# in the root folder of our project.
SQLALCHEMY_DATABASE_URL = "sqlite:///./lost_and_found.db"

# 2. Database Engine:
# The engine manages the actual connection to the SQLite database file.
# `check_same_thread=False` is required for SQLite in FastAPI because FastAPI
# may handle different requests on different threads.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)


# Enable Foreign Key enforcement in SQLite on every connection.
# Without this, SQLite ignores foreign key errors by default.
@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# 3. Session Factory:
# Each database operation (read, insert, update, delete) happens inside a "Session".
# `SessionLocal` is a factory that creates a fresh session for each API request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# 4. Base Class for Models:
# Every database table class we create in `models.py` will inherit from `Base`.
class Base(DeclarativeBase):
    pass


# 5. FastAPI Dependency:
# Provides a database session to an API endpoint and guarantees it gets closed
# after the request finishes (even if an error occurs).
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
