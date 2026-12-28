<div align="center">

# ✅ Task Manager

### Full-Stack Task & Productivity Manager

**Organize your tasks, set priorities, and track deadlines — with a clean, responsive interface.**

<br>

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

</div>

---

## 📌 Overview

**Task Manager** is a full-stack task management application that runs with **zero external dependencies**. It pairs a lightweight Python HTTP server with a vanilla JavaScript frontend and a SQLite database stored locally on your machine.

You can create, update, complete, search, and filter tasks in real time — no framework, no build step, and no npm install required. The backend serves both the API and the frontend from the same process, making it simple to run and easy to learn.

---

## ✨ Features

| Feature | Description |
|---|---|
| ✅ **Task CRUD** | Create, view, update, and delete tasks with full edit support |
| 🔄 **Mark Complete / Pending** | Toggle task status with a single click |
| 🔴🟡🟢 **Priority Levels** | High, Medium, and Low priority with color-coded badges |
| 📅 **Due Dates** | Set and track deadlines, with **overdue** highlighting and a dedicated Overdue filter |
| 🔍 **Search** | Instant search across task titles and descriptions |
| 📋 **Filters** | All, Pending, Completed, and Overdue views |
| 📊 **Live Stats** | Total, completed, and pending counts displayed in the header |
| 🌙 **Dark Mode** | Toggle between light and dark themes (preference saved in `localStorage`) |
| ✏️ **Edit Modal** | Quick inline editing dialog for any task |
| 📱 **Responsive UI** | Works on desktop, tablet, and mobile |
| 🧪 **Test Suite** | `test_server.py` verifies all API endpoints end to end |

---

## 🛠️ Tech Stack

```
Backend       Python 3.9+ · built-in http.server · sqlite3 (standard library)
Frontend      HTML · CSS · JavaScript (ES6+)
Database      SQLite (local .db file)
No dependencies        ✅ No npm install, no build step
Dev Tools     VS Code · pip · Git
```

> Note: `requirements.txt` includes Flask/Flask-SQLAlchemy/Flask-CORS/Gunicorn, but the current app does **not** use them — it runs on the Python standard library alone.

---

## 📂 Project Structure

```
Task Manager/
├── app.py                     # HTTP server, routes, and task CRUD logic
├── test_server.py             # End-to-end API test suite (runs on port 5001)
├── requirements.txt           # Python dependencies (see note above)
├── run.bat                    # Windows quick-start script
├── README.md                  # This file
├── package.json               # Optional npm scripts (start / backend / test)
├── database/
│   └── tasks.db               # SQLite database (auto-created on first run)
└── frontend/
    ├── index.html             # Main page (form, search, filters, task list)
    ├── app.js                 # API calls, rendering, edit modal, dark mode
    └── styles.css             # Styling, themes, and responsive layout
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9 or later** (standard library only)
- **Git** (optional, for version control)

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/Task-Manager.git
cd Task-Manager
```

> The application lives in the `task-manager/` folder:

```bash
cd task-manager
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Alternative:** No installation is required — the app runs with Python's standard library. You can skip this step entirely.

### 3. Run the Application

```bash
python app.py
```

Or on Windows, double-click / run:

```bat
run.bat
```

> The server starts on **`http://localhost:5000`**. Open that URL in your browser.
> The SQLite database is created automatically in `database/` on first run.

---

## 📄 How It Works

```
Browser (HTML/CSS/JS + fetch API)
        │
        ▼
  Python HTTP Server (app.py)
        │
        ├── Static files  ──►  frontend/index.html, styles.css, app.js
        │
        └── JSON API  ────►  SQLite (database/tasks.db)
```

- `app.py` uses Python's built-in `http.server` (`HTTPServer` + a custom `BaseHTTPRequestHandler`) to serve both the frontend files and a JSON REST API.
- `frontend/app.js` calls the API with `fetch`, renders task cards, handles the edit modal, and applies filters/search client-side where needed.
- `frontend/index.html` and `styles.css` provide the UI, including a dark theme toggled via CSS variables and saved in `localStorage`.
- SQLite stores tasks in a single `tasks` table using parameterized queries (no raw SQL injection risk).

---

## 🧪 Running the Tests

```bash
python test_server.py
```

The test suite starts a separate server on **port 5001** with a temporary database and verifies:

