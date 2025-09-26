import requests
from PIL import Image
from io import BytesIO
import os
from datetime import datetime
import logging

class ImageHandler:
    def __init__(self, upload_dir="uploads/images"):
        self.upload_dir = upload_dir
        self.ensure_upload_dir()
        self.logger = logging.getLogger(__name__)

    def ensure_upload_dir(self):
        """Создает директорию для загрузки изображений, если она не существует"""
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

    def download_and_process_image(self, image_url):
        """
        Скачивает изображение по URL, обрабатывает его и сохраняет локально
        Возвращает путь к сохраненному изображению или None в случае ошибки
        """
        try:
            # Скачиваем изображение
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()

            # Открываем изображение с помощью PIL
            img = Image.open(BytesIO(response.content))

            # Конвертируем в RGB если необходимо
            if img.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1])
                img = background

            # Генерируем уникальное имя файла
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"image_{timestamp}.jpg"
            filepath = os.path.join(self.upload_dir, filename)

            # Сохраняем изображение
            img.save(filepath, 'JPEG', quality=85)
            self.logger.info(f"Изображение успешно сохранено: {filepath}")
            return filepath

        except Exception as e:
            self.logger.error(f"Ошибка при обработке изображения {image_url}: {str(e)}")
            return None

    def upload_to_wordpress(self, image_path, wordpress_api):
        """
        Загружает изображение в WordPress через API
        Возвращает URL загруженного изображения или None в случае ошибки
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Файл изображения не найден: {image_path}")
                return None

            with open(image_path, 'rb') as img_file:
                files = {
                    'file': (os.path.basename(image_path), img_file, 'image/jpeg')
                }
                response = wordpress_api.post('/wp/v2/media', files=files)
                
                if response.status_code in (201, 200):
                    image_url = response.json()['source_url']
                    self.logger.info(f"Изображение успешно загружено в WordPress: {image_url}")
                    return image_url
                else:
                    self.logger.error(f"Ошибка загрузки изображения в WordPress: {response.text}")
                    return None

        except Exception as e:
            self.logger.error(f"Ошибка при загрузке изображения в WordPress: {str(e)}")
            return None

    def process_news_image(self, image_url, wordpress_api):
        """
        Полный процесс обработки изображения из новости:
        1. Скачивание и обработка
        2. Загрузка в WordPress
        3. Очистка временных файлов
        """
        # Скачиваем и обрабатываем изображение
        local_path = self.download_and_process_image(image_url)
        if not local_path:
            return None

        try:
            # Загружаем в WordPress
            wordpress_url = self.upload_to_wordpress(local_path, wordpress_api)
            
            # Удаляем локальный файл
            os.remove(local_path)
            
            return wordpress_url
        except Exception as e:
            self.logger.error(f"Ошибка при обработке изображения: {str(e)}")
            # Пытаемся удалить локальный файл в случае ошибки
            if os.path.exists(local_path):
                os.remove(local_path)
            return None 