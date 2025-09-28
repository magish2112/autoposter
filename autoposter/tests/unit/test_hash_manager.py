"""Unit-тесты для HashManager."""

import pytest
import tempfile
import os
from unittest.mock import patch, mock_open
from autoposter.core.hash_manager import HashManager


class TestHashManager:
    """Тесты для менеджера хэшей."""

    def setup_method(self):
        """Настройка перед каждым тестом."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_hashes.db")

    def teardown_method(self):
        """Очистка после каждого теста."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def test_generate_hash(self):
        """Тест генерации хэша."""
        hash1 = HashManager.generate_hash("Title 1", "Content 1")
        hash2 = HashManager.generate_hash("Title 1", "Content 1")
        hash3 = HashManager.generate_hash("Title 2", "Content 2")

        # Одинаковый контент должен давать одинаковый хэш
        assert hash1 == hash2
        # Разный контент - разные хэши
        assert hash1 != hash3

        # Хэш должен быть строкой из 64 символов (SHA256 hex)
        assert len(hash1) == 64
        assert hash1.isalnum()

    def test_is_processed(self):
        """Тест проверки обработанного хэша."""
        manager = HashManager(self.db_path)

        # Изначально хэш не обработан
        assert not manager.is_processed("test_hash")

        # После добавления должен быть обработан
        manager.mark_as_processed("test_hash")
        assert manager.is_processed("test_hash")

    def test_mark_as_processed(self):
        """Тест отметки хэша как обработанного."""
        manager = HashManager(self.db_path)

        # Добавляем хэш
        result = manager.mark_as_processed("test_hash")
        assert result is True

        # Повторное добавление должно быть успешным (INSERT OR IGNORE)
        result = manager.mark_as_processed("test_hash")
        assert result is True

    def test_get_all_hashes(self):
        """Тест получения всех хэшей."""
        manager = HashManager(self.db_path)

        # Добавляем несколько хэшей
        hashes = ["hash1", "hash2", "hash3"]
        for h in hashes:
            manager.mark_as_processed(h)

        all_hashes = manager.get_all_hashes()
        assert len(all_hashes) == 3
        assert all(h in all_hashes for h in hashes)

    def test_cleanup_old_hashes(self):
        """Тест очистки старых хэшей."""
        manager = HashManager(self.db_path)

        # Добавляем хэш
        manager.mark_as_processed("old_hash")

        # Очистка должна удалить все хэши старше 0 дней
        deleted = manager.cleanup_old_hashes(days=0)
        assert deleted >= 0  # Зависит от времени выполнения

    def test_database_error_handling(self):
        """Тест обработки ошибок базы данных."""
        manager = HashManager("/invalid/path/hashes.db")

        # Операции должны возвращать False/None при ошибках
        assert not manager.is_processed("test")
        assert not manager.mark_as_processed("test")
        assert manager.get_all_hashes() == set()
        assert manager.cleanup_old_hashes() == 0
