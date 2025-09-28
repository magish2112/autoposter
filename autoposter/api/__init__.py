"""FastAPI роуты для autoposter."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from ..core.config import config
from ..core.logging import setup_logging
from .routes import api_router


def create_app() -> FastAPI:
    """Создает и настраивает FastAPI приложение."""

    # Настраиваем логирование
    setup_logging(
        level="INFO",
        log_file="logs/app.log",
        json_format=False
    )

    # Создаем приложение
    app = FastAPI(
        title="Autoposter API",
        description="API для системы автоматизированного постинга новостей",
        version="2.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # Настраиваем CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # В продакшене указать конкретные origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Монтируем статические файлы (frontend)
    frontend_path = Path(__file__).parent.parent.parent / "frontend"
    if frontend_path.exists():
        app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

    # Подключаем API роуты
    app.include_router(api_router, prefix="/api")

    # Корневой роут для отдачи index.html
    @app.get("/")
    async def root():
        """Отдает главную страницу."""
        return {"message": "Autoposter API", "version": "2.0.0"}

    return app


# Глобальное приложение
app = create_app()
