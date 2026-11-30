import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk
import db
import services


def run_gui():
    db.init_db()
    root = tk.Tk()
    root.title("Онлайн-платформа")
    root.geometry("1400x700")

    # Create notebook (tabs)
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    # ==== TAB 1: COURSES (with lessons/materials) ====
    courses_frame = ttk.Frame(notebook)
    notebook.add(courses_frame, text="Курсы")

    # Left: courses list
    left_frame = ttk.Frame(courses_frame)
    left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(left_frame, text="Курсы:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    course_listbox = tk.Listbox(left_frame, height=20, width=50)
    course_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    # Right: lessons and materials
    right_frame = ttk.Frame(courses_frame)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(right_frame, text="Уроки (выберите курс):", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    lessons_listbox = tk.Listbox(right_frame, height=10, width=60)
    lessons_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    tk.Label(right_frame, text="Материалы (выберите урок):", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    materials_listbox = tk.Listbox(right_frame, height=10, width=60)
    materials_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    def refresh_courses():
        course_listbox.delete(0, tk.END)
        for c in services.list_courses():
            course_listbox.insert(tk.END, f"ID: {c['id']} | {c['title']} ({c['status']})")

    def on_course_select(event=None):
        sel = course_listbox.curselection()
        if not sel:
            lessons_listbox.delete(0, tk.END)
            materials_listbox.delete(0, tk.END)
            return
        course_line = course_listbox.get(sel[0])
        course_id = int(course_line.split("|")[0].strip().replace("ID: ", ""))
        lessons = services.get_course_lessons(course_id)
        lessons_listbox.delete(0, tk.END)
        materials_listbox.delete(0, tk.END)
        for l in lessons:
            lessons_listbox.insert(tk.END, f"ID: {l['id']} — {l['title']}")

    def on_lesson_select(event=None):
        sel = lessons_listbox.curselection()
        if not sel:
            materials_listbox.delete(0, tk.END)
            return
        lesson_line = lessons_listbox.get(sel[0])
        lesson_id = int(lesson_line.split(" ")[1])
        mats = services.get_lesson_materials(lesson_id)
        materials_listbox.delete(0, tk.END)
        for m in mats:
            materials_listbox.insert(tk.END, f"ID: {m['id']} — [{m['type']}] {m['title']}")

    course_listbox.bind("<<ListboxSelect>>", on_course_select)
    lessons_listbox.bind("<<ListboxSelect>>", on_lesson_select)

    def create_course_dialog():
        instrs = services.list_users(role="instructor")
        if not instrs:
            messagebox.showwarning("Внимание", "Нет преподавателей. Зарегистрируйте преподавателя сначала.")
            return
        schoices = "\n".join([f"ID: {u['id']} — {u['username']}" for u in instrs])
        instr_id = simpledialog.askstring("Создать курс", f"ID преподавателя:\n{schoices}")
        if not instr_id:
            return
        title = simpledialog.askstring("Создать курс", "Название курса:")
        if not title:
            return
        desc = simpledialog.askstring("Создать курс", "Описание:") or ""
        try:
            cid = services.create_course(title, desc, int(instr_id))
            messagebox.showinfo("OK", f"Курс создан: ID={cid}")
            refresh_courses()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    courses_btn_frame = tk.Frame(courses_frame)
    courses_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(courses_btn_frame, text="Обновить", command=refresh_courses).pack(side=tk.LEFT, padx=4)
    tk.Button(courses_btn_frame, text="Создать курс", command=create_course_dialog).pack(side=tk.LEFT, padx=4)

    # ==== TAB 2: LESSONS ====
    lessons_frame = ttk.Frame(notebook)
    notebook.add(lessons_frame, text="Уроки")

    lessons_listbox = tk.Listbox(lessons_frame, height=20, width=100)
    lessons_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def refresh_lessons():
        lessons_listbox.delete(0, tk.END)
        courses = services.list_courses()
        for c in courses:
            lessons = services.get_course_lessons(c['id'])
            for l in lessons:
                lessons_listbox.insert(tk.END, f"ID: {l['id']} | Курс: {c['id']} | {l['title']}")

    def add_lesson_dialog():
        courses = services.list_courses()
        if not courses:
            messagebox.showwarning("Внимание", "Нет курсов. Создайте курс сначала.")
            return
        cchoices = "\n".join([f"ID: {c['id']} — {c['title']}" for c in courses])
        course_id = simpledialog.askstring("Добавить урок", f"ID курса:\n{cchoices}")
        if not course_id:
            return
        title = simpledialog.askstring("Добавить урок", "Название урока:")
        if not title:
            return
        desc = simpledialog.askstring("Добавить урок", "Описание:") or ""
        try:
            lid = services.add_lesson(int(course_id), title, desc)
            messagebox.showinfo("OK", f"Урок создан: ID={lid}")
            refresh_lessons()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    lessons_btn_frame = tk.Frame(lessons_frame)
    lessons_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(lessons_btn_frame, text="Обновить", command=refresh_lessons).pack(side=tk.LEFT, padx=4)
    tk.Button(lessons_btn_frame, text="Добавить урок", command=add_lesson_dialog).pack(side=tk.LEFT, padx=4)

    # ==== TAB 3: MATERIALS ====
    materials_frame = ttk.Frame(notebook)
    notebook.add(materials_frame, text="Материалы")

    materials_listbox = tk.Listbox(materials_frame, height=20, width=100)
    materials_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def refresh_materials():
        materials_listbox.delete(0, tk.END)
        courses = services.list_courses()
        for c in courses:
            lessons = services.get_course_lessons(c['id'])
            for l in lessons:
                mats = services.get_lesson_materials(l['id'])
                for m in mats:
                    materials_listbox.insert(tk.END, f"ID: {m['id']} | Тип: {m['type']} | {m['title']} | Урок: {l['id']}")

    def add_material_dialog():
        courses = services.list_courses()
        if not courses:
            messagebox.showwarning("Внимание", "Нет курсов.")
            return
        cchoices = "\n".join([f"ID: {c['id']} — {c['title']}" for c in courses])
        course_id = simpledialog.askstring("Добавить материал", f"ID курса:\n{cchoices}")
        if not course_id:
            return
        lessons = services.get_course_lessons(int(course_id))
        if not lessons:
            messagebox.showwarning("Внимание", "Нет уроков в этом курсе.")
            return
        lchoices = "\n".join([f"ID: {l['id']} — {l['title']}" for l in lessons])
        lesson_id = simpledialog.askstring("Добавить материал", f"ID урока:\n{lchoices}")
        if not lesson_id:
            return
        mtype = simpledialog.askstring("Добавить материал", "Тип (video/text/quiz/assignment):")
        if not mtype:
            return
        title = simpledialog.askstring("Добавить материал", "Название материала:")
        if not title:
            return
        content = simpledialog.askstring("Добавить материал", "Контент (URL/текст/вопросы):") or ""
        deadline = None
        if mtype == "assignment":
            deadline = simpledialog.askstring("Добавить материал", "Дедлайн (гггг-мм-дд) или пусто:") or None
        try:
            mid = services.add_material(int(lesson_id), mtype, title, content, deadline)
            messagebox.showinfo("OK", f"Материал создан: ID={mid}")
            refresh_materials()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    materials_btn_frame = tk.Frame(materials_frame)
    materials_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(materials_btn_frame, text="Обновить", command=refresh_materials).pack(side=tk.LEFT, padx=4)
    tk.Button(materials_btn_frame, text="Добавить материал", command=add_material_dialog).pack(side=tk.LEFT, padx=4)

    # ==== TAB 4: USERS ====
    users_frame = ttk.Frame(notebook)
    notebook.add(users_frame, text="Пользователи")

    users_listbox = tk.Listbox(users_frame, height=20, width=100)
    users_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def refresh_users():
        users_listbox.delete(0, tk.END)
        users = services.list_users()
        for u in users:
            users_listbox.insert(tk.END, f"ID: {u['id']} | {u['username']} ({u['role']}) | {u['email']}")

    def register_user_dialog(role):
        username = simpledialog.askstring("Регистрация", "Имя:")
        if not username:
            return
        email = simpledialog.askstring("Регистрация", "Email:")
        if not email:
            return
        try:
            uid = services.register_user(username, email, role)
            messagebox.showinfo("OK", f"Пользователь создан: ID={uid}")
            refresh_users()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    users_btn_frame = tk.Frame(users_frame)
    users_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(users_btn_frame, text="Обновить", command=refresh_users).pack(side=tk.LEFT, padx=4)
    tk.Button(users_btn_frame, text="Регистрировать студента", command=lambda: register_user_dialog("student")).pack(side=tk.LEFT, padx=4)
    tk.Button(users_btn_frame, text="Регистрировать преподавателя", command=lambda: register_user_dialog("instructor")).pack(side=tk.LEFT, padx=4)

    # ==== TAB 5: ENROLLMENTS ====
    enrollments_frame = ttk.Frame(notebook)
    notebook.add(enrollments_frame, text="Записи студентов")

    enrollments_listbox = tk.Listbox(enrollments_frame, height=20, width=100)
    enrollments_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def refresh_enrollments():
        enrollments_listbox.delete(0, tk.END)
        students = services.list_users(role="student")
        for s in students:
            enrolls = services.get_enrollments_for_student(s['id'])
            for e in enrolls:
                enrollments_listbox.insert(tk.END, f"ID: {e['id']} | Студент: {s['id']} ({s['username']}) | Курс: {e['course_id']} | Статус: {e['status']}")

    def enroll_student_dialog():
        students = services.list_users(role="student")
        if not students:
            messagebox.showwarning("Внимание", "Нет студентов. Зарегистрируйте студента сначала.")
            return
        schoices = "\n".join([f"ID: {s['id']} — {s['username']}" for s in students])
        student_id = simpledialog.askstring("Записать", f"ID студента:\n{schoices}")
        if not student_id:
            return
        courses = services.list_courses()
        if not courses:
            messagebox.showwarning("Внимание", "Нет курсов.")
            return
        cchoices = "\n".join([f"ID: {c['id']} — {c['title']}" for c in courses])
        course_id = simpledialog.askstring("Записать", f"ID курса:\n{cchoices}")
        if not course_id:
            return
        try:
            eid = services.enroll_student(int(student_id), int(course_id))
            messagebox.showinfo("OK", f"Запись создана: ID={eid}")
            refresh_enrollments()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    enrollments_btn_frame = tk.Frame(enrollments_frame)
    enrollments_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(enrollments_btn_frame, text="Обновить", command=refresh_enrollments).pack(side=tk.LEFT, padx=4)
    tk.Button(enrollments_btn_frame, text="Записать студента", command=enroll_student_dialog).pack(side=tk.LEFT, padx=4)

    # ==== TAB 6: PROGRESS ====
    progress_frame = ttk.Frame(notebook)
    notebook.add(progress_frame, text="Прогресс")

    progress_text = tk.Text(progress_frame, height=25, width=120)
    progress_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def view_progress_dialog():
        students = services.list_users(role="student")
        if not students:
            messagebox.showwarning("Внимание", "Нет студентов.")
            return
        schoices = "\n".join([f"ID: {s['id']} — {s['username']}" for s in students])
        student_id = simpledialog.askstring("Прогресс", f"ID студента:\n{schoices}")
        if not student_id:
            return
        enrolls = services.get_enrollments_for_student(int(student_id))
        if not enrolls:
            messagebox.showinfo("Инфо", "У студента нет записей.")
            return
        echoices = "\n".join([f"ID: {e['id']} — Курс: {e['course_id']}" for e in enrolls])
        enrollment_id = simpledialog.askstring("Прогресс", f"ID записи:\n{echoices}")
        if not enrollment_id:
            return
        
        prog = services.get_progress(int(enrollment_id))
        subs = services.get_submissions_for_enrollment(int(enrollment_id))
        
        progress_text.delete("1.0", tk.END)
        progress_text.insert(tk.END, f"=== ПРОГРЕСС ===\n\n")
        progress_text.insert(tk.END, f"Запись ID: {enrollment_id}\n")
        progress_text.insert(tk.END, f"Прогресс уроков: {prog:.2f}%\n\n")
        progress_text.insert(tk.END, "=== СДАЧИ ЗАДАНИЙ ===\n\n")
        
        if subs:
            for s in subs:
                grade_str = str(s.get('grade')) if s.get('grade') is not None else "Нет оценки"
                feedback_str = s.get('feedback') or "Нет отзыва"
                progress_text.insert(tk.END, f"ID сдачи: {s['id']}\n")
                progress_text.insert(tk.END, f"  Материал ID: {s['material_id']}\n")
                progress_text.insert(tk.END, f"  Решение: {s['submission_text']}\n")
                progress_text.insert(tk.END, f"  Оценка: {grade_str}\n")
                progress_text.insert(tk.END, f"  Отзыв: {feedback_str}\n\n")
        else:
            progress_text.insert(tk.END, "Нет сданных заданий.")

    progress_btn_frame = tk.Frame(progress_frame)
    progress_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(progress_btn_frame, text="Просмотреть прогресс", command=view_progress_dialog).pack(side=tk.LEFT, padx=4)

    # ==== TAB 7: GRADING ====
    grading_frame = ttk.Frame(notebook)
    notebook.add(grading_frame, text="Оценивание")

    # Left: submissions list
    grading_left = ttk.Frame(grading_frame)
    grading_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(grading_left, text="Сданные задания:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    submissions_listbox = tk.Listbox(grading_left, height=20, width=60)
    submissions_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    # Right: grading form
    grading_right = ttk.Frame(grading_frame)
    grading_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(grading_right, text="Детали сдачи:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    
    details_frame = tk.Frame(grading_right)
    details_frame.pack(fill=tk.X, pady=8)
    
    submission_info = tk.Label(details_frame, text="", justify=tk.LEFT, wraplength=500)
    submission_info.pack(anchor=tk.W)

    tk.Label(grading_right, text="Оценка (0-100):", font=("Arial", 9)).pack(anchor=tk.W, pady=(12, 4))
    grade_entry = tk.Entry(grading_right, width=10)
    grade_entry.pack(anchor=tk.W, pady=4)

    tk.Label(grading_right, text="Отзыв:", font=("Arial", 9)).pack(anchor=tk.W, pady=(12, 4))
    feedback_text = tk.Text(grading_right, height=6, width=60)
    feedback_text.pack(fill=tk.BOTH, expand=True, pady=4)

    def refresh_submissions():
        submissions_listbox.delete(0, tk.END)
        students = services.list_users(role="student")
        for s in students:
            enrolls = services.get_enrollments_for_student(s['id'])
            for e in enrolls:
                subs = services.get_submissions_for_enrollment(e['id'])
                for sub in subs:
                    status = "Оценено" if sub.get('grade') is not None else "Ожидает оценки"
                    submissions_listbox.insert(tk.END, f"ID: {sub['id']} | {s['username']} | {status}")

    def on_submission_select(event=None):
        sel = submissions_listbox.curselection()
        if not sel:
            submission_info.config(text="")
            grade_entry.delete(0, tk.END)
            feedback_text.delete("1.0", tk.END)
            return
        sub_line = submissions_listbox.get(sel[0])
        sub_id = int(sub_line.split("|")[0].strip().replace("ID: ", ""))
        
        # Get submission details
        students = services.list_users(role="student")
        for s in students:
            enrolls = services.get_enrollments_for_student(s['id'])
            for e in enrolls:
                subs = services.get_submissions_for_enrollment(e['id'])
                for sub in subs:
                    if sub['id'] == sub_id:
                        info_text = f"ID сдачи: {sub['id']}\n"
                        info_text += f"Студент: {s['username']}\n"
                        info_text += f"Материал ID: {sub['material_id']}\n"
                        info_text += f"Решение: {sub['submission_text']}\n"
                        submission_info.config(text=info_text)
                        grade_entry.delete(0, tk.END)
                        grade_entry.insert(0, str(sub.get('grade') or ""))
                        feedback_text.delete("1.0", tk.END)
                        feedback_text.insert("1.0", sub.get('feedback') or "")
                        return

    submissions_listbox.bind("<<ListboxSelect>>", on_submission_select)

    def save_grade():
        sel = submissions_listbox.curselection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите сдачу")
            return
        sub_line = submissions_listbox.get(sel[0])
        sub_id = int(sub_line.split("|")[0].strip().replace("ID: ", ""))
        
        grade_str = grade_entry.get().strip()
        if not grade_str:
            messagebox.showwarning("Внимание", "Введите оценку")
            return
        
        feedback = feedback_text.get("1.0", tk.END).strip()
        
        try:
            grade = int(grade_str)
            services.grade_submission(sub_id, grade, feedback)
            messagebox.showinfo("OK", f"Оценка сохранена для сдачи {sub_id}")
            refresh_submissions()
            on_submission_select()
        except ValueError:
            messagebox.showerror("Ошибка", "Оценка должна быть числом")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    grading_btn_frame = tk.Frame(grading_frame)
    grading_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(grading_btn_frame, text="Обновить", command=refresh_submissions).pack(side=tk.LEFT, padx=4)
    tk.Button(grading_btn_frame, text="Сохранить оценку", command=save_grade).pack(side=tk.LEFT, padx=4)

    # ==== TAB 8: SUBMISSION (Student submit assignments) ====
    submission_frame = ttk.Frame(notebook)
    notebook.add(submission_frame, text="Сдача заданий")

    # Left: enrollments and materials
    submission_left = ttk.Frame(submission_frame)
    submission_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(submission_left, text="Мои записи (студент):", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    student_enrollments_listbox = tk.Listbox(submission_left, height=10, width=60)
    student_enrollments_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    tk.Label(submission_left, text="Задания в курсе:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    student_materials_listbox = tk.Listbox(submission_left, height=10, width=60)
    student_materials_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    # Right: submission form
    submission_right = ttk.Frame(submission_frame)
    submission_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(submission_right, text="Выберите студента:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    student_combobox = ttk.Combobox(submission_right, state="readonly", width=40)
    student_combobox.pack(anchor=tk.W, pady=4)

    def populate_student_combobox():
        students = services.list_users(role="student")
        student_combobox['values'] = [f"ID: {s['id']} — {s['username']}" for s in students]

    def on_student_select(event=None):
        sel = student_combobox.get()
        if not sel:
            student_enrollments_listbox.delete(0, tk.END)
            student_materials_listbox.delete(0, tk.END)
            return
        student_id = int(sel.split(" ")[1])
        enrolls = services.get_enrollments_for_student(student_id)
        student_enrollments_listbox.delete(0, tk.END)
        student_materials_listbox.delete(0, tk.END)
        for e in enrolls:
            student_enrollments_listbox.insert(tk.END, f"ID: {e['id']} | Курс: {e['course_id']}")

    def on_enrollment_select(event=None):
        sel = student_enrollments_listbox.curselection()
        if not sel:
            student_materials_listbox.delete(0, tk.END)
            return
        enroll_line = student_enrollments_listbox.get(sel[0])
        enrollment_id = int(enroll_line.split("|")[0].strip().replace("ID: ", ""))
        course_id = int(enroll_line.split("|")[1].strip().replace("Курс: ", ""))
        
        # Get all assignments in course
        assignments = []
        lessons = services.get_course_lessons(course_id)
        for l in lessons:
            mats = services.get_lesson_materials(l['id'])
            for m in mats:
                if m['type'] == 'assignment':
                    assignments.append(m)
        
        student_materials_listbox.delete(0, tk.END)
        for a in assignments:
            student_materials_listbox.insert(tk.END, f"ID: {a['id']} — {a['title']}")

    student_combobox.bind("<<ComboboxSelected>>", on_student_select)
    student_enrollments_listbox.bind("<<ListboxSelect>>", on_enrollment_select)

    tk.Label(submission_right, text="Решение:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(12, 4))
    submission_text = tk.Text(submission_right, height=8, width=60)
    submission_text.pack(fill=tk.BOTH, expand=True, pady=4)

    def submit_assignment():
        sel_enroll = student_enrollments_listbox.curselection()
        sel_material = student_materials_listbox.curselection()
        
        if not sel_enroll or not sel_material:
            messagebox.showwarning("Внимание", "Выберите запись и задание")
            return
        
        enroll_line = student_enrollments_listbox.get(sel_enroll[0])
        enrollment_id = int(enroll_line.split("|")[0].strip().replace("ID: ", ""))
        
        material_line = student_materials_listbox.get(sel_material[0])
        material_id = int(material_line.split(" ")[1])
        
        solution = submission_text.get("1.0", tk.END).strip()
        if not solution:
            messagebox.showwarning("Внимание", "Введите решение")
            return
        
        try:
            sid = services.submit_assignment(enrollment_id, material_id, solution)
            messagebox.showinfo("OK", f"Задание сдано: ID сдачи={sid}")
            submission_text.delete("1.0", tk.END)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    submission_btn_frame = tk.Frame(submission_frame)
    submission_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(submission_btn_frame, text="Обновить студентов", command=populate_student_combobox).pack(side=tk.LEFT, padx=4)
    tk.Button(submission_btn_frame, text="Сдать задание", command=submit_assignment).pack(side=tk.LEFT, padx=4)

    populate_student_combobox()

    # ==== TAB 9: LESSON COMPLETION ====
    completion_frame = ttk.Frame(notebook)
    notebook.add(completion_frame, text="Завершение уроков")

    # Left: enrollments
    completion_left = ttk.Frame(completion_frame)
    completion_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(completion_left, text="Мои записи (студент):", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    complete_enrollments_listbox = tk.Listbox(completion_left, height=10, width=60)
    complete_enrollments_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    tk.Label(completion_left, text="Уроки в курсе:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    complete_lessons_listbox = tk.Listbox(completion_left, height=10, width=60)
    complete_lessons_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

    # Right: completion form
    completion_right = ttk.Frame(completion_frame)
    completion_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    tk.Label(completion_right, text="Выберите студента:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
    student_combobox2 = ttk.Combobox(completion_right, state="readonly", width=40)
    student_combobox2.pack(anchor=tk.W, pady=4)

    def populate_student_combobox2():
        students = services.list_users(role="student")
        student_combobox2['values'] = [f"ID: {s['id']} — {s['username']}" for s in students]

    def on_student_select2(event=None):
        sel = student_combobox2.get()
        if not sel:
            complete_enrollments_listbox.delete(0, tk.END)
            complete_lessons_listbox.delete(0, tk.END)
            return
        student_id = int(sel.split(" ")[1])
        enrolls = services.get_enrollments_for_student(student_id)
        complete_enrollments_listbox.delete(0, tk.END)
        complete_lessons_listbox.delete(0, tk.END)
        for e in enrolls:
            complete_enrollments_listbox.insert(tk.END, f"ID: {e['id']} | Курс: {e['course_id']}")

    def on_enrollment_select2(event=None):
        sel = complete_enrollments_listbox.curselection()
        if not sel:
            complete_lessons_listbox.delete(0, tk.END)
            return
        enroll_line = complete_enrollments_listbox.get(sel[0])
        course_id = int(enroll_line.split("|")[1].strip().replace("Курс: ", ""))
        
        lessons = services.get_course_lessons(course_id)
        complete_lessons_listbox.delete(0, tk.END)
        for l in lessons:
            complete_lessons_listbox.insert(tk.END, f"ID: {l['id']} — {l['title']}")

    student_combobox2.bind("<<ComboboxSelected>>", on_student_select2)
    complete_enrollments_listbox.bind("<<ListboxSelect>>", on_enrollment_select2)

    tk.Label(completion_right, text="Статус:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(12, 4))
    status_text = tk.Label(completion_right, text="", wraplength=400)
    status_text.pack(anchor=tk.W)

    def mark_lesson_complete():
        sel_enroll = complete_enrollments_listbox.curselection()
        sel_lesson = complete_lessons_listbox.curselection()
        
        if not sel_enroll or not sel_lesson:
            messagebox.showwarning("Внимание", "Выберите запись и урок")
            return
        
        enroll_line = complete_enrollments_listbox.get(sel_enroll[0])
        enrollment_id = int(enroll_line.split("|")[0].strip().replace("ID: ", ""))
        
        lesson_line = complete_lessons_listbox.get(sel_lesson[0])
        lesson_id = int(lesson_line.split(" ")[1])
        
        try:
            services.mark_lesson_completed(enrollment_id, lesson_id)
            messagebox.showinfo("OK", f"Урок {lesson_id} отмечен как завершённый")
            status_text.config(text=f"Урок ID {lesson_id} завершён")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    completion_btn_frame = tk.Frame(completion_frame)
    completion_btn_frame.pack(fill=tk.X, padx=8, pady=8)
    tk.Button(completion_btn_frame, text="Обновить студентов", command=populate_student_combobox2).pack(side=tk.LEFT, padx=4)
    tk.Button(completion_btn_frame, text="Отметить урок завершённым", command=mark_lesson_complete).pack(side=tk.LEFT, padx=4)

    populate_student_combobox2()

    # Initial refresh
    refresh_courses()
    refresh_lessons()
    refresh_materials()
    refresh_users()
    refresh_enrollments()
    refresh_submissions()
    populate_student_combobox()
    populate_student_combobox2()

    root.mainloop()


if __name__ == "__main__":
    run_gui()
