import sqlite3
import os

# Определяем путь к базе данных в каталоге data
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "publications.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS publications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT UNIQUE,
        title TEXT,
        published_at TEXT,
        source TEXT,
        category TEXT
    )
    """)
    conn.commit()
    conn.close()


def add_publication(url, title, published_at, source, category):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO publications (url, title, published_at, source, category) VALUES (?, ?, ?, ?, ?)",
                (url, title, published_at, source, category))
    conn.commit()
    conn.close()


def publication_exists(url):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM publications WHERE url = ?", (url,))
    result = cur.fetchone()
    conn.close()
    return result is not None


def get_publications_count():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM publications")
    count = cur.fetchone()[0]
    conn.close()
    return count


def get_unique_sources_count():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(DISTINCT source) FROM publications")
    count = cur.fetchone()[0]
    conn.close()
    return count 