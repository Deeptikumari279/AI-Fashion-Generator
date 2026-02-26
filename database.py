import sqlite3

def init_db():
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT DEFAULT 'user'
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        prompt TEXT,
        design TEXT,
        image_path TEXT
    )
    """)

    conn.commit()
    conn.close()


def add_user(username, password, role="user"):
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("INSERT INTO users (username, password, role) VALUES (?,?,?)",
              (username, password, role))
    conn.commit()
    conn.close()


def check_user(username, password):
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("SELECT username, role FROM users WHERE username=? AND password=?",
              (username, password))
    user = c.fetchone()
    conn.close()
    return user


def save_history(username, prompt, design, image_path):
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("INSERT INTO history (username, prompt, design, image_path) VALUES (?,?,?,?)",
              (username, prompt, design, image_path))
    conn.commit()
    conn.close()


def get_history(username):
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("SELECT prompt, design, image_path FROM history WHERE username=?",
              (username,))
    data = c.fetchall()
    conn.close()
    return data


def get_all_users():
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("SELECT username, role FROM users")
    data = c.fetchall()
    conn.close()
    return data


def get_usage_data():
    conn = sqlite3.connect("fashion.db")
    c = conn.cursor()
    c.execute("SELECT username, COUNT(*) FROM history GROUP BY username")
    data = c.fetchall()
    conn.close()
    return data