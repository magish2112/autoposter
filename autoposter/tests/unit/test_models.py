"""Unit-тесты для моделей."""

import pytest
from pydantic import ValidationError
from autoposter.models.news import NewsItem, PublicationRecord, RSSSource, NewsStatus
from autoposter.models.config import WordPressConfig, OpenRouterConfig, AppConfig


class TestNewsModels:
    """Тесты для моделей новостей."""

    def test_news_item_creation(self):
        """Тест создания объекта новости."""
        news = NewsItem(
            title="Test Title",
            content="Test content",
            url="https://example.com/article",
            source_url="https://example.com/rss",
            hash="test_hash_123"
        )

        assert news.title == "Test Title"
        assert news.content == "Test content"
        assert str(news.url) == "https://example.com/article"
        assert news.status == NewsStatus.PENDING

    def test_news_item_validation(self):
        """Тест валидации модели новости."""
        # Пустой заголовок должен вызвать ошибку
        with pytest.raises(ValidationError):
            NewsItem(
                title="",
                content="Test content",
                url="https://example.com/article",
                source_url="https://example.com/rss",
                hash="test_hash"
            )

    def test_publication_record(self):
        """Тест модели записи о публикации."""
        record = PublicationRecord(
            news_hash="test_hash",
            wordpress_post_id=123,
            wordpress_post_url="https://wordpress.com/post/123",
            source_url="https://example.com/rss"
        )

        assert record.news_hash == "test_hash"
        assert record.wordpress_post_id == 123

    def test_rss_source(self):
        """Тест модели RSS источника."""
        source = RSSSource(
            url="https://example.com/rss",
            name="Test Source",
            active=True
        )

        assert source.name == "Test Source"
        assert source.active is True


class TestConfigModels:
    """Тесты для моделей конфигурации."""

    def test_wordpress_config(self):
        """Тест конфигурации WordPress."""
        config = WordPressConfig(
            url="https://example.com",
            username="testuser",
            app_password="testpass"
        )

        assert config.url.host == "example.com"
        assert config.username == "testuser"

    def test_openrouter_config(self):
        """Тест конфигурации OpenRouter."""
        config = OpenRouterConfig(
            api_key="test_key",
            model="gpt-4"
        )

        assert config.model == "gpt-4"

    def test_app_config(self):
        """Тест основной конфигурации приложения."""
        wp_config = WordPressConfig(
            url="https://example.com",
            username="user",
            app_password="pass"
        )

        app_config = AppConfig(
            wordpress=wp_config,
            secret_key="secret",
            debug=False
        )

        assert app_config.debug is False
        assert app_config.max_retries == 3
