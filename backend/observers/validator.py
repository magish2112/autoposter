import json
import os
from datetime import datetime, timedelta
from .logger import log_info, log_error

# Путь к файлу публикаций (будет создан в корне backend)
PUBLICATIONS_FILE = os.path.join(os.path.dirname(__file__), '..', 'publications.json')

def load_publications():
    if not os.path.exists(PUBLICATIONS_FILE):
        return []
    with open(PUBLICATIONS_FILE, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            if not isinstance(data, list):
                return []
            return data
        except json.JSONDecodeError:
            return []

def save_publications(publications):
    with open(PUBLICATIONS_FILE, 'w', encoding='utf-8') as f:
        json.dump(publications, f, ensure_ascii=False, indent=4)

def cleanup_publications(publications):
    threshold = datetime.now() - timedelta(days=30)
    cleaned = []
    for record in publications:
        published_at = record.get('published_at')
        if published_at:
            try:
                pub_date = datetime.fromisoformat(published_at)
            except ValueError:
                continue
            if pub_date >= threshold:
                cleaned.append(record)
    return cleaned

def validate_publication(item):
    publications = load_publications()
    publications = cleanup_publications(publications)
    # Проверяем наличие публикации с таким же заголовком
    for record in publications:
        if record.get('title') == item.get('title'):
            return False
    return True

def save_publication(item):
    publications = load_publications()
    publications = cleanup_publications(publications)
    published = item.get('published')
    if published:
         try:
              # Если значение уже в ISO-формате, используем его
              datetime.fromisoformat(published)
              valid_date = published
         except ValueError:
              try:
                    # Преобразуем из формата "%a, %d %b %Y %H:%M:%S GMT"
                    dt = datetime.strptime(published, '%a, %d %b %Y %H:%M:%S GMT')
                    valid_date = dt.isoformat()
              except Exception:
                    valid_date = datetime.now().isoformat()
    else:
         valid_date = datetime.now().isoformat()
    record = {
         'title': item.get('title'),
         'published_at': valid_date
    }
    publications.append(record)
    save_publications(publications)

# Минимальное определение класса Validator для проверки публикаций

class Validator:
    def __init__(self):
        pass

    def update(self, message):
        # Метод, вызываемый субъектом; можно добавить логику обработки сообщения
        print(f"Validator получил сообщение: {message}")

    def validate_publication(self, publication):
        # Простейшая проверка публикации; для примера всегда возвращает True.
        # Можно добавить проверку на дубликаты, срок актуальности и т.д.
        return True 