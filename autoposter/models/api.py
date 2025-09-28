"""Модели для API запросов и ответов."""

from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional
from .news import RSSSource, BatchProcessResult, PublicationRecord


class APIResponse(BaseModel):
    """Базовый ответ API."""
    success: bool = Field(..., description="Успешность операции")
    message: str = Field(..., description="Сообщение")


class StatusResponse(APIResponse):
    """Ответ на запрос статуса."""
    published_count: int = Field(..., description="Количество опубликованных постов")
    status: str = Field(..., description="Текущий статус автопостинга")
    logs: List[str] = Field(default_factory=list, description="Последние логи")


class StatsResponse(APIResponse):
    """Ответ на запрос статистики."""
    sources_count: int = Field(..., description="Количество источников")
    published_count: int = Field(..., description="Количество публикаций")
    unique_sources_used: int = Field(..., description="Количество уникальных использованных источников")


class SourcesRequest(BaseModel):
    """Запрос на обновление источников."""
    sources: List[HttpUrl] = Field(..., description="Список URL источников")


class SourcesResponse(APIResponse):
    """Ответ с источниками."""
    sources: List[RSSSource] = Field(..., description="Список источников")
    count: int = Field(..., description="Количество источников")


class ProcessResponse(APIResponse):
    """Ответ на запрос обработки."""
    result: Optional[BatchProcessResult] = Field(None, description="Результат обработки")


class PublicationsResponse(APIResponse):
    """Ответ с публикациями."""
    publications: List[PublicationRecord] = Field(..., description="Список публикаций")
    count: int = Field(..., description="Количество публикаций")
