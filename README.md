# Campus Lost & Found Management System (REST API)

A beginner-friendly, modular REST API built with **Python**, **FastAPI**, **SQLite**, **SQLAlchemy**, **Pydantic**, and **Uvicorn**.

---

## Why This GitHub Repository Was Created

1. **Primary Goal — Learning Postman & API Testing from Scratch**: My main motivation for building this project is to master **Postman**—starting from sending manual HTTP requests, inspecting responses and status codes, working with query parameters and JSON request bodies, all the way to organizing Collections, Environment Variables, automated test scripts/assertions, and running end-to-end workflows with the Collection Runner.
2. **Solving a Real Campus Problem**: College students frequently lose personal belongings such as ID cards, wallets, laptops, keys, and headphones. This REST API provides a centralized backend to report lost items, register found items, search belongings, and verify ownership claims safely.
3. **Understanding Backend Architecture Step by Step**: Built phase by phase to learn how FastAPI, SQLAlchemy, Pydantic, SQLite, and Uvicorn fit together in a clean modular backend.

---

## Technology Stack

- **Language**: Python
- **Web Framework**: FastAPI
- **ASGI Server**: Uvicorn
- **Database**: SQLite (`lost_and_found.db`)
- **ORM**: SQLAlchemy
- **Data Validation**: Pydantic
- **API Testing & Docs**: Postman & Swagger UI (`/docs`)

---

## Project Structure

