"""Сервис для публикации новостей в WordPress."""

from typing import List, Optional, Dict, Any
from datetime import datetime
import structlog

from ..models.news import NewsItem, PublicationRecord, BatchProcessResult
from ..clients.wordpress import WordPressClient, WordPressClientError
from ..clients.openrouter import OpenRouterClient, OpenRouterClientError
from ..core.logging import logger


class NewsPublisherError(Exception):
    """Ошибка публикации новостей."""
    pass


class NewsPublisher:
    """Сервис для публикации новостей в WordPress."""

    def __init__(
        self,
        wordpress_client: WordPressClient,
        translator_client: Optional[OpenRouterClient] = None,
        translation_enabled: bool = True
    ):
        """Инициализирует публикатор новостей.

        Args:
            wordpress_client: Клиент WordPress API
            translator_client: Клиент для перевода (опционально)
            translation_enabled: Включен ли перевод
        """
        self.wordpress_client = wordpress_client
        self.translator_client = translator_client
        self.translation_enabled = translation_enabled

    def _translate_content(self, title: str, content: str) -> tuple[str, str]:
        """Переводит заголовок и контент.

        Args:
            title: Заголовок для перевода
            content: Контент для перевода

        Returns:
            Кортеж (переведенный_заголовок, переведенный_контент)
        """
        if not self.translation_enabled or not self.translator_client:
            return title, content

        try:
            logger.info("Перевод новости", title_length=len(title), content_length=len(content))

            translated_title = self.translator_client.translate_text(title)
            translated_content = self.translator_client.translate_text(content)

            logger.info(
                "Перевод завершен",
                original_title_length=len(title),
                translated_title_length=len(translated_title)
            )

            return translated_title, translated_content

        except OpenRouterClientError as e:
            logger.warning("Ошибка перевода, публикуем оригинал", error=str(e))
            return title, content
        except Exception as e:
            logger.error("Непредвиденная ошибка перевода", error=str(e))
            return title, content

    def _upload_featured_image(self, image_url: str) -> Optional[int]:
        """Загружает изображение в WordPress.

        Args:
            image_url: URL изображения

        Returns:
            ID медиа файла или None
        """
        if not image_url:
            return None

        try:
            logger.info("Загрузка изображения для новости", image_url=image_url)
            media_id = self.wordpress_client.upload_media(image_url)

            if media_id:
                logger.info("Изображение загружено успешно", media_id=media_id)
            else:
                logger.warning("Не удалось загрузить изображение", image_url=image_url)

            return media_id

        except WordPressClientError as e:
            logger.error("Ошибка загрузки изображения", image_url=image_url, error=str(e))
            return None

    def publish_news_item(self, news_item: NewsItem) -> Optional[PublicationRecord]:
        """Публикует одну новость.

        Args:
            news_item: Новость для публикации

        Returns:
            Запись о публикации или None при ошибке
        """
        try:
            logger.info(
                "Начало публикации новости",
                title=news_item.title[:50],
                url=str(news_item.url)
            )

            # Переводим контент
            title, content = self._translate_content(news_item.title, news_item.content)

            # Загружаем изображение
            featured_media_id = None
            if news_item.image_url:
                featured_media_id = self._upload_featured_image(str(news_item.image_url))

            # Создаем метаданные
            meta = {
                'source_url': str(news_item.url),
                'original_title': news_item.title,
                'published_at': news_item.published_at.isoformat() if news_item.published_at else None,
            }

            # Публикуем пост
            post_data = self.wordpress_client.create_post(
                title=title,
                content=content,
                status="publish",
                featured_media_id=featured_media_id,
                meta=meta
            )

            # Создаем запись о публикации
            publication = PublicationRecord(
                news_hash=news_item.hash,
                wordpress_post_id=post_data.get("id"),
                wordpress_post_url=post_data.get("link"),
                source_url=news_item.source_url
            )

            logger.info(
                "Новость опубликована успешно",
                post_id=post_data.get("id"),
                post_url=post_data.get("link"),
                title=title[:50]
            )

            return publication

        except WordPressClientError as e:
            logger.error(
                "Ошибка публикации новости",
                title=news_item.title[:50],
                error=str(e)
            )
            return None
        except Exception as e:
            logger.error(
                "Непредвиденная ошибка публикации",
                title=news_item.title[:50],
                error=str(e)
            )
            return None

    def publish_batch(self, news_items: List[NewsItem]) -> BatchProcessResult:
        """Публикует пакет новостей.

        Args:
            news_items: Список новостей для публикации

        Returns:
            Результат пакетной обработки
        """
        result = BatchProcessResult()
        publications = []

        logger.info("Начало пакетной публикации", news_count=len(news_items))

        for news_item in news_items:
            try:
                if news_item.status.name == "DUPLICATE":
                    result.duplicate_count += 1
                    logger.info("Пропуск дубликата", title=news_item.title[:50])
                    continue

                publication = self.publish_news_item(news_item)

                if publication:
                    publications.append(publication)
                    result.published_count += 1
                    logger.info(
                        "Новость опубликована",
                        title=news_item.title[:50],
                        post_id=publication.wordpress_post_id
                    )
                else:
                    result.failed_count += 1
                    result.errors.append(f"Не удалось опубликовать: {news_item.title[:50]}")

                result.processed_count += 1

            except Exception as e:
                result.failed_count += 1
                result.errors.append(f"Ошибка обработки {news_item.title[:50]}: {str(e)}")
                logger.error(
                    "Ошибка в пакетной обработке",
                    title=news_item.title[:50],
                    error=str(e)
                )

        logger.info(
            "Пакетная публикация завершена",
            processed=result.processed_count,
            published=result.published_count,
            failed=result.failed_count,
            duplicates=result.duplicate_count
        )

        return result

    def get_publication_stats(self) -> Dict[str, int]:
        """Получает статистику публикаций.

        Returns:
            Статистика публикаций
        """
        # В будущем можно добавить получение статистики из БД
        # Пока возвращаем пустую статистику
        return {
            "total_published": 0,
            "today_published": 0,
            "failed_today": 0
        }
