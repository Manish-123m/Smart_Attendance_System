import sqlite3
import bcrypt
from config import Config


def get_db():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            role     TEXT    NOT NULL CHECK(role IN ('admin','teacher','student'))
        )
    ''')

    # Students table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL,
            roll_no      TEXT    UNIQUE NOT NULL,
            branch       TEXT    NOT NULL,
            year         INTEGER NOT NULL,
            qr_code_path TEXT,
            user_id      INTEGER REFERENCES users(id)
        )
    ''')

    # Attendance table
    c.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id),
            subject    TEXT    NOT NULL,
            date       DATE    NOT NULL,
            time       TIME    NOT NULL,
            status     TEXT    NOT NULL DEFAULT 'Present'
        )
    ''')

    # Seed default admin if not exists
    existing = c.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not existing:
        hashed = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode()
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('admin', hashed, 'admin'))
        # Default teacher
        hashed_t = bcrypt.hashpw(b'teacher123', bcrypt.gensalt()).decode()
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('teacher', hashed_t, 'teacher'))

    conn.commit()
    conn.close()
    print("✅ Database initialized!")


# ──────────────────────────────────────────────
# User helpers
# ──────────────────────────────────────────────
def get_user_by_username(username):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return user


def verify_password(plain, hashed):
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ──────────────────────────────────────────────
# Student helpers
# ──────────────────────────────────────────────
def get_all_students():
    conn = get_db()
    rows = conn.execute("SELECT * FROM students ORDER BY name").fetchall()
    conn.close()
    return rows


def get_student_by_id(student_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    conn.close()
    return row


def get_student_by_user_id(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM students WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return row


def add_student(name, roll_no, branch, year, username, password):
    conn = get_db()
    # Create user account for student
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    try:
        conn.execute("INSERT INTO users (username, password, role) VALUES (?,?,?)",
                     (username, hashed, 'student'))
        user_id = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()['id']
        conn.execute(
            "INSERT INTO students (name, roll_no, branch, year, user_id) VALUES (?,?,?,?,?)",
            (name, roll_no, branch, year, user_id)
        )
        conn.commit()
        student_id = conn.execute("SELECT id FROM students WHERE roll_no=?", (roll_no,)).fetchone()['id']
        conn.close()
        return student_id, None
    except sqlite3.IntegrityError as e:
        conn.close()
        return None, str(e)


def update_student_qr(student_id, path):
    conn = get_db()
    conn.execute("UPDATE students SET qr_code_path=? WHERE id=?", (path, student_id))
    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = get_db()
    student = conn.execute("SELECT user_id FROM students WHERE id=?", (student_id,)).fetchone()
    if student:
        conn.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.execute("DELETE FROM users WHERE id=?", (student['user_id'],))
        conn.commit()
    conn.close()


# ──────────────────────────────────────────────
# Attendance helpers
# ──────────────────────────────────────────────
def mark_attendance(student_id, subject, date, time_str):
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM attendance WHERE student_id=? AND date=? AND subject=?",
        (student_id, date, subject)
    ).fetchone()
    if existing:
        conn.close()
        return 'already_marked'
    conn.execute(
        "INSERT INTO attendance (student_id, subject, date, time, status) VALUES (?,?,?,?,?)",
        (student_id, subject, date, time_str, 'Present')
    )
    conn.commit()
    conn.close()
    return 'success'


def get_today_attendance(date, subject):
    conn = get_db()
    rows = conn.execute('''
        SELECT s.name, s.roll_no, s.branch, a.time, a.status
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        WHERE a.date=? AND a.subject=?
        ORDER BY a.time DESC
    ''', (date, subject)).fetchall()
    conn.close()
    return rows


def get_all_subjects():
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT subject FROM attendance ORDER BY subject").fetchall()
    conn.close()
    return [r['subject'] for r in rows]


def get_attendance_report(date_filter=None, subject_filter=None, student_id=None):
    conn = get_db()
    query = '''
        SELECT s.name, s.roll_no, s.branch, a.subject, a.date, a.time, a.status
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        WHERE 1=1
    '''
    params = []
    if date_filter:
        query += " AND a.date=?"
        params.append(date_filter)
    if subject_filter:
        query += " AND a.subject=?"
        params.append(subject_filter)
    if student_id:
        query += " AND a.student_id=?"
        params.append(student_id)
    query += " ORDER BY a.date DESC, a.time DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_attendance_percent(student_id, subject):
    conn = get_db()
    total = conn.execute(
        "SELECT COUNT(DISTINCT date) FROM attendance WHERE subject=?", (subject,)
    ).fetchone()[0]
    present = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE student_id=? AND subject=? AND status='Present'",
        (student_id, subject)
    ).fetchone()[0]
    conn.close()
    if total == 0:
        return 0
    return round((present / total) * 100, 2)


def get_student_subjects(student_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT subject FROM attendance ORDER BY subject"
    ).fetchall()
    conn.close()
    return [r['subject'] for r in rows]
