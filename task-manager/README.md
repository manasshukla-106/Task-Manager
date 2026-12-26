# Task Manager - Full-Stack Web Application

A complete task management application built with Flask (Python) backend, SQLite database, and vanilla JavaScript frontend.

## Features

- **Task CRUD Operations**: Create, Read, Update, Delete tasks
- **Task Filtering**: View all, pending, or completed tasks
- **Priority Management**: High, Medium, Low priority levels
- **Due Dates**: Set and track task deadlines
- **Real-time Stats**: Total, completed, and pending task counts
- **Responsive Design**: Works on desktop and mobile

## Project Structure

```
task-manager/
├── app.py              # Flask backend server
├── requirements.txt    # Python dependencies
├── package.json        # Node.js scripts and dev dependencies
├── README.md           # This file
├── database/
│   └── tasks.db        # SQLite database (created on first run)
└── frontend/
    ├── index.html      # Main HTML file
    ├── styles.css      # Styles and styling
    └── app.js          # Frontend JavaScript logic
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/tasks | Get all tasks |
| GET | /api/tasks?completed=true | Get completed tasks |
| GET | /api/tasks?completed=false | Get pending tasks |
| GET | /api/tasks/count | Get task counts |
| GET | /api/tasks/:id | Get specific task |
| POST | /api/tasks | Create new task |
| PUT | /api/tasks/:id | Update task |
| DELETE | /api/tasks/:id | Delete task |

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js and npm (for development scripts)
- Git (optional, for version control)

### Quick Start

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Open in browser:**
   Visit `http://localhost:5000` in your browser

The server will auto-restart on code changes when running in debug mode.

### Development Setup (Optional)

If you want to use the npm scripts for development:

```bash
npm install
npm run dev
```

This runs both the backend (Flask) and a live-reload frontend server simultaneously.

## Database

The application uses SQLite. The database file (`tasks.db`) is created automatically in the `database/` folder when the app starts.

### Database Schema

**Tasks Table:**
- `id`: Integer (Primary Key, Auto Increment)
- `title`: String (Required)
- `description`: Text
- `completed`: Boolean (Default: false)
- `priority`: Integer (1=High, 2=Medium, 3=Low)
- `due_date`: DateTime
- `created_at`: DateTime
- `updated_at`: DateTime

## Usage

1. **Create a task**: Fill in the form and click "Add Task"
2. **Mark as complete**: Click the checkbox next to a task
3. **Edit a task**: Click the edit button (✏️)
4. **Delete a task**: Click the delete button (🗑️)
5. **Filter tasks**: Use the filter buttons to view specific task lists

## Task Data Format

### Create Task
```json
{
    "title": "Buy groceries",
    "description": "Milk, eggs, and bread",
    "priority": 1,
    "due_date": "2024-12-25T00:00:00"
}
```

### Response (Task Object)
```json
{
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, and bread",
    "completed": false,
    "priority": 1,
    "due_date": "2024-12-25T00:00:00",
    "created_at": "2024-12-04T10:00:00",
    "updated_at": "2024-12-04T10:00:00"
}
```

## Extending the Application

### Adding a New Feature

1. Add new columns to the `Task` model in `app.py`
2. Update the `to_dict()` method if needed
3. Add new API routes in `app.py`
4. Update the frontend in `frontend/app.js` and `frontend/index.html`

### Adding New Pages

1. Create a new HTML file in the `frontend/` directory
2. Add a new route in `app.py`
3. Update navigation in `index.html` if needed

## Tech Stack

- **Backend**: Flask 3.0, Flask-SQLAlchemy, Flask-CORS
- **Database**: SQLite 3
- **Frontend**: Vanilla HTML, CSS, JavaScript
- **Deployment**: Can be deployed with Gunicorn for production

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request