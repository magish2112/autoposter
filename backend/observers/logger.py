import os
import logging
import sys
from logging.handlers import RotatingFileHandler

# Определяем папку для логов
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs')
if not os.path.exists(LOG_DIR):
    try:
        os.makedirs(LOG_DIR)
    except Exception as e:
        print(f"Не удалось создать папку логов: {e}", file=sys.stderr)

# Файл логов
log_file = os.path.join(LOG_DIR, 'app.log')

# Создаем логгер для всего приложения
logger = logging.getLogger("Autoposter")
logger.setLevel(logging.DEBUG)

# Форматтер для логов
formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
)

# Обработчик для записи в файл с ротацией
file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=5, encoding='utf-8')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Обработчик для вывода в консоль
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.DEBUG)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

def log_debug(message):
    logger.debug(message)

def log_info(message):
    logger.info(message)

def log_error(message):
    logger.error(message)

class Logger:
    def __init__(self):
        self.logger = logging.getLogger("Autoposter")

    def update(self, message):
        """Метод для получения уведомлений от субъекта"""
        self.logger.info(message) 