import unittest
import os
from datetime import datetime

# Используем в памяти БД для тестов
os.environ['TEST_MODE'] = '1'
import db
import services
import validators


def reset_test_db():
    """Очищает тестовую БД"""
    db.clear_db()


# Инициализируем БД один раз в начале
db.init_db()


class TestValidators(unittest.TestCase):
    """Тесты валидации входных данных"""

    def test_validate_non_empty_valid(self):
        """Проверка валидного текста"""
        result = validators.validate_non_empty("test", "name")
        self.assertEqual(result, "test")

    def test_validate_non_empty_invalid(self):
        """Проверка пустого текста"""
        with self.assertRaises(ValueError):
            validators.validate_non_empty("", "name")

    def test_validate_non_empty_whitespace(self):
        """Проверка текста с пробелами"""
        with self.assertRaises(ValueError):
            validators.validate_non_empty("   ", "name")

    def test_validate_email_valid(self):
        """Проверка корректного email"""
        result = validators.validate_email("test@example.com")
        self.assertEqual(result, "test@example.com")

    def test_validate_email_invalid(self):
        """Проверка некорректного email"""
        with self.assertRaises(ValueError):
            validators.validate_email("invalid-email")

    def test_validate_date_valid(self):
        """Проверка корректной даты"""
        result = validators.validate_date("2025-12-31")
        self.assertEqual(str(result), "2025-12-31")

    def test_validate_date_invalid(self):
        """Проверка некорректной даты"""
        with self.assertRaises(ValueError):
            validators.validate_date("31-12-2025")

    def test_validate_grade_valid(self):
        """Проверка корректной оценки"""
        result = validators.validate_grade(85)
        self.assertEqual(result, 85)

    def test_validate_grade_min(self):
        """Проверка минимальной оценки"""
        result = validators.validate_grade(0)
        self.assertEqual(result, 0)

    def test_validate_grade_max(self):
        """Проверка максимальной оценки"""
        result = validators.validate_grade(100)
        self.assertEqual(result, 100)

    def test_validate_grade_out_of_range(self):
        """Проверка оценки вне диапазона"""
        with self.assertRaises(ValueError):
            validators.validate_grade(150)

    def test_validate_grade_negative(self):
        """Проверка отрицательной оценки"""
        with self.assertRaises(ValueError):
            validators.validate_grade(-10)


class TestUserManagement(unittest.TestCase):
    """Тесты управления пользователями"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()

    def test_register_student(self):
        """Тест регистрации студента"""
        uid = services.register_user("Иван Петров", "ivan@example.com", "student")
        self.assertIsNotNone(uid)
        self.assertGreater(uid, 0)

    def test_register_instructor(self):
        """Тест регистрации преподавателя"""
        uid = services.register_user("Мария Смирнова", "maria@example.com", "instructor")
        self.assertIsNotNone(uid)
        self.assertGreater(uid, 0)

    def test_register_invalid_email(self):
        """Тест регистрации с неверным email"""
        with self.assertRaises(ValueError):
            services.register_user("John Doe", "invalid-email", "student")

    def test_register_empty_name(self):
        """Тест регистрации с пустым именем"""
        with self.assertRaises(ValueError):
            services.register_user("", "john@example.com", "student")

    def test_list_users(self):
        """Тест получения списка пользователей"""
        services.register_user("Пётр Иванов", "petr@example.com", "student")
        services.register_user("Анна Смирнова", "anna@example.com", "instructor")
        
        all_users = services.list_users()
        self.assertEqual(len(all_users), 2)

    def test_list_students(self):
        """Тест фильтрации студентов"""
        services.register_user("Студент 1", "student1@example.com", "student")
        services.register_user("Преподаватель 1", "instructor1@example.com", "instructor")
        
        students = services.list_users(role="student")
        self.assertEqual(len(students), 1)
        self.assertEqual(students[0]['role'], "student")

    def test_list_instructors(self):
        """Тест фильтрации преподавателей"""
        services.register_user("Студент 1", "student1@example.com", "student")
        services.register_user("Преподаватель 1", "instructor1@example.com", "instructor")
        
        instructors = services.list_users(role="instructor")
        self.assertEqual(len(instructors), 1)
        self.assertEqual(instructors[0]['role'], "instructor")


class TestCourseManagement(unittest.TestCase):
    """Тесты управления курсами"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")

    def test_create_course(self):
        """Тест создания курса"""
        cid = services.create_course("Python для начинающих", "Введение в Python", self.instructor_id)
        self.assertIsNotNone(cid)
        self.assertGreater(cid, 0)

    def test_create_course_empty_title(self):
        """Тест создания курса с пустым названием"""
        with self.assertRaises(ValueError):
            services.create_course("", "Описание", self.instructor_id)

    def test_list_courses(self):
        """Тест получения списка курсов"""
        services.create_course("Курс 1", "Описание 1", self.instructor_id)
        services.create_course("Курс 2", "Описание 2", self.instructor_id)
        
        courses = services.list_courses()
        self.assertEqual(len(courses), 2)

    def test_course_status(self):
        """Тест статуса курса"""
        cid = services.create_course("Тестовый курс", "Описание", self.instructor_id)
        courses = services.list_courses()
        course = next((c for c in courses if c['id'] == cid), None)
        self.assertIsNotNone(course)
        self.assertEqual(course['status'], 'Активный')


