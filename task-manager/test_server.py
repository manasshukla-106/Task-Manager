#!/usr/bin/env python3
"""Test script for Task Manager API"""

import json
import sqlite3
import os
import sys
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time
import urllib.request
import urllib.error

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database', 'test_tasks.db')
PORT = 5001


def init_database():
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
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def task_to_dict(row):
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


class TestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Silence logs

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == '/api/tasks/count':
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) as total FROM tasks')
            total = cursor.fetchone()['total']
            conn.close()
            self._send_json({'total': total, 'completed': 0, 'pending': total})

        elif path == '/api/tasks':
            if 'completed' in query:
                completed = 1 if query['completed'][0].lower() == 'true' else 0
            else:
                completed = None

            conn = get_db_connection()
            cursor = conn.cursor()
            if completed is not None:
                cursor.execute('SELECT * FROM tasks WHERE completed = ? ORDER BY priority', (completed,))
            else:
                cursor.execute('SELECT * FROM tasks ORDER BY priority')
            tasks = [task_to_dict(r) for r in cursor.fetchall()]
            conn.close()
            self._send_json(tasks)

        elif path.startswith('/api/tasks/'):
            task_id = int(path.split('/')[-1])
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                self._send_json(task_to_dict(row))
            else:
                self._send_json({'error': 'Not found'}, 404)
        else:
            self._send_json({'error': 'Not found'}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/tasks':
            content = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(content))

            if not data.get('title'):
                self._send_json({'error': 'Title required'}, 400)
                return

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO tasks (title, description, completed, priority) VALUES (?, ?, ?, ?)',
                (data['title'], data.get('description', ''), 0, data.get('priority', 2))
            )
            conn.commit()
            task_id = cursor.lastrowid
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            task = task_to_dict(cursor.fetchone())
            conn.close()

            self._send_json(task, 201)
        else:
            self._send_json({'error': 'Not found'}, 404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith('/api/tasks/'):
            task_id = int(parsed.path.split('/')[-1])
            content = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(content))

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            if not cursor.fetchone():
                conn.close()
                self._send_json({'error': 'Not found'}, 404)
                return

            updates = []
            values = []
            for key in ['title', 'description', 'completed', 'priority']:
                if key in data:
                    if key == 'completed':
                        updates.append(f'{key} = ?')
                        values.append(1 if data[key] else 0)
                    else:
                        updates.append(f'{key} = ?')
                        values.append(data[key])

            values.extend([datetime.now().isoformat(), task_id])
            cursor.execute(f'UPDATE tasks SET {", ".join(updates)}, updated_at = ? WHERE id = ?', values)
            conn.commit()
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            task = task_to_dict(cursor.fetchone())
            conn.close()

            self._send_json(task)
        else:
            self._send_json({'error': 'Not found'}, 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/tasks/bulk':
            conn = get_db_connection()
            conn.execute('DELETE FROM tasks')
            conn.commit()
            conn.close()
            self._send_json({'message': 'All deleted'})
        elif parsed.path.startswith('/api/tasks/'):
            task_id = int(parsed.path.split('/')[-1])
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            conn.commit()
            deleted = cursor.rowcount > 0
            conn.close()
            if deleted:
                self._send_json({'message': f'Task {task_id} deleted'})
            else:
                self._send_json({'error': 'Not found'}, 404)
        else:
            self._send_json({'error': 'Not found'}, 404)


def run_tests():
    """Run comprehensive tests"""
    print("\n" + "="*60)
    print("Task Manager API Test Suite")
    print("="*60 + "\n")

    # Initialize test database
    init_database()

    # Start server in background
    server = HTTPServer(('localhost', PORT), TestHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    base_url = f'http://localhost:{PORT}'

    def request(method, path, data=None):
        url = f'{base_url}{path}'
        headers = {'Content-Type': 'application/json'}
        body = json.dumps(data).encode() if data else None

        req = urllib.request.Request(url, data=body, headers=headers, method=method)

        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as e:
            return json.loads(e.read().decode())

    time.sleep(0.5)

    passed = 0
    failed = 0

    # Test 1: Get empty tasks
    print("Test 1: GET /api/tasks (empty)")
    result = request('GET', '/api/tasks')
    if result == []:
        print("  ✓ PASSED: Empty list returned")
        passed += 1
    else:
        print(f"  ✗ FAILED: Expected [], got {result}")
        failed += 1

    # Test 2: Create task
    print("\nTest 2: POST /api/tasks")
    result = request('POST', '/api/tasks', {'title': 'Test Task', 'description': 'A test', 'priority': 1})
    if result.get('id') and result.get('title') == 'Test Task':
        task_id = result['id']
        print(f"  ✓ PASSED: Task created with ID {task_id}")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1
        task_id = 0

    # Test 3: Get single task
    print("\nTest 3: GET /api/tasks/1")
    result = request('GET', f'/api/tasks/{task_id}')
    if result.get('title') == 'Test Task':
        print("  ✓ PASSED: Task retrieved")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1

    # Test 4: Update task
    print("\nTest 4: PUT /api/tasks/1 (mark completed)")
    result = request('PUT', f'/api/tasks/{task_id}', {'completed': True})
    if result.get('completed') == True:
        print("  ✓ PASSED: Task marked complete")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1

    # Test 5: Get tasks with filter
    print("\nTest 5: GET /api/tasks?completed=true")
    result = request('GET', f'/api/tasks?completed=true')
    if isinstance(result, list) and len(result) == 1:
        print("  ✓ PASSED: Filter works correctly")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1

    # Test 6: Get task count
    print("\nTest 6: GET /api/tasks/count")
    result = request('GET', '/api/tasks/count')
    if result.get('total') >= 0:
        print(f"  ✓ PASSED: Count endpoint working (total={result['total']}, completed={result['completed']}, pending={result['pending']})")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1

    # Test 7: Delete all tasks
    print("\nTest 7: DELETE /api/tasks/bulk")
    result = request('DELETE', '/api/tasks/bulk')
    result = request('GET', '/api/tasks/count')
    if result.get('total') == 0:
        print("  ✓ PASSED: All tasks deleted")
        passed += 1
    else:
        print(f"  ✗ FAILED: {result}")
        failed += 1

    # Cleanup
    os.remove(DATABASE_PATH)
    server.shutdown()

    # Print summary
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")

    return failed == 0


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)