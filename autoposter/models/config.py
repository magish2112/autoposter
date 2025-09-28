"""Модели конфигурации приложения."""

from pydantic import BaseModel, Field, HttpUrl, SecretStr
from typing import Optional


class WordPressConfig(BaseModel):
    """Конфигурация WordPress."""
    url: HttpUrl = Field(..., description="URL WordPress сайта")
    username: str = Field(..., description="Имя пользователя WordPress")
    app_password: SecretStr = Field(..., description="Пароль приложения WordPress")


class OpenRouterConfig(BaseModel):
    """Конфигурация OpenRouter API."""
    api_key: SecretStr = Field(..., description="API ключ OpenRouter")
    model: str = Field(default="gpt-3.5-turbo", description="Модель для перевода")


class AppConfig(BaseModel):
    """Основная конфигурация приложения."""
    wordpress: WordPressConfig
    openrouter: Optional[OpenRouterConfig] = None

    # Настройки приложения
    secret_key: SecretStr = Field(..., description="Секретный ключ для JWT")
    debug: bool = Field(default=False, description="Режим отладки")

    # Пути к файлам
    sources_file: str = Field(default="data/sources.json", description="Файл с источниками RSS")
    publications_file: str = Field(default="data/publications.json", description="Файл с публикациями")
    processed_hashes_file: str = Field(default="data/processed_hashes.db", description="База хэшей обработанных новостей")

    # Настройки обработки
    max_news_per_source: int = Field(default=10, description="Максимум новостей на источник")
    use_puppeteer: bool = Field(default=False, description="Использовать Puppeteer для динамических страниц")
    translation_enabled: bool = Field(default=True, description="Включить перевод новостей")

    # Retry настройки
    max_retries: int = Field(default=3, description="Максимум попыток")
    retry_delay: float = Field(default=1.0, description="Задержка между попытками в секундах")

    class Config:
        """Конфигурация Pydantic."""
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value(),
        }
