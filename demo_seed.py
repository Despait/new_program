import db
import services
db.init_db()
if not services.list_courses():
    teacher = services.register_user('Преподаватель', 'teacher@example.com', 'instructor')
    student = services.register_user('Студент', 'student@example.com', 'student')
    course = services.create_course('Качество и надёжность ПО', 'Учебный демонстрационный курс', teacher)
    lesson = services.add_lesson(course, 'Модульное тестирование', 'Проверка функций и граничных значений')
    services.add_material(lesson, 'assignment', 'Лабораторная работа №3', 'Разработать и выполнить юнит-тесты')
    services.enroll_student(student, course)
print('Демонстрационные данные готовы')