class TestLessonManagement(unittest.TestCase):
    """Тесты управления уроками"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        self.course_id = services.create_course("Тестовый курс", "Описание", self.instructor_id)

    def test_add_lesson(self):
        """Тест добавления урока"""
        lid = services.add_lesson(self.course_id, "Урок 1: Основы", "Введение в основы")
        self.assertIsNotNone(lid)
        self.assertGreater(lid, 0)

    def test_add_lesson_empty_title(self):
        """Тест добавления урока с пустым названием"""
        with self.assertRaises(ValueError):
            services.add_lesson(self.course_id, "", "Описание")

    def test_get_course_lessons(self):
        """Тест получения уроков курса"""
        services.add_lesson(self.course_id, "Урок 1", "Описание 1")
        services.add_lesson(self.course_id, "Урок 2", "Описание 2")
        
        lessons = services.get_course_lessons(self.course_id)
        self.assertEqual(len(lessons), 2)


class TestMaterialManagement(unittest.TestCase):
    """Тесты управления материалами"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        self.course_id = services.create_course("Тестовый курс", "Описание", self.instructor_id)
        self.lesson_id = services.add_lesson(self.course_id, "Урок 1", "Описание")

    def test_add_video_material(self):
        """Тест добавления видеоматериала"""
        mid = services.add_material(self.lesson_id, "video", "Видео урока", "https://example.com/video.mp4")
        self.assertIsNotNone(mid)
        self.assertGreater(mid, 0)

    def test_add_text_material(self):
        """Тест добавления текстового материала"""
        mid = services.add_material(self.lesson_id, "text", "Конспект", "Текст конспекта урока")
        self.assertIsNotNone(mid)

    def test_add_assignment_with_deadline(self):
        """Тест добавления задания с дедлайном"""
        mid = services.add_material(self.lesson_id, "assignment", "Задание 1", "Описание задания", "2025-12-31")
        self.assertIsNotNone(mid)

    def test_get_lesson_materials(self):
        """Тест получения материалов урока"""
        services.add_material(self.lesson_id, "video", "Видео", "url1")
        services.add_material(self.lesson_id, "text", "Текст", "content1")
        services.add_material(self.lesson_id, "quiz", "Тест", "questions")
        
        materials = services.get_lesson_materials(self.lesson_id)
        self.assertEqual(len(materials), 3)


class TestEnrollment(unittest.TestCase):
    """Тесты управления записями студентов"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        self.student_id = services.register_user("Студент", "student@example.com", "student")
        self.course_id = services.create_course("Тестовый курс", "Описание", self.instructor_id)

    def test_enroll_student(self):
        """Тест записи студента на курс"""
        eid = services.enroll_student(self.student_id, self.course_id)
        self.assertIsNotNone(eid)
        self.assertGreater(eid, 0)

    def test_get_student_enrollments(self):
        """Тест получения записей студента"""
        services.enroll_student(self.student_id, self.course_id)
        
        enrollments = services.get_enrollments_for_student(self.student_id)
        self.assertEqual(len(enrollments), 1)
        self.assertEqual(enrollments[0]['student_id'], self.student_id)
        self.assertEqual(enrollments[0]['course_id'], self.course_id)


class TestSubmissions(unittest.TestCase):
    """Тесты управления сдачами заданий"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        self.student_id = services.register_user("Студент", "student@example.com", "student")
        self.course_id = services.create_course("Тестовый курс", "Описание", self.instructor_id)
        self.lesson_id = services.add_lesson(self.course_id, "Урок 1", "Описание")
        self.material_id = services.add_material(self.lesson_id, "assignment", "Задание", "Описание")
        self.enrollment_id = services.enroll_student(self.student_id, self.course_id)

    def test_submit_assignment(self):
        """Тест сдачи задания"""
        sid = services.submit_assignment(self.enrollment_id, self.material_id, "Решение студента")
        self.assertIsNotNone(sid)
        self.assertGreater(sid, 0)

    def test_grade_submission(self):
        """Тест оценивания сдачи"""
        sub_id = services.submit_assignment(self.enrollment_id, self.material_id, "Решение")
        services.grade_submission(sub_id, 85, "Хорошая работа")
        
        subs = services.get_submissions_for_enrollment(self.enrollment_id)
        graded_sub = next((s for s in subs if s['id'] == sub_id), None)
        self.assertIsNotNone(graded_sub)
        self.assertEqual(graded_sub['grade'], 85)
        self.assertEqual(graded_sub['feedback'], "Хорошая работа")

    def test_get_submissions_for_enrollment(self):
        """Тест получения сдач по записи"""
        services.submit_assignment(self.enrollment_id, self.material_id, "Решение 1")
        services.submit_assignment(self.enrollment_id, self.material_id, "Решение 2")
        
        subs = services.get_submissions_for_enrollment(self.enrollment_id)
        self.assertEqual(len(subs), 2)


