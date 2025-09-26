import sqlite3
import os

# Определяем путь к файлу базы данных автопостера
DB_FILE = os.path.join(os.path.dirname(__file__), "processed_news.db")


def get_connection():
    """Возвращает соединение с SQLite базой данных."""
    return sqlite3.connect(DB_FILE)


def initialize_db():
    """Инициализирует базу данных, создавая таблицу для URL обработанных новостей, если она еще не создана."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS processed_news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def is_url_processed(url):
    """
    Проверяет, был ли данный URL уже обработан.
    Возвращает True, если URL найден в базе, иначе False.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM processed_news WHERE url = ?", (url,))
    result = cursor.fetchone()
    conn.close()
    return result is not None


def mark_url_as_processed(url):
    """
    Добавляет URL обработанной новости в базу данных.
    Если URL уже существует, то исключение будет подавлено.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO processed_news (url) VALUES (?)", (url,))
        conn.commit()
    except sqlite3.IntegrityError:
        # URL уже существует
        pass
    finally:
        conn.close()


# Автоматическая инициализация базы данных при импорте данного модуля
initialize_db() 