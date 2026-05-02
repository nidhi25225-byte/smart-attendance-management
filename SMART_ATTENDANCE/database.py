import sqlite3

def create_tables():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # STUDENTS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        reg_no TEXT
    )
    """)

    # ATTENDANCE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        reg_no TEXT,
        date TEXT,
        time TEXT
    )
    """)

    # USERS (LOGIN)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()


# -------- USERS --------
def add_user(username, password):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()


def check_user(username, password):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result


# -------- STUDENTS --------
def insert_student(name, reg_no):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, reg_no) VALUES (?, ?)", (name.lower(), reg_no))
    conn.commit()
    conn.close()


def get_student(name):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE name=?", (name,))
    result = cursor.fetchone()
    conn.close()
    return result


# -------- ATTENDANCE --------
def mark_attendance(name, reg_no, date, time):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance WHERE name=? AND date=?", (name, date))
    result = cursor.fetchone()

    if result is None:
        cursor.execute(
            "INSERT INTO attendance (name, reg_no, date, time) VALUES (?, ?, ?, ?)",
            (name, reg_no, date, time)
        )
        conn.commit()
        conn.close()
        return "marked"
    else:
        conn.close()
        return "already"


# -------- INIT --------
if __name__ == "__main__":
    create_tables()
    print("Database Ready")