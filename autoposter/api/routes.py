"""API роуты для autoposter."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
import structlog

from ..models.api import (
    APIResponse, StatusResponse, StatsResponse,
    SourcesRequest, SourcesResponse, ProcessResponse
)
from ..models.news import RSSSource
from ..services.autoposter import AutoposterService
from ..core.config import config
from ..core.logging import logger

# Создаем роутер
api_router = APIRouter()

# Глобальный сервис автопостинга
autoposter_service = AutoposterService(config)


@api_router.get("/status", response_model=StatusResponse)
async def get_status():
    """Получает статус автопостинга."""
    try:
        status_info = autoposter_service.get_status_info()

        return StatusResponse(
            success=True,
            message="Статус получен",
            publishedCount=status_info["publishedCount"],
            status=status_info["status"],
            logs=status_info["logs"]
        )

    except Exception as e:
        logger.error("Ошибка получения статуса", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка получения статуса: {str(e)}")


@api_router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Получает статистику публикаций."""
    try:
        status_info = autoposter_service.get_status_info()

        return StatsResponse(
            success=True,
            message="Статистика получена",
            sourcesCount=status_info["sourcesCount"],
            publishedCount=status_info["publishedCount"],
            uniqueSourcesUsed=status_info["uniqueSourcesUsed"]
        )

    except Exception as e:
        logger.error("Ошибка получения статистики", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка получения статистики: {str(e)}")


@api_router.post("/run", response_model=ProcessResponse)
async def run_autoposter(background_tasks: BackgroundTasks):
    """Запускает автопостинг."""
    try:
        # Запускаем в фоне
        background_tasks.add_task(run_autoposter_background)

        return ProcessResponse(
            success=True,
            message="Автопостинг запущен в фоне"
        )

    except Exception as e:
        logger.error("Ошибка запуска автопостинга", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка запуска: {str(e)}")


async def run_autoposter_background():
    """Фоновая задача для запуска автопостинга."""
    try:
        logger.info("Запуск автопостинга в фоне")
        result = autoposter_service.run_sync()

        logger.info(
            "Автопостинг завершен",
            processed=result.processed_count,
            published=result.published_count,
            failed=result.failed_count
        )

    except Exception as e:
        logger.error("Ошибка в фоновом автопостинге", error=str(e))


@api_router.post("/stop", response_model=APIResponse)
async def stop_autoposter():
    """Останавливает автопостинг."""
    try:
        autoposter_service.stop()

        return APIResponse(
            success=True,
            message="Автопостинг остановлен"
        )

    except Exception as e:
        logger.error("Ошибка остановки автопостинга", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка остановки: {str(e)}")


@api_router.get("/sources", response_model=SourcesResponse)
async def get_sources():
    """Получает список источников RSS."""
    try:
        # Пока возвращаем дефолтные источники
        sources = autoposter_service._load_default_sources()

        return SourcesResponse(
            success=True,
            message="Источники получены",
            sources=sources,
            count=len(sources)
        )

    except Exception as e:
        logger.error("Ошибка получения источников", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка получения источников: {str(e)}")


@api_router.post("/sources", response_model=SourcesResponse)
async def update_sources(request: SourcesRequest):
    """Обновляет список источников RSS."""
    try:
        # TODO: Реализовать сохранение источников
        logger.info("Обновление источников", urls=[str(url) for url in request.sources])

        # Пока просто возвращаем успех
        sources = [
            RSSSource(url=url, name=f"Source {i+1}", active=True)
            for i, url in enumerate(request.sources)
        ]

        return SourcesResponse(
            success=True,
            message="Источники обновлены",
            sources=sources,
            count=len(sources)
        )

    except Exception as e:
        logger.error("Ошибка обновления источников", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка обновления источников: {str(e)}")


@api_router.post("/process", response_model=ProcessResponse)
async def process_sources(request: Optional[SourcesRequest] = None):
    """Обрабатывает указанные источники."""
    try:
        sources = None
        if request and request.sources:
            sources = [
                RSSSource(url=url, name=f"Source {i+1}", active=True)
                for i, url in enumerate(request.sources)
            ]

        logger.info("Запуск обработки источников", sources_count=len(sources) if sources else 0)

        result = autoposter_service.run_sync(sources)

        return ProcessResponse(
            success=True,
            message="Обработка завершена",
            result=result
        )

    except Exception as e:
        logger.error("Ошибка обработки источников", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")


@api_router.post("/cleanup", response_model=APIResponse)
async def cleanup_old_data(days: int = 30):
    """Очищает старые данные."""
    try:
        deleted_count = autoposter_service.cleanup_old_data(days)

        return APIResponse(
            success=True,
            message=f"Удалено {deleted_count} старых записей"
        )

    except Exception as e:
        logger.error("Ошибка очистки данных", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка очистки: {str(e)}")
