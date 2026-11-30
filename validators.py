import re
from datetime import datetime

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def validate_non_empty(value, name="value"):
    if not value or str(value).strip() == "":
        raise ValueError(f"{name} не может быть пустым")
    return value.strip()

def validate_email(email):
    if not EMAIL_RE.match(email or ""):
        raise ValueError("Неверный формат email")
    return email

def validate_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        raise ValueError("Неверный формат даты. Используйте гггг-мм-дд")

def validate_grade(grade):
    try:
        g = int(grade)
    except Exception:
        raise ValueError("Оценка должна быть целым числом")
    if g < 0 or g > 100:
        raise ValueError("Оценка должна быть в диапазоне 0-100")
    return g
