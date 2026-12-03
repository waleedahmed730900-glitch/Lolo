import sqlite3
from pathlib import Path
from config import DATABASE_PATH

def _connect():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                language TEXT NOT NULL,
                story TEXT NOT NULL,
                script TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_project(title, genre, language, story, script=""):
    with _connect() as conn:
        cursor = conn.execute(
            "INSERT INTO projects(title, genre, language, story, script) VALUES (?, ?, ?, ?, ?)",
            (title, genre, language, story, script),
        )
        return cursor.lastrowid

def list_projects():
    with _connect() as conn:
        return conn.execute(
            "SELECT id, title, genre, language, created_at FROM projects ORDER BY id DESC"
        ).fetchall()

def get_project(project_id):
    with _connect() as conn:
        return conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()

def delete_project(project_id):
    with _connect() as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
