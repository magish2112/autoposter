"""Модели для новостей и публикаций."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, HttpUrl
from enum import Enum


class NewsStatus(str, Enum):
    """Статус новости."""
    PENDING = "pending"
    PROCESSING = "processing"
    PUBLISHED = "published"
    FAILED = "failed"
    DUPLICATE = "duplicate"


class NewsItem(BaseModel):
    """Модель новости."""
    title: str = Field(..., min_length=1, description="Заголовок новости")
    content: str = Field(..., description="Полный контент новости")
    url: HttpUrl = Field(..., description="URL новости")
    source_url: HttpUrl = Field(..., description="URL источника RSS")
    published_at: Optional[datetime] = Field(None, description="Дата публикации")
    image_url: Optional[HttpUrl] = Field(None, description="URL изображения")
    hash: str = Field(..., description="Хэш для защиты от дубликатов")
    status: NewsStatus = Field(default=NewsStatus.PENDING, description="Статус новости")

    class Config:
        """Конфигурация Pydantic."""
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }


class PublicationRecord(BaseModel):
    """Модель записи о публикации."""
    news_hash: str = Field(..., description="Хэш новости")
    wordpress_post_id: Optional[int] = Field(None, description="ID поста в WordPress")
    wordpress_post_url: Optional[HttpUrl] = Field(None, description="URL поста в WordPress")
    published_at: datetime = Field(default_factory=datetime.now, description="Время публикации")
    source_url: HttpUrl = Field(..., description="URL источника")


class RSSSource(BaseModel):
    """Модель RSS источника."""
    url: HttpUrl = Field(..., description="URL RSS ленты")
    name: str = Field(..., min_length=1, description="Название источника")
    active: bool = Field(default=True, description="Активен ли источник")
    last_fetched: Optional[datetime] = Field(None, description="Последнее время получения")


class BatchProcessResult(BaseModel):
    """Результат пакетной обработки новостей."""
    processed_count: int = Field(default=0, description="Количество обработанных новостей")
    published_count: int = Field(default=0, description="Количество опубликованных новостей")
    failed_count: int = Field(default=0, description="Количество неудачных публикаций")
    duplicate_count: int = Field(default=0, description="Количество дубликатов")
    errors: List[str] = Field(default_factory=list, description="Список ошибок")
