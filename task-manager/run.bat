@echo off
REM Task Manager - Quick Start Script

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Starting Task Manager Backend...
echo Open http://localhost:5000 in your browser
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py