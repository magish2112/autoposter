"""Менеджер хэшей для защиты от дубликатов."""

import hashlib
import sqlite3
from pathlib import Path
from typing import Set, Optional
from contextlib import contextmanager
import structlog

from ..core.logging import logger


class HashManager:
    """Менеджер для работы с хэшами обработанных новостей."""

    def __init__(self, db_path: str = "data/processed_hashes.db"):
        """Инициализирует менеджер хэшей.

        Args:
            db_path: Путь к базе данных SQLite
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Инициализирует базу данных."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS processed_hashes (
                    hash TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    @contextmanager
    def _get_connection(self):
        """Контекстный менеджер для соединения с БД."""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    @staticmethod
    def generate_hash(title: str, content: str) -> str:
        """Генерирует хэш для новости на основе заголовка и контента.

        Args:
            title: Заголовок новости
            content: Контент новости

        Returns:
            SHA256 хэш строки title+content
        """
        combined = f"{title.strip()}{content.strip()}"
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()

    def is_processed(self, news_hash: str) -> bool:
        """Проверяет, была ли новость уже обработана.

        Args:
            news_hash: Хэш новости

        Returns:
            True если новость уже обработана
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT 1 FROM processed_hashes WHERE hash = ?",
                    (news_hash,)
                )
                return cursor.fetchone() is not None
        except Exception as e:
            logger.error("Ошибка проверки хэша", hash=news_hash, error=str(e))
            return False

    def mark_as_processed(self, news_hash: str) -> bool:
        """Отмечает новость как обработанную.

        Args:
            news_hash: Хэш новости

        Returns:
            True если успешно отмечено
        """
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO processed_hashes (hash) VALUES (?)",
                    (news_hash,)
                )
                conn.commit()
                return True
        except Exception as e:
            logger.error("Ошибка сохранения хэша", hash=news_hash, error=str(e))
            return False

    def get_all_hashes(self) -> Set[str]:
        """Получает все обработанные хэши.

        Returns:
            Множество всех хэшей
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT hash FROM processed_hashes")
                return {row[0] for row in cursor.fetchall()}
        except Exception as e:
            logger.error("Ошибка получения хэшей", error=str(e))
            return set()

    def cleanup_old_hashes(self, days: int = 30) -> int:
        """Удаляет старые хэши (старше N дней).

        Args:
            days: Количество дней для хранения

        Returns:
            Количество удаленных записей
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    DELETE FROM processed_hashes
                    WHERE created_at < datetime('now', '-{} days')
                """.format(days))
                deleted_count = cursor.rowcount
                conn.commit()
                logger.info("Удалены старые хэши", count=deleted_count, days=days)
                return deleted_count
        except Exception as e:
            logger.error("Ошибка очистки хэшей", error=str(e))
            return 0