```text
smart_campus/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI entry point, root/health routes, global error handlers
│   ├── database.py              # SQLite engine, foreign-key pragma, SessionLocal, get_db()
│   ├── models.py                # SQLAlchemy ORM tables (User, Item, Claim)
│   ├── schemas.py               # Pydantic request & response schemas + input validators
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py             # User endpoints (/users)
│   │   ├── items.py             # Lost & Found item endpoints (/items)
│   │   └── claims.py            # Ownership claim endpoints (/claims)
│   └── services/
│       ├── __init__.py
│       ├── item_service.py      # Business logic & DB queries for items
│       └── claim_service.py     # Business logic & admin approval workflow for claims
├── postman/
│   ├── Campus_Lost_and_Found.postman_collection.json
│   └── Local_Campus_Lost_and_Found.postman_environment.json
├── .gitignore                   # Excludes venv/, __pycache__/, and *.db from Git
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Concepts Studied in This Project

### Phase 1 – Backend Foundations & Project Setup
- **Client–Server Architecture**: How clients (Postman, browser) send **HTTP Requests** and receive **HTTP Responses**.
- **FastAPI vs. Uvicorn**: FastAPI defines routes and validation; Uvicorn runs the server on `127.0.0.1:8000` (`localhost`) and forwards requests to FastAPI.
- **Virtual Environments (`venv`) & `requirements.txt`**: Keeping project dependencies isolated from global Python packages.
- **Decorators & Endpoints**: Using `@app.get("/")` to bind a URL path and HTTP method to a Python function, returning **JSON**.
- **Swagger UI (`/docs`) & OpenAPI (`/openapi.json`)**: Auto-generated interactive API documentation.

### Phase 2 – Relational Databases & ORM
- **Persistence with SQLite**: Storing data on disk (`lost_and_found.db`) so records survive server restarts.
- **SQLAlchemy ORM**: Mapping Python classes (`User`, `Item`, `Claim`) to SQLite tables (`users`, `items`, `claims`).
- **Primary Keys & Foreign Keys**: Unique row identifiers (`id`) and cross-table references (`reported_by_id`, `item_id`, `claimant_id`), enforced with SQLite `PRAGMA foreign_keys=ON`.
- **One-to-Many Relationships**: Linking users to their reported items and submitted claims, and items to their claims.
- **Database Sessions & Dependency Injection**: Using `SessionLocal`, `yield db`, and `Depends(get_db)` to open and safely close database sessions per request.

### Phase 3 – User APIs & Data Validation
- **Pydantic Schemas vs. SQLAlchemy Models**: Separating database table models (`models.py`) from API input/output contracts (`schemas.py`).
- **Request Bodies (`raw` JSON)**: Sending JSON payloads with `POST` requests in Postman (`Content-Type: application/json`).
- **Field Validation & Normalization**: Enforcing required fields, string lengths, valid emails (lowercased automatically), phone lengths, and `Literal` roles (`"student"` / `"admin"`).
- **Modular Routing (`APIRouter`)**: Organizing routes into focused files (`routers/users.py`) registered in `main.py`.

### Phase 4 – Item APIs & Layered Architecture
- **CRUD over HTTP Methods**: `POST` (Create), `GET` (Read), `PUT` (Update), and `DELETE` (Delete).
- **Service Layer Pattern (`app/services/`)**: Separating HTTP routing (`routers/`) from business logic and database queries (`services/`).
- **Path Parameters vs. Query Parameters**: Identifying specific items (`/items/{item_id}`) vs. filtering/searching (`/items/search?name=wallet&location=library`).
- **Case-Insensitive Partial Search**: Using SQLAlchemy `.ilike("%term%")` for flexible searches.
- **Route Ordering**: Registering `/items/search` *before* `/items/{item_id}` so FastAPI doesn't treat `"search"` as an integer ID.

### Phase 5 – Claim Workflow & Business Rules
- **`PATCH` vs. `PUT`**: Using `PATCH` for targeted state transitions (approving/rejecting claims).
- **Verification Gate**: Unverified claims stay `"pending"` and never grant ownership until an **admin** approves them.
- **Role-Based Checks**: Blocking non-admin (`"student"`) users from reviewing claims (`403 Forbidden`).
- **Atomic State Updates**: Approving a claim marks the item `"returned"` (or `"claimed"`) and automatically rejects competing pending claims on the same item.

### Phase 6 – Error Handling & HTTP Status Codes
- **Global Exception Handlers (`@app.exception_handler`)**: Formatting `HTTPException`, `RequestValidationError`, `IntegrityError`, and unexpected errors into one consistent JSON structure (`error`, `status_code`, `detail`, `path`).
- **Edge-Case Guards**: Rejecting `<= 0` path IDs (`Path(..., gt=0)`), blocking explicit `null` values on updates (`model_fields_set`), requiring search filters, and preventing deletion of items with active/approved claims.
- **HTTP Status Codes**:
  - `200 OK` / `201 Created` (success / resource created)
  - `400 Bad Request` (invalid business operation)
  - `403 Forbidden` (insufficient role/permission)
  - `404 Not Found` (missing endpoint or database record)
  - `405 Method Not Allowed` (unsupported HTTP method on an existing route)
  - `409 Conflict` (duplicate email or duplicate pending claim)
  - `422 Unprocessable Content` (input schema/type validation failure)
  - `500 Internal Server Error` (safe fallback for unexpected errors)

### Version Control (Git & GitHub)
- Using `.gitignore` to keep `venv/`, `__pycache__/`, and local `*.db` files out of Git history while committing clean source code.

---

## Postman Concepts Studied & Practiced

### Manual Testing & Postman Basics (Phases 1–7)
- **Requests vs. Responses**: Understanding what a client sends (method, URL, headers, body) vs. what the backend returns (status code, response body, headers, response time, and size).
- **HTTP Methods in Postman**: Selecting `GET`, `POST`, `PUT`, `PATCH`, and `DELETE` from the request method dropdown and knowing when each is used.
- **URL & Path Variables**: Entering local endpoints (`http://127.0.0.1:8000/...`) and using Postman Path Variables (`:user_id`, `:item_id`, `:claim_id`).
- **Query Parameters (`Params` Tab)**: Building filtered search requests (`/items/search?name=wallet&location=library`, `/claims?status=approved`) using key-value rows in Postman's **Params** tab.
- **Request Bodies (`Body` → `raw` → `JSON` vs. `form-data`)**: Sending structured JSON payloads (`application/json`) vs. form/file-upload payloads (`multipart/form-data`).
- **Headers & Authorization**: Understanding automatic `Content-Type` headers, response headers, and `No Auth` vs. `Bearer Token` authentication.
- **Collections & Folders**: Grouping all 15 endpoints cleanly into `01 - System`, `02 - Users`, `03 - Items`, and `04 - Claims`.

