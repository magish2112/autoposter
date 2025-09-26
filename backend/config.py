import os
from dotenv import load_dotenv

# Определяем базовую директорию проекта (корень)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Создаём папку для данных, если её ещё нет
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Загружаем переменные окружения из файла .env, находящегося в корневой директории
env_path = os.path.join(BASE_DIR, ".env")
load_dotenv(dotenv_path=env_path)

# Переменная для хранения источников.
# Если переменная окружения не задана, используем файл sources.txt в папке backend
RSS_SOURCES_FILE = os.environ.get("RSS_SOURCES_FILE", "data/sources.json")

# Остальные настройки
WORDPRESS_URL = os.getenv("WORDPRESS_URL")
WORDPRESS_USER = os.getenv("WORDPRESS_USER")
WORDPRESS_APP_PASSWORD = os.getenv("WORDPRESS_APP_PASSWORD")
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret")

# Импорт функции для загрузки данных пользователей.
from backend.encrypted_users import load_user_data

# Загрузка зашифрованных данных пользователей и передача их в приложение через переменную.
USER_DATA = load_user_data()

# Для отладки: можно вывести путь к файлу источников
print("Путь к файлу источников:", RSS_SOURCES_FILE)

# Проверка прав записи
if os.access(RSS_SOURCES_FILE, os.W_OK):
    print("Есть права на запись в файл:", RSS_SOURCES_FILE)
else:
    print("Нет прав на запись в файл:", RSS_SOURCES_FILE)

# Новые переменные
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
USE_PYPPETEER = os.environ.get("USE_PYPPETEER", "false").lower() in ("true", "1", "yes")