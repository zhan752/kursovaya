import sqlite3
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

DB_FILE = "group.db"
RISK_AVG = 3.5  # средний балл ниже этого значения -> группа риска

# ---------- База данных ----------
con = sqlite3.connect(DB_FILE)
con.executescript("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS subjects(
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS grades(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER, subject_id INTEGER, grade INTEGER,
    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(subject_id) REFERENCES subjects(id));
""")
con.commit()


def get_id(table, name):
    con.execute(f"INSERT OR IGNORE INTO {table}(name) VALUES (?)", (name,))
    return con.execute(f"SELECT id FROM {table} WHERE name=?", (name,)).fetchone()[0]


def add_grade(student, subject, grade):
    sid = get_id("students", student)
    subj = get_id("subjects", subject)
    con.execute("INSERT INTO grades(student_id, subject_id, grade) VALUES (?,?,?)",
                (sid, subj, grade))
    con.commit()


# ---------- Окно ----------
root = tk.Tk()
root.title("Система анализа успеваемости учебной группы")
root.geometry("820x560")

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=8, pady=8)

tab_input = ttk.Frame(tabs)
tab_students = ttk.Frame(tabs)
tab_subjects = ttk.Frame(tabs)
tab_edit = ttk.Frame(tabs)
tabs.add(tab_input, text="Ввод данных")
tabs.add(tab_students, text="Рейтинг студентов")
tabs.add(tab_subjects, text="Анализ по предметам")
tabs.add(tab_edit, text="Редактирование")

# ----- Вкладка 1: ввод -----
ttk.Label(tab_input, text="ФИО студента:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
e_student = ttk.Entry(tab_input, width=35)
e_student.grid(row=0, column=1, padx=10)

ttk.Label(tab_input, text="Предмет:").grid(row=1, column=0, sticky="w", padx=10, pady=8)
e_subject = ttk.Entry(tab_input, width=35)
e_subject.grid(row=1, column=1, padx=10)

ttk.Label(tab_input, text="Оценка (2-5):").grid(row=2, column=0, sticky="w", padx=10, pady=8)
c_grade = ttk.Combobox(tab_input, values=[2, 3, 4, 5], width=5, state="readonly")
c_grade.grid(row=2, column=1, sticky="w", padx=10)
c_grade.set(5)


def on_add():
    st, sb, gr = e_student.get().strip(), e_subject.get().strip(), c_grade.get()
    if not st or not sb:
        messagebox.showwarning("Ошибка", "Заполните ФИО и предмет")
        return
    add_grade(st, sb, int(gr))
    e_student.delete(0, tk.END)
    refresh()
    messagebox.showinfo("Готово", "Оценка добавлена")


def on_import():
    path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Все файлы", "*.*")])
    if not path:
        return
    count = 0
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    delim = ";" if ";" in text.split("\n")[0] else ","
    for row in csv.reader(text.splitlines(), delimiter=delim):
        if len(row) < 3:
            continue
        try:
            g = int(row[2])
        except ValueError:
            continue  # пропускаем заголовок и мусор
        if 2 <= g <= 5:
            add_grade(row[0].strip(), row[1].strip(), g)
            count += 1
    refresh()
    messagebox.showinfo("Импорт", f"Загружено оценок: {count}")


ttk.Button(tab_input, text="Добавить оценку", command=on_add).grid(
    row=3, column=1, sticky="w", padx=10, pady=12)
ttk.Button(tab_input, text="Импорт из CSV (студент;предмет;оценка)",
           command=on_import).grid(row=4, column=1, sticky="w", padx=10, pady=4)

# ----- Вкладка 2: рейтинг студентов -----
lbl_total = ttk.Label(tab_students, text="", font=("Arial", 11, "bold"))
lbl_total.pack(anchor="w", padx=10, pady=8)

cols1 = ("place", "name", "avg", "count", "status")
tree1 = ttk.Treeview(tab_students, columns=cols1, show="headings", height=16)
for c, t, w in zip(cols1, ["Место", "ФИО", "Средний балл", "Оценок", "Статус"],
                   [60, 280, 110, 80, 160]):
    tree1.heading(c, text=t)
    tree1.column(c, width=w, anchor="center" if c != "name" else "w")
tree1.tag_configure("risk", background="#ffd6d6")
tree1.pack(fill="both", expand=True, padx=10)


def on_export():
    path = filedialog.asksaveasfilename(defaultextension=".csv",
                                        filetypes=[("CSV", "*.csv")])
    if not path:
        return
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Место", "ФИО", "Средний балл", "Оценок", "Статус"])
        for iid in tree1.get_children():
            w.writerow(tree1.item(iid)["values"])
    messagebox.showinfo("Отчёт", "Рейтинг сохранён")


ttk.Button(tab_students, text="Сохранить рейтинг в CSV", command=on_export).pack(
    anchor="w", padx=10, pady=8)

# ----- Вкладка 3: предметы + график -----
cols2 = ("name", "avg", "count", "quality")
tree2 = ttk.Treeview(tab_subjects, columns=cols2, show="headings", height=6)
for c, t, w in zip(cols2, ["Предмет", "Средний балл", "Оценок", "Качество знаний (4-5), %"],
                   [260, 120, 80, 200]):
    tree2.heading(c, text=t)
    tree2.column(c, width=w, anchor="center" if c != "name" else "w")
tree2.pack(fill="x", padx=10, pady=8)

canvas = tk.Canvas(tab_subjects, height=260, bg="white")
canvas.pack(fill="both", expand=True, padx=10, pady=8)


def draw_chart(data):
    canvas.delete("all")
    canvas.update_idletasks()
    W, H = canvas.winfo_width(), canvas.winfo_height()
    if not data:
        canvas.create_text(W / 2, H / 2, text="Нет данных")
        return
    base, top = H - 40, 30
    canvas.create_text(W / 2, 12, text="Средний балл по предметам", font=("Arial", 10, "bold"))
    canvas.create_line(40, base, W - 10, base)
    step = (W - 60) / len(data)
    for i, (name, avg) in enumerate(data):
        x0 = 50 + i * step
        x1 = x0 + step * 0.6
        y = base - (avg / 5) * (base - top)
        color = "#e57373" if avg < RISK_AVG else "#64b5f6"
        canvas.create_rectangle(x0, y, x1, base, fill=color, outline="")
        canvas.create_text((x0 + x1) / 2, y - 8, text=f"{avg:.2f}")
        canvas.create_text((x0 + x1) / 2, base + 14, text=name[:14])


# ----- Вкладка 4: редактирование и удаление оценок -----
cols3 = ("id", "student", "subject", "grade")
tree3 = ttk.Treeview(tab_edit, columns=cols3, show="headings", height=14)
for c, t, w in zip(cols3, ["№", "ФИО", "Предмет", "Оценка"], [50, 300, 220, 80]):
    tree3.heading(c, text=t)
    tree3.column(c, width=w, anchor="w" if c in ("student", "subject") else "center")
tree3.pack(fill="both", expand=True, padx=10, pady=8)

panel = ttk.Frame(tab_edit)
panel.pack(fill="x", padx=10, pady=8)
ttk.Label(panel, text="Новая оценка:").pack(side="left")
c_new = ttk.Combobox(panel, values=[2, 3, 4, 5], width=5, state="readonly")
c_new.pack(side="left", padx=6)
c_new.set(5)


def selected_grade_id():
    sel = tree3.selection()
    if not sel:
        messagebox.showwarning("Ошибка", "Сначала выберите оценку в таблице")
        return None
    return int(tree3.item(sel[0])["values"][0])


def on_edit():
    gid = selected_grade_id()
    if gid is None:
        return
    con.execute("UPDATE grades SET grade=? WHERE id=?", (int(c_new.get()), gid))
    con.commit()
    refresh()


def on_delete():
    gid = selected_grade_id()
    if gid is None:
        return
    if messagebox.askyesno("Удаление", "Удалить выбранную оценку?"):
        con.execute("DELETE FROM grades WHERE id=?", (gid,))
        con.commit()
        refresh()


ttk.Button(panel, text="Изменить оценку", command=on_edit).pack(side="left", padx=6)
ttk.Button(panel, text="Удалить оценку", command=on_delete).pack(side="left", padx=6)


# ---------- Обновление данных ----------
def refresh():
    for t in (tree1, tree2, tree3):
        t.delete(*t.get_children())

    for row in con.execute("""
        SELECT g.id, s.name, sb.name, g.grade
        FROM grades g
        JOIN students s ON s.id = g.student_id
        JOIN subjects sb ON sb.id = g.subject_id
        ORDER BY s.name, sb.name, g.id"""):
        tree3.insert("", "end", values=row)

    rows = con.execute("""
        SELECT s.name, AVG(g.grade), COUNT(*), MIN(g.grade)
        FROM grades g JOIN students s ON s.id = g.student_id
        GROUP BY s.id ORDER BY AVG(g.grade) DESC""").fetchall()
    for i, (name, avg, cnt, mn) in enumerate(rows, 1):
        risk = avg < RISK_AVG or mn <= 2
        tree1.insert("", "end", values=(i, name, f"{avg:.2f}", cnt,
                                        "Группа риска" if risk else "Норма"),
                     tags=("risk",) if risk else ())

    total = con.execute("SELECT AVG(grade), COUNT(*) FROM grades").fetchone()
    n_st = con.execute("SELECT COUNT(DISTINCT student_id) FROM grades").fetchone()[0]
    if total[0]:
        lbl_total.config(text=f"Студентов: {n_st}   Средний балл группы: {total[0]:.2f}")
    else:
        lbl_total.config(text="Данных пока нет")

    subj = con.execute("""
        SELECT sb.name, AVG(g.grade), COUNT(*),
               100.0 * SUM(g.grade >= 4) / COUNT(*)
        FROM grades g JOIN subjects sb ON sb.id = g.subject_id
        GROUP BY sb.id ORDER BY sb.name""").fetchall()
    for name, avg, cnt, q in subj:
        tree2.insert("", "end", values=(name, f"{avg:.2f}", cnt, f"{q:.0f}"))
    draw_chart([(n, a) for n, a, _, _ in subj])


tabs.bind("<<NotebookTabChanged>>", lambda e: refresh())
refresh()
root.mainloop()
