from datetime import datetime
import os
import db
from db import get_conn, init_db

import validators
from validators import validate_non_empty, validate_email, validate_date, validate_grade


def ensure_db():
    init_db()


def _close_conn(conn):
    """Закрывает соединение только если не в режиме тестирования"""
    if not os.environ.get('TEST_MODE'):
        conn.close()


def register_user(username, email, role):
    validate_non_empty(username, "Имя")
    validate_email(email)
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, email, role) VALUES (?, ?, ?)",
        (username.strip(), email.strip(), role),
    )
    conn.commit()
    uid = cursor.lastrowid
    _close_conn(conn)
    return uid


def create_course(title, description, instructor_id):
    validate_non_empty(title, "Название курса")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO courses (title, description, instructor_id) VALUES (?, ?, ?)",
        (title.strip(), description or "", instructor_id),
    )
    conn.commit()
    cid = cursor.lastrowid
    _close_conn(conn)
    return cid


def add_lesson(course_id, title, description):
    validate_non_empty(title, "Название урока")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO lessons (course_id, title, description) VALUES (?, ?, ?)",
        (course_id, title.strip(), description or ""),
    )
    conn.commit()
    lid = cursor.lastrowid
    _close_conn(conn)
    return lid


def add_material(lesson_id, mtype, title, content=None, deadline=None):
    validate_non_empty(title, "Название материала")
    mid = None
    dl = None
    if deadline:
        dl = str(validate_date(deadline))
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO materials (lesson_id, type, title, content, deadline) VALUES (?, ?, ?, ?, ?)",
        (lesson_id, mtype, title.strip(), content or "", dl),
    )
    conn.commit()
    mid = cursor.lastrowid
    _close_conn(conn)
    return mid


def enroll_student(student_id, course_id):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
        (student_id, course_id, str(datetime.now())),
    )
    conn.commit()
    eid = cursor.lastrowid
    _close_conn(conn)
    return eid


def mark_lesson_completed(enrollment_id, lesson_id):
    conn = get_conn()
    # prevent duplicates
    existing = conn.execute(
        "SELECT 1 FROM completed_lessons WHERE enrollment_id=? AND lesson_id=?",
        (enrollment_id, lesson_id),
    ).fetchone()
    if not existing:
        conn.execute(
            "INSERT INTO completed_lessons (enrollment_id, lesson_id) VALUES (?, ?)",
            (enrollment_id, lesson_id),
        )
        conn.commit()
    _close_conn(conn)


def submit_assignment(enrollment_id, material_id, submission_text):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO submissions (enrollment_id, material_id, submission_text) VALUES (?, ?, ?)",
        (enrollment_id, material_id, submission_text or ""),
    )
    conn.commit()
    sid = cursor.lastrowid
    _close_conn(conn)
    return sid


def grade_submission(submission_id, grade, feedback=None):
    g = validate_grade(grade)
    conn = get_conn()
    conn.execute(
        "UPDATE submissions SET grade=?, feedback=? WHERE id=?",
        (g, feedback or "", submission_id),
    )
    conn.commit()
    _close_conn(conn)


def list_courses():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM courses").fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]


def list_users(role=None):
    conn = get_conn()
    if role:
        rows = conn.execute("SELECT * FROM users WHERE role=?", (role,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM users").fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]


def get_course_lessons(course_id):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM lessons WHERE course_id=?", (course_id,)).fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]


def get_lesson_materials(lesson_id):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM materials WHERE lesson_id=?", (lesson_id,)).fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]


def get_enrollments_for_student(student_id):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM enrollments WHERE student_id=?", (student_id,)).fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]


def get_progress(enrollment_id):
    conn = get_conn()
    course_row = conn.execute(
        "SELECT course_id FROM enrollments WHERE id=?", (enrollment_id,)
    ).fetchone()
    if not course_row:
        _close_conn(conn)
        return 0
    course_id = course_row["course_id"]
    total_lessons = conn.execute("SELECT COUNT(*) as c FROM lessons WHERE course_id=?", (course_id,)).fetchone()["c"]
    completed = conn.execute(
        "SELECT COUNT(DISTINCT lesson_id) as c FROM completed_lessons WHERE enrollment_id=?", (enrollment_id,)
    ).fetchone()["c"]
    _close_conn(conn)
    if total_lessons == 0:
        return 0
    return (completed / total_lessons) * 100


def get_submissions_for_enrollment(enrollment_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM submissions WHERE enrollment_id=?", (enrollment_id,)
    ).fetchall()
    _close_conn(conn)
    return [dict(r) for r in rows]
