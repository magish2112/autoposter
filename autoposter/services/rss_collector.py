"""Сервис для сбора новостей из RSS источников."""

import feedparser
import requests
from typing import List, Optional, Dict, Any
from datetime import datetime
from urllib.parse import urljoin
import asyncio
from pyppeteer import launch
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import structlog
from bs4 import BeautifulSoup

from ..models.news import NewsItem, RSSSource
from ..core.logging import logger
from ..core.hash_manager import HashManager


class RSSCollectorError(Exception):
    """Ошибка сбора RSS."""
    pass


class RSSCollector:
    """Сервис для сбора новостей из RSS источников."""

    def __init__(
        self,
        hash_manager: HashManager,
        use_puppeteer: bool = False,
        max_news_per_source: int = 10,
        timeout: int = 30
    ):
        """Инициализирует коллектор RSS.

        Args:
            hash_manager: Менеджер хэшей для проверки дубликатов
            use_puppeteer: Использовать Puppeteer для динамических страниц
            max_news_per_source: Максимум новостей на источник
            timeout: Таймаут запросов в секундах
        """
        self.hash_manager = hash_manager
        self.use_puppeteer = use_puppeteer
        self.max_news_per_source = max_news_per_source
        self.timeout = timeout

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(requests.RequestException),
        reraise=True
    )
    def _fetch_rss_feed(self, url: str) -> Optional[feedparser.FeedParserDict]:
        """Получает и парсит RSS ленту.

        Args:
            url: URL RSS ленты

        Returns:
            Распарсенная RSS лента или None
        """
        try:
            logger.info("Получение RSS ленты", url=url)
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()

            feed = feedparser.parse(response.content)

            if feed.get('bozo', 0) == 1:
                logger.warning("RSS лента содержит ошибки", url=url, error=str(feed.get('bozo_exception')))

            return feed

        except requests.RequestException as e:
            logger.error("Ошибка получения RSS", url=url, error=str(e))
            raise
        except Exception as e:
            logger.error("Ошибка парсинга RSS", url=url, error=str(e))
            return None

    async def _fetch_with_puppeteer(self, url: str) -> str:
        """Получает контент страницы с помощью Puppeteer.

        Args:
            url: URL страницы

        Returns:
            HTML контент страницы
        """
        browser = await launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-accelerated-2d-canvas",
                "--no-first-run",
                "--no-zygote",
                "--single-process",
                "--disable-gpu"
            ]
        )

        try:
            page = await browser.newPage()
            await page.setUserAgent('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')

            await page.goto(url, {'waitUntil': 'networkidle2', 'timeout': self.timeout * 1000})
            content = await page.content()

            return content

        finally:
            await browser.close()

    def _extract_image_url(self, content: str) -> Optional[str]:
        """Извлекает URL первого изображения из HTML контента.

        Args:
            content: HTML контент

        Returns:
            URL изображения или None
        """
        try:
            soup = BeautifulSoup(content, 'html.parser')

            # Ищем изображение в article или основном контенте
            article = soup.find('article') or soup.find('div', class_='content') or soup

            img_tag = article.find('img')
            if img_tag and img_tag.get('src'):
                img_url = img_tag['src']
                # Преобразуем относительные URL в абсолютные
                if img_url.startswith('/'):
                    # Для относительных URL нужна базовая часть
                    # В идеале передать базовый URL, но пока оставим как есть
                    pass
                return img_url

        except Exception as e:
            logger.warning("Ошибка извлечения изображения", error=str(e))

        return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((requests.RequestException, Exception)),
        reraise=True
    )
    def _fetch_full_content(self, url: str) -> str:
        """Получает полный контент новости.

        Args:
            url: URL новости

        Returns:
            HTML контент страницы
        """
        try:
            if self.use_puppeteer:
                logger.info("Получение контента с Puppeteer", url=url)
                return asyncio.get_event_loop().run_until_complete(self._fetch_with_puppeteer(url))
            else:
                logger.info("Получение контента с requests", url=url)
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response.text

        except Exception as e:
            logger.error("Ошибка получения полного контента", url=url, error=str(e))
            raise

    def _parse_published_date(self, entry: Dict[str, Any]) -> Optional[datetime]:
        """Парсит дату публикации из RSS entry.

        Args:
            entry: RSS entry

        Returns:
            Дата публикации или None
        """
        date_str = entry.get('published') or entry.get('pubDate') or entry.get('updated')
        if date_str:
            try:
                # feedparser уже парсит даты в entry.published_parsed
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    return datetime(*entry.published_parsed[:6])
                else:
                    # Попытка парсинга строки
                    from email.utils import parsedate_to_datetime
                    return parsedate_to_datetime(date_str)
            except Exception as e:
                logger.warning("Ошибка парсинга даты", date_str=date_str, error=str(e))

        return None

    def collect_from_source(self, source: RSSSource) -> List[NewsItem]:
        """Собирает новости из одного источника.

        Args:
            source: RSS источник

        Returns:
            Список собранных новостей
        """
        news_items = []

        try:
            feed = self._fetch_rss_feed(str(source.url))
            if not feed or not hasattr(feed, 'entries'):
                logger.warning("Не удалось получить RSS ленту", source=str(source.url))
                return []

            entries = feed.entries[:self.max_news_per_source]

            for entry in entries:
                try:
                    # Получаем URL новости
                    link = entry.get('link') or entry.get('url')
                    if not link:
                        continue

                    # Получаем заголовок
                    title = entry.get('title', '').strip()
                    if not title:
                        continue

                    # Получаем полный контент
                    full_content = self._fetch_full_content(link)

                    # Извлекаем изображение
                    image_url = self._extract_image_url(full_content)

                    # Парсим дату
                    published_at = self._parse_published_date(entry)

                    # Создаем summary для контента (первые 500 символов)
                    soup = BeautifulSoup(full_content, 'html.parser')
                    text_content = soup.get_text()
                    summary = text_content[:500] + "..." if len(text_content) > 500 else text_content

                    # Генерируем хэш
                    news_hash = HashManager.generate_hash(title, summary)

                    # Проверяем на дубликат
                    if self.hash_manager.is_processed(news_hash):
                        logger.info("Новость уже обработана, пропускаем", title=title[:50], hash=news_hash[:8])
                        continue

                    # Создаем объект новости
                    news_item = NewsItem(
                        title=title,
                        content=summary,
                        url=link,
                        source_url=str(source.url),
                        published_at=published_at,
                        image_url=image_url,
                        hash=news_hash
                    )

                    news_items.append(news_item)

                    # Отмечаем как обработанную
                    self.hash_manager.mark_as_processed(news_hash)

                except Exception as e:
                    logger.error(
                        "Ошибка обработки новости",
                        source=str(source.url),
                        title=entry.get('title', '')[:50],
                        error=str(e)
                    )
                    continue

            logger.info(
                "Сбор новостей завершен",
                source=str(source.url),
                collected=len(news_items),
                total_entries=len(entries)
            )

        except Exception as e:
            logger.error("Ошибка сбора новостей из источника", source=str(source.url), error=str(e))

        return news_items

    def collect_from_sources(self, sources: List[RSSSource]) -> List[NewsItem]:
        """Собирает новости из нескольких источников.

        Args:
            sources: Список RSS источников

        Returns:
            Список всех собранных новостей
        """
        all_news = []

        for source in sources:
            if not source.active:
                logger.info("Источник отключен, пропускаем", source=str(source.url))
                continue

            news_items = self.collect_from_source(source)
            all_news.extend(news_items)

        logger.info("Общий сбор новостей завершен", total_news=len(all_news))
        return all_news