class TestProgress(unittest.TestCase):
    """Тесты отслеживания прогресса"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()
        self.instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        self.student_id = services.register_user("Студент", "student@example.com", "student")
        self.course_id = services.create_course("Тестовый курс", "Описание", self.instructor_id)
        self.lesson_id_1 = services.add_lesson(self.course_id, "Урок 1", "Описание 1")
        self.lesson_id_2 = services.add_lesson(self.course_id, "Урок 2", "Описание 2")
        self.enrollment_id = services.enroll_student(self.student_id, self.course_id)

    def test_initial_progress_zero(self):
        """Тест начального прогресса (0%)"""
        progress = services.get_progress(self.enrollment_id)
        self.assertEqual(progress, 0)

    def test_progress_after_completing_lesson(self):
        """Тест прогресса после завершения урока"""
        services.mark_lesson_completed(self.enrollment_id, self.lesson_id_1)
        
        progress = services.get_progress(self.enrollment_id)
        self.assertEqual(progress, 50.0)  # 1 из 2 уроков

    def test_progress_after_completing_all_lessons(self):
        """Тест прогресса после завершения всех уроков"""
        services.mark_lesson_completed(self.enrollment_id, self.lesson_id_1)
        services.mark_lesson_completed(self.enrollment_id, self.lesson_id_2)
        
        progress = services.get_progress(self.enrollment_id)
        self.assertEqual(progress, 100.0)

    def test_mark_lesson_completed(self):
        """Тест отметки урока как завершённого"""
        services.mark_lesson_completed(self.enrollment_id, self.lesson_id_1)
        
        progress = services.get_progress(self.enrollment_id)
        self.assertGreater(progress, 0)


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты"""

    def setUp(self):
        """Инициализация для каждого теста"""
        reset_test_db()

    def test_full_course_workflow(self):
        """Полный сценарий: создание курса, запись студента, сдача и оценивание"""
        # 1. Регистрация
        instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        student_id = services.register_user("Студент", "student@example.com", "student")
        
        # 2. Создание курса и содержимого
        course_id = services.create_course("Python 101", "Курс Python", instructor_id)
        lesson_id = services.add_lesson(course_id, "Урок 1", "Основы")
        material_id = services.add_material(lesson_id, "assignment", "Задание 1", "Написать функцию")
        
        # 3. Запись студента
        enrollment_id = services.enroll_student(student_id, course_id)
        self.assertIsNotNone(enrollment_id)
        
        # 4. Сдача задания
        submission_id = services.submit_assignment(enrollment_id, material_id, "def hello(): pass")
        self.assertIsNotNone(submission_id)
        
        # 5. Оценивание
        services.grade_submission(submission_id, 75, "Хорошо, но можно улучшить")
        subs = services.get_submissions_for_enrollment(enrollment_id)
        self.assertEqual(subs[0]['grade'], 75)
        
        # 6. Завершение урока
        services.mark_lesson_completed(enrollment_id, lesson_id)
        progress = services.get_progress(enrollment_id)
        self.assertEqual(progress, 100.0)

    def test_multiple_students_enrollment(self):
        """Тест записи нескольких студентов на один курс"""
        instructor_id = services.register_user("Преподаватель", "teacher@example.com", "instructor")
        student1_id = services.register_user("Студент 1", "student1@example.com", "student")
        student2_id = services.register_user("Студент 2", "student2@example.com", "student")
        
        course_id = services.create_course("Курс", "Описание", instructor_id)
        
        services.enroll_student(student1_id, course_id)
        services.enroll_student(student2_id, course_id)
        
        enrolls1 = services.get_enrollments_for_student(student1_id)
        enrolls2 = services.get_enrollments_for_student(student2_id)
        
        self.assertEqual(len(enrolls1), 1)
        self.assertEqual(len(enrolls2), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
