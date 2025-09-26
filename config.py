import os

# Определяем базовую директорию проекта (корень)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Формируем абсолютный путь к файлу источников
RSS_SOURCES_FILE = os.path.join(BASE_DIR, os.environ.get("RSS_SOURCES_FILE", "backend/sources.txt"))

SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret")

# Добавляем переменные API из .env
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_API_URL = os.environ.get("OPENROUTER_API_URL", "https://openrouter.ai/api/v1/translate")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# Остальная конфигурация (например, загрузка user_data и вывод пути к sources)
# ... existing code ... 