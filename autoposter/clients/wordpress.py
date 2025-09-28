"""Клиент для WordPress REST API с retry-механикой."""

import requests
from typing import Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import structlog

from ..models.config import WordPressConfig
from ..core.logging import logger


class WordPressClientError(Exception):
    """Ошибка WordPress API."""
    pass


class WordPressClient:
    """Клиент для работы с WordPress REST API."""

    def __init__(self, config: WordPressConfig):
        """Инициализирует клиент WordPress.

        Args:
            config: Конфигурация WordPress
        """
        self.config = config
        self.base_url = config.url.rstrip('/')
        self.session = requests.Session()
        self.session.auth = (config.username, config.app_password.get_secret_value())

        # Настраиваем сессию
        self.session.headers.update({
            'User-Agent': 'Autoposter/2.0',
            'Content-Type': 'application/json'
        })

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((requests.RequestException, WordPressClientError)),
        reraise=True
    )
    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> requests.Response:
        """Выполняет HTTP запрос с retry-механикой.

        Args:
            method: HTTP метод
            endpoint: API endpoint
            **kwargs: Дополнительные параметры запроса

        Returns:
            Ответ сервера

        Raises:
            WordPressClientError: При ошибке API
        """
        url = f"{self.base_url}/wp-json/wp/v2/{endpoint}"

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response
        except requests.HTTPError as e:
            logger.error(
                "WordPress API ошибка",
                method=method,
                url=url,
                status_code=response.status_code,
                response_text=response.text[:500]
            )
            raise WordPressClientError(f"WordPress API error: {e}")
        except requests.RequestException as e:
            logger.error(
                "Ошибка сети при запросе к WordPress",
                method=method,
                url=url,
                error=str(e)
            )
            raise

    def create_post(
        self,
        title: str,
        content: str,
        status: str = "publish",
        featured_media_id: Optional[int] = None,
        meta: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Создает новый пост в WordPress.

        Args:
            title: Заголовок поста
            content: Контент поста
            status: Статус поста (publish, draft, etc.)
            featured_media_id: ID медиа файла для обложки
            meta: Дополнительные метаданные

        Returns:
            Данные созданного поста

        Raises:
            WordPressClientError: При ошибке создания поста
        """
        post_data = {
            "title": {"rendered": title},
            "content": {"rendered": content},
            "status": status,
        }

        if featured_media_id:
            post_data["featured_media"] = featured_media_id

        if meta:
            post_data["meta"] = meta

        logger.info("Создание поста в WordPress", title=title[:50])

        response = self._make_request("POST", "posts", json=post_data)

        post_data = response.json()
        logger.info(
            "Пост создан успешно",
            post_id=post_data.get("id"),
            post_url=post_data.get("link")
        )

        return post_data

    def upload_media(self, image_url: str, filename: str = "image.jpg") -> Optional[int]:
        """Загружает изображение в WordPress.

        Args:
            image_url: URL изображения для загрузки
            filename: Имя файла

        Returns:
            ID загруженного медиа файла или None при ошибке
        """
        try:
            # Скачиваем изображение
            logger.info("Скачивание изображения", url=image_url)
            image_response = requests.get(image_url, timeout=30)
            image_response.raise_for_status()

            # Определяем тип контента
            content_type = image_response.headers.get('content-type', 'image/jpeg')

            # Загружаем в WordPress
            files = {
                'file': (filename, image_response.content, content_type)
            }

            logger.info("Загрузка изображения в WordPress")
            response = self._make_request("POST", "media", files=files)

            media_data = response.json()
            media_id = media_data.get("id")

            logger.info(
                "Изображение загружено успешно",
                media_id=media_id,
                media_url=media_data.get("source_url")
            )

            return media_id

        except Exception as e:
            logger.error(
                "Ошибка загрузки изображения",
                image_url=image_url,
                error=str(e)
            )
            return None

    def get_post(self, post_id: int) -> Optional[Dict[str, Any]]:
        """Получает пост по ID.

        Args:
            post_id: ID поста

        Returns:
            Данные поста или None
        """
        try:
            response = self._make_request("GET", f"posts/{post_id}")
            return response.json()
        except WordPressClientError:
            return None

    def update_post(
        self,
        post_id: int,
        **updates
    ) -> Optional[Dict[str, Any]]:
        """Обновляет пост.

        Args:
            post_id: ID поста
            **updates: Поля для обновления

        Returns:
            Обновленные данные поста или None
        """
        try:
            response = self._make_request("POST", f"posts/{post_id}", json=updates)
            return response.json()
        except WordPressClientError:
            return None

    def delete_post(self, post_id: int) -> bool:
        """Удаляет пост.

        Args:
            post_id: ID поста

        Returns:
            True если успешно удален
        """
        try:
            self._make_request("DELETE", f"posts/{post_id}")
            logger.info("Пост удален", post_id=post_id)
            return True
        except WordPressClientError:
            return False
