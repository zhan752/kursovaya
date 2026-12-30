-- ============================================
-- База данных: Успеваемость учебной группы
-- ============================================

-- Таблица 1: студенты
CREATE TABLE IF NOT EXISTS students (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,  -- номер студента (ставится сам)
    name TEXT UNIQUE                         -- ФИО (не повторяется)
);

-- Таблица 2: предметы
CREATE TABLE IF NOT EXISTS subjects (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,  -- номер предмета
    name TEXT UNIQUE                         -- название предмета
);

-- Таблица 3: оценки (связывает студента и предмет)
CREATE TABLE IF NOT EXISTS grades (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,   -- какой студент (номер из таблицы students)
    subject_id INTEGER,   -- какой предмет (номер из таблицы subjects)
    grade      INTEGER,   -- оценка от 2 до 5
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

-- ---------- Тестовые данные ----------
INSERT OR IGNORE INTO students (name) VALUES
    ('Иванов Иван'), ('Петров Пётр'), ('Сидорова Анна'), ('Кузнецов Олег'),
    ('Смирнова Мария'), ('Попов Дмитрий'), ('Волкова Елена'), ('Орлов Артём');

INSERT OR IGNORE INTO subjects (name) VALUES
    ('Математика'), ('Физика'), ('Информатика'), ('История'), ('Английский');

-- Оценки: (номер студента, номер предмета, оценка)
INSERT INTO grades (student_id, subject_id, grade) VALUES
    (1,1,5),(1,2,4),(1,3,5),(1,4,5),(1,5,4),
    (2,1,3),(2,2,2),(2,3,3),(2,4,3),(2,5,4),
    (3,1,5),(3,2,5),(3,3,5),(3,4,4),(3,5,5),
    (4,1,4),(4,2,3),(4,3,4),(4,4,3),(4,5,3),
    (5,1,4),(5,2,4),(5,3,5),(5,4,5),(5,5,5),
    (6,1,2),(6,2,3),(6,3,3),(6,4,2),(6,5,3),
    (7,1,5),(7,2,4),(7,3,4),(7,4,5),(7,5,5),
    (8,1,3),(8,2,4),(8,3,4),(8,4,3),(8,5,4);

-- ---------- Полезные запросы (для записки и проверки) ----------

-- 1. Средний балл каждого студента (от лучшего к худшему)
-- SELECT s.name, ROUND(AVG(g.grade), 2) AS средний
-- FROM grades g JOIN students s ON s.id = g.student_id
-- GROUP BY s.id ORDER BY средний DESC;

-- 2. Средний балл по каждому предмету
-- SELECT sb.name, ROUND(AVG(g.grade), 2) AS средний
-- FROM grades g JOIN subjects sb ON sb.id = g.subject_id
-- GROUP BY sb.id;

-- 3. Кто получил двойки
-- SELECT s.name, sb.name, g.grade
-- FROM grades g
-- JOIN students s ON s.id = g.student_id
-- JOIN subjects sb ON sb.id = g.subject_id
-- WHERE g.grade = 2;
