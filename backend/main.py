import os
import json
import logging
from datetime import datetime
from backend.config import WORDPRESS_URL, WORDPRESS_USER, WORDPRESS_APP_PASSWORD, RSS_SOURCES_FILE
from backend.observers.wordpress_poster import WordPressPoster
from backend.observers.logger import Logger
from backend.observers.translator import Translator
from backend.observers.validator import Validator
from backend.observers.data_collector import DataCollector
from backend.subject import Subject

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backend/logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Глобальные переменные
autoposting_running = False
wordpress_poster = WordPressPoster(WORDPRESS_URL, WORDPRESS_USER, WORDPRESS_APP_PASSWORD)

def get_status():
    """Возвращает текущий статус приложения"""
    try:
        # Получаем количество опубликованных постов
        with open("backend/publications.json", "r", encoding="utf-8") as f:
            publications = json.load(f)
            published_count = len(publications)
    except (FileNotFoundError, json.JSONDecodeError):
        published_count = 0

    # Получаем последние логи
    log_path = os.path.join(os.path.dirname(__file__), "logs", "app.log")
    logs = []
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            logs = f.read().splitlines()[-20:]

    return {
        "publishedCount": published_count,
        "status": "Запущен" if autoposting_running else "Остановлен",
        "logs": logs
    }

def start_autoposter():
    """Запускает процесс автопостинга"""
    global autoposting_running
    if not autoposting_running:
        autoposting_running = True
        logger.info("Автопостинг запущен")
        try:
            process_news()
        except Exception as e:
            logger.error(f"Ошибка при обработке новостей: {str(e)}")
        finally:
            autoposting_running = False
            logger.info("Автопостинг остановлен")

def stop_autoposter():
    """Останавливает процесс автопостинга"""
    global autoposting_running
    if autoposting_running:
        autoposting_running = False
        logger.info("Автопостинг остановлен")

def process_news():
    """Основная функция обработки новостей"""
    subject = Subject()
    
    # Добавляем наблюдателей
    subject.add_observer(Logger())
    subject.add_observer(Translator())
    subject.add_observer(Validator())
    subject.add_observer(DataCollector())
    
    # Читаем источники
    try:
        with open(RSS_SOURCES_FILE, "r", encoding="utf-8") as f:
            sources = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        logger.error(f"Файл источников не найден: {RSS_SOURCES_FILE}")
        return

    # Обрабатываем каждый источник
    for source in sources:
        if not autoposting_running:
            break
            
        try:
            # Получаем новости из источника
            news = subject.get_news(source)
            
            # Обрабатываем каждую новость
            for item in news:
                if not autoposting_running:
                    break
                    
                try:
                    # Проверяем, не была ли новость уже опубликована
                    with open("backend/publications.json", "r", encoding="utf-8") as f:
                        publications = json.load(f)
                except (FileNotFoundError, json.JSONDecodeError):
                    publications = []

                if item['url'] not in [pub['url'] for pub in publications]:
                    # Публикуем новость
                    post_url = wordpress_poster.post(
                        title=item['title'],
                        content=item['content'],
                        source_url=item['url']
                    )
                    
                    if post_url:
                        # Сохраняем информацию о публикации
                        publications.append({
                            'url': item['url'],
                            'title': item['title'],
                            'published_at': datetime.now().isoformat(),
                            'source': source
                        })
                        
                        with open("backend/publications.json", "w", encoding="utf-8") as f:
                            json.dump(publications, f, ensure_ascii=False, indent=2)
                            
                        logger.info(f"Новость опубликована: {post_url}")
                    else:
                        logger.error(f"Не удалось опубликовать новость: {item['url']}")

        except Exception as e:
            logger.error(f"Ошибка при обработке источника {source}: {str(e)}")
            continue

if __name__ == "__main__":
    print("Запуск системы автопостинга...")
    start_autoposter() 