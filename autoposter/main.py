#!/usr/bin/env python3
"""Точка входа для autoposter."""

import uvicorn
import argparse
from pathlib import Path

from .api import app
from .core.logging import setup_logging
from .core.config import config


def main():
    """Основная функция запуска приложения."""
    parser = argparse.ArgumentParser(description="Autoposter - система автоматизированного постинга новостей")
    parser.add_argument("--host", default="0.0.0.0", help="Host для запуска сервера")
    parser.add_argument("--port", type=int, default=8000, help="Port для запуска сервера")
    parser.add_argument("--reload", action="store_true", help="Включить авто-перезагрузку при изменении кода")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"], help="Уровень логирования")

    args = parser.parse_args()

    # Настраиваем логирование
    setup_logging(
        level=args.log_level,
        log_file="logs/app.log",
        json_format=False
    )

    print("🚀 Запуск Autoposter API..."    print(f"📍 Host: {args.host}")
    print(f"📍 Port: {args.port}")
    print(f"📍 Docs: http://{args.host}:{args.port}/docs")
    print(f"📍 ReDoc: http://{args.host}:{args.port}/redoc")

    # Создаем директории если не существуют
    Path("logs").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)

    # Запускаем сервер
    uvicorn.run(
        "autoposter.api:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level=args.log_level.lower()
    )


if __name__ == "__main__":
    main()