1. GET /api/tasks (empty list)
2. POST /api/tasks (create)
3. GET /api/tasks/:id (fetch one)
4. PUT /api/tasks/:id (update / mark complete)
5. GET /api/tasks?completed=true (filter)
6. GET /api/tasks/count (stats)
7. DELETE /api/tasks/bulk (clear all)

It prints `X passed, Y failed` and exits with code 0 on success.

---

## 📊 Database Schema

The database (`database/tasks.db`) contains one table:

**`tasks`**

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | TEXT | Required task title |
| `description` | TEXT | Optional details (default empty) |
| `completed` | INTEGER | 0 = pending, 1 = completed |
| `priority` | INTEGER | 1 = High, 2 = Medium (default), 3 = Low |
| `due_date` | TEXT | ISO date or datetime (`YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS`) |
| `created_at` | TEXT | Creation timestamp |
| `updated_at` | TEXT | Last-modified timestamp |

---

## 🔌 API Reference

Base URL: `http://localhost:5000/api`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks` | Get all tasks (optionally filtered) |
| GET | `/api/tasks?completed=true` | Get completed tasks |
| GET | `/api/tasks?completed=false` | Get pending tasks |
| GET | `/api/tasks/count` | Get `{ total, completed, pending }` |
| GET | `/api/tasks/:id` | Get a single task |
| POST | `/api/tasks` | Create a new task |
| PUT | `/api/tasks/:id` | Update a task (partial updates supported) |
| DELETE | `/api/tasks/:id` | Delete a single task |
| DELETE | `/api/tasks/bulk` | Delete all tasks |

### Create Task

```json
{
    "title": "Buy groceries",
    "description": "Milk, eggs, and bread",
    "priority": 1,
    "due_date": "2026-12-31"
}
```

`title` is required. If omitted, the API returns `400` with `{"error": "Title is required"}`.

### Task Object

```json
{
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, and bread",
    "completed": false,
    "priority": 1,
    "due_date": "2026-12-31",
    "created_at": "2026-12-26T10:00:00",
    "updated_at": "2026-12-26T10:00:00"
}
```

### Status Codes

- `201 Created` — task created
- `200 OK` — task fetched/updated/deleted
- `400 Bad Request` — invalid JSON or invalid task ID
- `404 Not Found` — task does not exist

> Note: `frontend/app.js` calls `http://localhost:5000/api`, and the server exposes `/api/tasks` and related routes, so the API base and frontend URL match.

---

## 📖 Usage

1. **Add a task**: Type a title (and optional details), pick a priority, set a due date, then click **Add Task**.
2. **Complete a task**: Click the checkbox on the left.
3. **Edit a task**: Click the ✏️ button or the task itself to open the edit modal.
4. **Delete a task**: Click the 🗑️ button and confirm.
5. **Filter / search**: Use the filter buttons (All / Pending / Completed / Overdue) and the search box.
6. **Toggle theme**: Click the 🌙 button in the top-right corner.

---

## 🖼️ Screenshots 

<img width="1337" height="566" alt="Screenshot 2026-12-26 145928" src="https://github.com/user-attachments/assets/84dfb798-5fb2-4f86-a82e-66a1c310c48e" />
<img width="1341" height="805" alt="Screenshot 2026-12-26 145955" src="https://github.com/user-attachments/assets/5fc2d62f-7e65-41a7-9cac-6d3aad0e23f8" />

---

## 🔒 Security & Best Practices

- All SQL uses **parameterized queries** — no SQL injection risk.
- `Content-Type: application/json` is required for POST/PUT; invalid JSON returns a `400` error.
- Input is read strictly by key (`title`, `description`, `priority`, `due_date`, `completed`), so unknown fields are ignored.
- This is a **local, single-user** app: it does not implement authentication or authorization. Do not expose it publicly without adding auth, HTTPS, and rate limiting.
- The server binds to `0.0.0.0`, so it is reachable from other devices on your network. Bind to `127.0.0.1` for local-only access.

---

## 🗺️ Roadmap / Ideas

- Pagination and sorting on the server side
- AJAX-friendly "overdue" filter (currently computed in the browser)
- User accounts and per-user task lists
- Tags/labels, subtasks, and reminders
- Tests for the frontend (e.g., Playwright)
- Production deployment with Gunicorn + a reverse proxy

---

## 📄 License

MIT © 2026 — Free to use, modify, and learn from.

---

<div align="center">

**Built with ❤️ using Python · SQLite · HTML · CSS · JavaScript**

*For questions or suggestions, open an issue on GitHub.*

</div>