### Automated Testing & Collection Runner (Phases 8–9)
- **Collection vs. Environment Variables**: Using `{{base_url}}` and dynamic runtime IDs (`{{student_id}}`, `{{admin_id}}`, `{{lost_item_id}}`, `{{found_item_id}}`, `{{claim_id}}`) in `Local - Campus Lost & Found`.
- **Dynamic Built-In Variables**: Using `{{$timestamp}}` and `{{$randomInt}}` to generate unique emails on repeated test runs.
- **Post-Response Test Scripts (`pm.test`, `pm.expect`)**: Writing automated JavaScript assertions for status codes (`200`, `201`, `400`), JSON fields, array contents, and request chaining (`pm.environment.set(...)`).
- **Collection Runner & Exported Collection**: Running the entire `05 - Automated E2E Suite` end-to-end automatically and packaging importable `.json` Collection + Environment files.

---

## Implemented API Endpoints

| Area | Method & Path | Description |
| --- | --- | --- |
| System | `GET /` | Welcome message and API status |
| System | `GET /health` | Live SQLite connection check and table row counts |
| Users | `POST /users` | Register a student or admin user |
| Users | `GET /users` | List all registered users |
| Users | `GET /users/{user_id}` | Get one user by ID |
| Items | `POST /items/lost` | Report a lost item |
| Items | `POST /items/found` | Report a found item |
| Items | `GET /items` | List all items (optional `?report_type=` / `?status=`) |
| Items | `GET /items/search` | Search items by `category`, `name`, and/or `location` |
| Items | `GET /items/{item_id}` | Get one item by ID |
| Items | `PUT /items/{item_id}` | Update an item's details or status |
| Items | `DELETE /items/{item_id}` | Delete an item (blocked if it has pending/approved claims) |
| Claims | `POST /claims` | Submit an ownership claim for a found item (`pending`) |
| Claims | `GET /claims` | List claims (optional `?status=`, `?item_id=`, `?claimant_id=`) |
| Claims | `PATCH /claims/{claim_id}` | Admin approval/rejection of a claim |

---

## How to Setup and Run (Windows PowerShell)

1. Create and activate the virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Start the FastAPI server with Uvicorn:
   ```powershell
   uvicorn app.main:app --reload
   ```
4. Test the API:
   - Root endpoint: `http://127.0.0.1:8000/`
   - Health check: `http://127.0.0.1:8000/health`
   - Swagger UI docs: `http://127.0.0.1:8000/docs`

To stop the server, press `Ctrl + C` in the terminal.

---

## How to Import & Run the Postman Collection

1. Open **Postman** and click **Import** (top-left).
2. Drag and drop (or select) both files from `postman/`:
   - `postman/Campus_Lost_and_Found.postman_collection.json`
   - `postman/Local_Campus_Lost_and_Found.postman_environment.json`
3. In the top-right **Environment** dropdown, select **`Local - Campus Lost & Found`**.
4. Make sure the FastAPI server is running (`uvicorn app.main:app --reload`).
5. Hover over **`05 - Automated E2E Suite`** → **`...`** → **`Run folder`** → click **Run Campus Lost & Found API** to execute the full automated test suite!

---

## Progress Tracker

- [x] **Phase 1** – Project Setup
- [x] **Phase 2** – Database (SQLite & SQLAlchemy)
- [x] **Phase 3** – User APIs
- [x] **Phase 4** – Item APIs
- [x] **Phase 5** – Claim APIs
- [x] **Phase 6** – Error Handling
- [x] **Phase 7** – Postman Manual Testing & Collections
- [x] **Phase 8** – Automated Testing (Postman Scripts, Assertions & Collection Runner)
- [x] **Phase 9** – Final End-to-End Verification & Postman Collection Export
