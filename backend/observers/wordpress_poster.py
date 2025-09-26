import requests
import logging
from backend.observers.image_handler import ImageHandler

class WordPressPoster:
    def __init__(self, wordpress_url, username, app_password):
        self.wordpress_url = wordpress_url.rstrip('/')
        self.auth = (username, app_password)
        self.logger = logging.getLogger(__name__)
        self.image_handler = ImageHandler()

    def _get_wordpress_api(self):
        """Создает и возвращает объект для работы с WordPress API"""
        session = requests.Session()
        session.auth = self.auth
        return session

    def _extract_image_url(self, content):
        """
        Извлекает URL изображения из контента новости
        Возвращает URL изображения или None, если изображение не найдено
        """
        try:
            # Здесь можно добавить более сложную логику извлечения изображения
            # Например, поиск по тегам img или метаданным
            # Для примера просто ищем первый URL изображения
            import re
            img_pattern = r'<img[^>]+src="([^">]+)"'
            match = re.search(img_pattern, content)
            if match:
                return match.group(1)
            return None
        except Exception as e:
            self.logger.error(f"Ошибка при извлечении URL изображения: {str(e)}")
            return None

    def post(self, title, content, source_url):
        """
        Публикует пост в WordPress с обработкой изображений
        """
        try:
            wordpress_api = self._get_wordpress_api()
            
            # Сначала загружаем изображение, если оно есть
            image_url = self._extract_image_url(content)
            featured_media_id = None
            
            if image_url:
                processed_image_url = self.image_handler.process_news_image(image_url, wordpress_api)
                if processed_image_url:
                    # Создаем медиа-файл
                    media_response = wordpress_api.post(
                        f"{self.wordpress_url}/wp-json/wp/v2/media",
                        files={
                            'file': ('image.jpg', requests.get(processed_image_url).content, 'image/jpeg')
                        }
                    )
                    if media_response.status_code in (201, 200):
                        featured_media_id = media_response.json()['id']

            # Подготавливаем данные поста
            post_data = {
                'title': {'rendered': title},
                'content': {'rendered': content},
                'status': 'publish',
                'meta': {'source_url': source_url}
            }

            if featured_media_id:
                post_data['featured_media'] = featured_media_id

            # Публикуем пост
            response = wordpress_api.post(
                f"{self.wordpress_url}/wp-json/wp/v2/posts",
                json=post_data
            )

            if response.status_code in (201, 200):
                return response.json()['link']
            else:
                self.logger.error(f"Ошибка публикации: {response.text}")
                return None

        except Exception as e:
            self.logger.error(f"Ошибка при публикации: {str(e)}")
            return None

# Добавляем алиас для метода публикации
WordPressPoster.post_to_wordpress = WordPressPoster.post 