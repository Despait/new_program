import sqlite3
import os
from pathlib import Path

# Используем временную БД для тестов
if os.environ.get('TEST_MODE'):
    DB_PATH = ":memory:"
else:
    DB_PATH = Path(__file__).parent / "app.db"

_test_conn = None

def get_conn():
    global _test_conn
    if os.environ.get('TEST_MODE'):
        if _test_conn is None:
            _test_conn = sqlite3.connect(":memory:")
            _test_conn.row_factory = sqlite3.Row
            _test_conn.execute("PRAGMA foreign_keys = ON")
        return _test_conn
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

def close_test_conn():
    """Закрывает тестовое соединение"""
    global _test_conn
    if _test_conn:
        _test_conn.close()
        _test_conn = None

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            instructor_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Активный',
            FOREIGN KEY (instructor_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT,
            deadline TEXT,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrollment_date TEXT,
            status TEXT DEFAULT 'Активный',
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS completed_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enrollment_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enrollment_id INTEGER NOT NULL,
            material_id INTEGER NOT NULL,
            submission_text TEXT,
            grade INTEGER,
            feedback TEXT,
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE,
            FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()
    if not os.environ.get('TEST_MODE'):
        conn.close()


def clear_db():
    """Очищает все таблицы"""
    conn = get_conn()
    conn.execute("PRAGMA foreign_keys = OFF")
    conn.execute("DELETE FROM submissions")
    conn.execute("DELETE FROM completed_lessons")
    conn.execute("DELETE FROM enrollments")
    conn.execute("DELETE FROM materials")
    conn.execute("DELETE FROM lessons")
    conn.execute("DELETE FROM courses")
    conn.execute("DELETE FROM users")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    if not os.environ.get('TEST_MODE'):
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"DB initialized at {DB_PATH}")
