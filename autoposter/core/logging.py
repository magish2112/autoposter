"""Настройка структурного логирования."""

import sys
from pathlib import Path
from typing import Optional
import structlog
from structlog.stdlib import LoggerFactory
from structlog.processors import JSONRenderer
import logging


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = "logs/app.log",
    json_format: bool = False
) -> None:
    """Настраивает структурное логирование."""

    # Создаем директорию для логов
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(exist_ok=True)

    # Настраиваем стандартный logging
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            *(logging.FileHandler(log_file) for _ in [None] if log_file)
        ]
    )

    # Настраиваем structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    if json_format:
        processors.append(JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer(colors=True))

    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


# Глобальный логгер
logger = structlog.get_logger(__name__)
