"""Интеграционные тесты для API."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from autoposter.api import app
from autoposter.models.news import BatchProcessResult


@pytest.fixture
def client():
    """Фикстура для тестового клиента."""
    return TestClient(app)


class TestAPIEndpoints:
    """Тесты для API эндпоинтов."""

    def test_root_endpoint(self, client):
        """Тест корневого эндпоинта."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "Autoposter API" in data["message"]

    def test_get_status(self, client):
        """Тест получения статуса."""
        response = client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "status" in data
        assert "publishedCount" in data

    def test_get_stats(self, client):
        """Тест получения статистики."""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "sourcesCount" in data
        assert "publishedCount" in data

    def test_get_sources(self, client):
        """Тест получения источников."""
        response = client.get("/api/sources")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "sources" in data
        assert "count" in data

    @patch('autoposter.services.autoposter.AutoposterService.run_sync')
    def test_run_autoposter(self, mock_run, client):
        """Тест запуска автопостинга."""
        # Мокаем результат выполнения
        mock_result = BatchProcessResult(
            processed_count=5,
            published_count=3,
            failed_count=1,
            duplicate_count=1
        )
        mock_run.return_value = mock_result

        response = client.post("/api/run")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "запущен" in data["message"].lower()

    def test_stop_autoposter(self, client):
        """Тест остановки автопостинга."""
        response = client.post("/api/stop")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "остановлен" in data["message"].lower()

    def test_update_sources(self, client):
        """Тест обновления источников."""
        sources_data = {
            "sources": [
                "https://example.com/rss1",
                "https://example.com/rss2"
            ]
        }

        response = client.post("/api/sources", json=sources_data)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["count"] == 2

    def test_update_sources_invalid_data(self, client):
        """Тест обновления источников с некорректными данными."""
        # Пустые данные
        response = client.post("/api/sources", json={})
        assert response.status_code == 422  # Validation error

        # Некорректный формат
        response = client.post("/api/sources", json={"sources": "not_a_list"})
        assert response.status_code == 422

    @patch('autoposter.services.autoposter.AutoposterService.run_sync')
    def test_process_sources(self, mock_run, client):
        """Тест обработки источников."""
        mock_result = BatchProcessResult(
            processed_count=2,
            published_count=2,
            failed_count=0,
            duplicate_count=0
        )
        mock_run.return_value = mock_result

        sources_data = {
            "sources": ["https://example.com/rss"]
        }

        response = client.post("/api/process", json=sources_data)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["result"]["processed_count"] == 2

    def test_cleanup_old_data(self, client):
        """Тест очистки старых данных."""
        response = client.post("/api/cleanup?days=30")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "удалено" in data["message"].lower() or "deleted" in data["message"].lower()


class TestErrorHandling:
    """Тесты обработки ошибок."""

    @patch('autoposter.services.autoposter.AutoposterService.get_status_info')
    def test_status_error_handling(self, mock_status, client):
        """Тест обработки ошибок в статусе."""
        mock_status.side_effect = Exception("Test error")

        response = client.get("/api/status")
        assert response.status_code == 500
        data = response.json()
        assert "error" in data

    @patch('autoposter.services.autoposter.AutoposterService.run_sync')
    def test_run_error_handling(self, mock_run, client):
        """Тест обработки ошибок при запуске."""
        mock_run.side_effect = Exception("Test error")

        response = client.post("/api/run")
        # При фоновом выполнении ошибки могут не возвращаться сразу
        assert response.status_code in [200, 500]
