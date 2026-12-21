# Campus Lost & Found Management System (REST API)

A beginner-friendly REST API built with **Python**, **FastAPI**, **SQLite**, **SQLAlchemy**, **Pydantic**, and **Uvicorn**.

## Current Status
**Phase 2 – Database**
- Configured SQLite (`lost_and_found.db`) and SQLAlchemy (`app/database.py`)
- Created ORM models (`User`, `Item`, `Claim`) with primary keys, foreign keys, and relationships (`app/models.py`)
- Auto-created database tables on startup and added `GET /health` database check

## How to Run the Server (Windows PowerShell)

1. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
2. Start the FastAPI server with Uvicorn:
   ```powershell
   uvicorn app.main:app --reload
   ```
3. Open in your browser or test with Postman:
   - Root endpoint: `http://127.0.0.1:8000/`
   - Swagger UI docs: `http://127.0.0.1:8000/docs`

To stop the server, press `Ctrl + C` in the terminal.
