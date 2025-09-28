"""Основной сервис автопостинга."""

import asyncio
from typing import List, Optional
from datetime import datetime
import structlog

from ..models.news import NewsItem, RSSSource, BatchProcessResult
from ..models.config import AppConfig
from ..core.hash_manager import HashManager
from ..services.rss_collector import RSSCollector
from ..services.news_publisher import NewsPublisher
from ..clients.wordpress import WordPressClient
from ..clients.openrouter import OpenRouterClient
from ..core.logging import logger


class AutoposterService:
    """Основной сервис автопостинга."""

    def __init__(self, config: AppConfig):
        """Инициализирует сервис автопостинга.

        Args:
            config: Конфигурация приложения
        """
        self.config = config
        self.hash_manager = HashManager(config.processed_hashes_file)

        # Инициализируем клиентов
        self.wordpress_client = WordPressClient(config.wordpress)

        self.translator_client = None
        if config.openrouter and config.translation_enabled:
            self.translator_client = OpenRouterClient(config.openrouter)

        # Инициализируем сервисы
        self.rss_collector = RSSCollector(
            hash_manager=self.hash_manager,
            use_puppeteer=config.use_puppeteer,
            max_news_per_source=config.max_news_per_source
        )

        self.news_publisher = NewsPublisher(
            wordpress_client=self.wordpress_client,
            translator_client=self.translator_client,
            translation_enabled=config.translation_enabled
        )

        self._running = False

    def is_running(self) -> bool:
        """Проверяет, работает ли автопостинг.

        Returns:
            True если работает
        """
        return self._running

    def stop(self) -> None:
        """Останавливает автопостинг."""
        self._running = False
        logger.info("Автопостинг остановлен")

    async def run_once(self, sources: Optional[List[RSSSource]] = None) -> BatchProcessResult:
        """Выполняет один цикл автопостинга.

        Args:
            sources: Список источников (если None, будет использован дефолтный)

        Returns:
            Результат обработки
        """
        try:
            logger.info("Начало цикла автопостинга")

            # Если источники не переданы, используем дефолтные
            if sources is None:
                sources = self._load_default_sources()

            # Собираем новости
            logger.info("Сбор новостей из источников", sources_count=len(sources))
            news_items = self.rss_collector.collect_from_sources(sources)

            if not news_items:
                logger.info("Новости не найдены")
                return BatchProcessResult()

            # Фильтруем дубликаты (уже отфильтрованы в коллекторе)
            # Публикуем новости
            logger.info("Публикация новостей", news_count=len(news_items))
            result = self.news_publisher.publish_batch(news_items)

            logger.info(
                "Цикл автопостинга завершен",
                processed=result.processed_count,
                published=result.published_count,
                failed=result.failed_count
            )

            return result

        except Exception as e:
            logger.error("Ошибка в цикле автопостинга", error=str(e))
            return BatchProcessResult(errors=[str(e)])

    def run_sync(self, sources: Optional[List[RSSSource]] = None) -> BatchProcessResult:
        """Синхронная версия запуска автопостинга.

        Args:
            sources: Список источников

        Returns:
            Результат обработки
        """
        try:
            # Создаем event loop если его нет
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # Если loop уже запущен, используем thread-safe подход
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(asyncio.run, self.run_once(sources))
                        return future.result()
                else:
                    return loop.run_until_complete(self.run_once(sources))
            except RuntimeError:
                # Нет event loop, создаем новый
                return asyncio.run(self.run_once(sources))
        except Exception as e:
            logger.error("Ошибка синхронного запуска", error=str(e))
            return BatchProcessResult(errors=[str(e)])

    def _load_default_sources(self) -> List[RSSSource]:
        """Загружает дефолтные источники RSS.

        Returns:
            Список источников
        """
        # Пока возвращаем пустой список, в будущем можно добавить загрузку из файла
        default_sources = [
            RSSSource(
                url="https://techcrunch.com/feed/",
                name="TechCrunch",
                active=True
            ),
            RSSSource(
                url="https://www.theverge.com/rss/index.xml",
                name="The Verge",
                active=True
            ),
            RSSSource(
                url="https://www.wired.com/feed/category/science/latest/rss",
                name="Wired Science",
                active=True
            )
        ]

        logger.info("Загружены дефолтные источники", count=len(default_sources))
        return default_sources

    def get_status_info(self) -> dict:
        """Получает информацию о статусе автопостинга.

        Returns:
            Информация о статусе
        """
        # Получаем последние логи (пока заглушка)
        logs = ["Автопостинг инициализирован"]

        # Получаем статистику публикаций
        pub_stats = self.news_publisher.get_publication_stats()

        return {
            "status": "Запущен" if self._running else "Остановлен",
            "logs": logs,
            "publishedCount": pub_stats.get("total_published", 0),
            "sourcesCount": len(self._load_default_sources()),
            "uniqueSourcesUsed": 0  # TODO: реализовать подсчет уникальных источников
        }

    def cleanup_old_data(self, days: int = 30) -> int:
        """Очищает старые данные.

        Args:
            days: Количество дней для хранения

        Returns:
            Количество удаленных записей
        """
        return self.hash_manager.cleanup_old_hashes(days)
