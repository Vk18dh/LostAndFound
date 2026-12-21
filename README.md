# Campus Lost & Found Management System (REST API)

A beginner-friendly REST API built with **Python**, **FastAPI**, **SQLite**, **SQLAlchemy**, **Pydantic**, and **Uvicorn**.

## Current Status
**Phase 4 – Item APIs**
- Added Item schemas (`ItemCreate`, `ItemUpdate`, `ItemResponse`) in `app/schemas.py`
- Implemented Item business logic in `app/services/item_service.py`
- Added Item router (`app/routers/items.py`) with `POST /items/lost`, `POST /items/found`, `GET /items`, `GET /items/search`, `GET /items/{item_id}`, `PUT /items/{item_id}`, and `DELETE /items/{item_id}`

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
