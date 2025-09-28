"""Конфигурация приложения."""

import os
from pathlib import Path
from typing import Optional
from pydantic import ValidationError
from ..models.config import AppConfig, WordPressConfig, OpenRouterConfig


def load_config() -> AppConfig:
    """Загружает конфигурацию из переменных окружения."""
    try:
        # Обязательные параметры WordPress
        wordpress_url = os.getenv("WORDPRESS_URL")
        wordpress_user = os.getenv("WORDPRESS_USER")
        wordpress_app_password = os.getenv("WORDPRESS_APP_PASSWORD")

        if not all([wordpress_url, wordpress_user, wordpress_app_password]):
            raise ValueError("Отсутствуют обязательные переменные окружения для WordPress")

        wordpress_config = WordPressConfig(
            url=wordpress_url,
            username=wordpress_user,
            app_password=wordpress_app_password
        )

        # OpenRouter (опционально)
        openrouter_config = None
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        if openrouter_api_key:
            openrouter_config = OpenRouterConfig(
                api_key=openrouter_api_key,
                model=os.getenv("OPENROUTER_MODEL", "gpt-3.5-turbo")
            )

        # Создаем директорию data если не существует
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)

        config = AppConfig(
            wordpress=wordpress_config,
            openrouter=openrouter_config,
            secret_key=os.getenv("SECRET_KEY", "change_this_secret"),
            debug=os.getenv("DEBUG", "false").lower() in ("true", "1", "yes"),
            sources_file=os.getenv("SOURCES_FILE", "data/sources.json"),
            publications_file=os.getenv("PUBLICATIONS_FILE", "data/publications.json"),
            processed_hashes_file=os.getenv("PROCESSED_HASHES_FILE", "data/processed_hashes.db"),
            max_news_per_source=int(os.getenv("MAX_NEWS_PER_SOURCE", "10")),
            use_puppeteer=os.getenv("USE_PUPPETEER", "false").lower() in ("true", "1", "yes"),
            translation_enabled=os.getenv("TRANSLATION_ENABLED", "true").lower() in ("true", "1", "yes"),
            max_retries=int(os.getenv("MAX_RETRIES", "3")),
            retry_delay=float(os.getenv("RETRY_DELAY", "1.0"))
        )

        return config

    except ValidationError as e:
        raise ValueError(f"Ошибка валидации конфигурации: {e}")
    except Exception as e:
        raise ValueError(f"Ошибка загрузки конфигурации: {e}")


# Глобальная конфигурация
config = load_config()
