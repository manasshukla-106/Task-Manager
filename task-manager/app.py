#!/usr/bin/env python3
"""
Full-stack Task Management Application
Backend: Flask-like API with standard library (sqlite3, http.server)
No external dependencies required - works with Python standard library
"""

import json
import sqlite3
import os
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import mimetypes

# Configuration
PORT = 5000
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database', 'tasks.db')
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), 'frontend')

# Ensure database directory exists
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)


def init_database():
    """Initialize the SQLite database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            completed INTEGER DEFAULT 0,
            priority INTEGER DEFAULT 2,
            due_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def get_db_connection():
    """Get a database connection with row factory"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def task_to_dict(row):
    """Convert database row to dictionary"""
    return {
        'id': row['id'],
        'title': row['title'],
        'description': row['description'],
        'completed': bool(row['completed']),
        'priority': row['priority'],
        'due_date': row['due_date'],
        'created_at': row['created_at'],
        'updated_at': row['updated_at']
    }


class TaskManagerHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the task manager API"""

    def _send_json_response(self, data, status=200):
        """Send a JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _send_html_response(self, file_path):
        """Send an HTML file"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            content_type = mimetypes.guess_type(file_path)[0] or 'text/html'
            self.send_header('Content-Type', content_type)
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self._send_json_response({'error': 'File not found'}, 404)

    def _send_error(self, message, status=400):
        """Send an error response"""
        self._send_json_response({'error': message}, status)

    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)

        # API routes
        if path == '/api/tasks/count':
            self._handle_get_count()
        elif path == '/api/tasks':
            self._handle_get_tasks(query)
        elif path.startswith('/api/tasks/'):
            task_id = path.split('/')[-1]
            if task_id.isdigit():
                self._handle_get_task(int(task_id))
            else:
                self._send_error('Invalid task ID', 400)
        else:
            # Serve frontend
            self._serve_frontend(path)

    def _handle_get_count(self):
        """Get task counts"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as total FROM tasks')
        total = cursor.fetchone()['total']
        cursor.execute('SELECT COUNT(*) as completed FROM tasks WHERE completed = 1')
        completed = cursor.fetchone()['completed']
        conn.close()

        self._send_json_response({
            'total': total,
            'completed': completed,
            'pending': total - completed
        })

    def _handle_get_tasks(self, query):
        """Get all tasks with optional filtering"""
        conn = get_db_connection()
        cursor = conn.cursor()

        if 'completed' in query:
            completed_val = query['completed'][0].lower() == 'true'
            cursor.execute(
                'SELECT * FROM tasks WHERE completed = ? ORDER BY priority, due_date',
                (1 if completed_val else 0,)
            )
        else:
            cursor.execute('SELECT * FROM tasks ORDER BY priority, due_date')

        tasks = [task_to_dict(row) for row in cursor.fetchall()]
        conn.close()

        self._send_json_response(tasks)

    def _handle_get_task(self, task_id):
        """Get a specific task"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            self._send_json_response(task_to_dict(row))
        else:
            self._send_error('Task not found', 404)

    def do_POST(self):
        """Handle POST requests"""
        parsed_url = urlparse(self.path)

        if parsed_url.path == '/api/tasks':
            self._handle_create_task()
        else:
            self._send_error('Not found', 404)

    def _handle_create_task(self):
        """Create a new task"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body)

            if not data.get('title'):
                self._send_error('Title is required', 400)
                return

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (title, description, completed, priority, due_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                data['title'],
                data.get('description', ''),
                1 if data.get('completed', False) else 0,
                data.get('priority', 2),
                data.get('due_date', None)
            ))
            conn.commit()
            task_id = cursor.lastrowid
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            task = task_to_dict(cursor.fetchone())
            conn.close()

            self._send_json_response(task, 201)
        except json.JSONDecodeError:
            self._send_error('Invalid JSON', 400)

    def do_PUT(self):
        """Handle PUT requests"""
        parsed_url = urlparse(self.path)

        if parsed_url.path.startswith('/api/tasks/'):
            task_id = parsed_url.path.split('/')[-1]
            if task_id.isdigit():
                self._handle_update_task(int(task_id))
            else:
                self._send_error('Invalid task ID', 400)
        else:
            self._send_error('Not found', 404)

    def _handle_update_task(self, task_id):
        """Update a task"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body)

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            if not cursor.fetchone():
                conn.close()
                self._send_error('Task not found', 404)
                return

            # Build update query
            updates = []
            values = []
            for key in ['title', 'description', 'completed', 'priority', 'due_date']:
                if key in data:
                    if key == 'completed':
                        updates.append(f'{key} = ?')
                        values.append(1 if data[key] else 0)
                    else:
                        updates.append(f'{key} = ?')
                        values.append(data[key])

            values.append(datetime.now().isoformat())
            values.append(task_id)

            if updates:
                cursor.execute(
                    f'UPDATE tasks SET {", ".join(updates)}, updated_at = ? WHERE id = ?',
                    values
                )
                conn.commit()

            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            task = task_to_dict(cursor.fetchone())
            conn.close()

            self._send_json_response(task)
        except json.JSONDecodeError:
            self._send_error('Invalid JSON', 400)

    def do_DELETE(self):
        """Handle DELETE requests"""
        parsed_url = urlparse(self.path)

        if parsed_url.path == '/api/tasks/bulk':
            self._handle_delete_all()
        elif parsed_url.path.startswith('/api/tasks/'):
            task_id = parsed_url.path.split('/')[-1]
            if task_id.isdigit():
                self._handle_delete_task(int(task_id))
            else:
                self._send_error('Invalid task ID', 400)
        else:
            self._send_error('Not found', 404)

    def _handle_delete_task(self, task_id):
        """Delete a specific task"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()

        if deleted:
            self._send_json_response({'message': f'Task {task_id} deleted successfully'})
        else:
            self._send_error('Task not found', 404)

    def _handle_delete_all(self):
        """Delete all tasks"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks')
        conn.commit()
        conn.close()
        self._send_json_response({'message': 'All tasks deleted successfully'})

    def _serve_frontend(self, path):
        """Serve frontend files"""
        if path == '/':
            path = '/index.html'

        file_path = os.path.join(FRONTEND_DIR, path.lstrip('/'))

        if os.path.isfile(file_path):
            self._send_html_response(file_path)
        else:
            # Serve index.html for SPA routes
            index_path = os.path.join(FRONTEND_DIR, 'index.html')
            if os.path.isfile(index_path):
                self._send_html_response(index_path)
            else:
                self._send_error('Not found', 404)

    def log_message(self, format, *args):
        """Override to provide cleaner logging"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {self.address_string()} - {format % args}")


def run_server():
    """Run the HTTP server"""
    init_database()
    server = HTTPServer(('0.0.0.0', PORT), TaskManagerHandler)
    print(f"\n{'='*50}")
    print(f"Task Manager Server Running")
    print(f"Server: http://localhost:{PORT}")
    print(f"API: http://localhost:{PORT}/api")
    print(f"{'='*50}\n")
    print("Press Ctrl+C to stop the server")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        server.shutdown()


if __name__ == '__main__':
    run_server()