"""Модели данных для autoposter."""

from .news import NewsItem, PublicationRecord, RSSSource, NewsStatus, BatchProcessResult
from .config import AppConfig, WordPressConfig, OpenRouterConfig
from .api import APIResponse, StatusResponse, StatsResponse, SourcesRequest, SourcesResponse, ProcessResponse, PublicationsResponse

__all__ = [
    # News models
    "NewsItem",
    "PublicationRecord",
    "RSSSource",
    "NewsStatus",
    "BatchProcessResult",

    # Config models
    "AppConfig",
    "WordPressConfig",
    "OpenRouterConfig",

    # API models
    "APIResponse",
    "StatusResponse",
    "StatsResponse",
    "SourcesRequest",
    "SourcesResponse",
    "ProcessResponse",
    "PublicationsResponse",
]
