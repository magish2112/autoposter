import os
import requests
import logging


class TelegramPoster:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.logger = logging.getLogger(__name__)
        if not self.bot_token or not self.chat_id:
            self.logger.error("TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не заданы в переменных окружения.")

    def post(self, title, content):
        """
        Отправляет новость в Telegram-канал.
        Сообщение форматируется с использованием HTML, отправляется через метод sendMessage.
        """
        message_text = f"<b>{title}</b>\n\n{content}"
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message_text,
            "parse_mode": "HTML"
        }
        try:
            response = requests.post(url, data=payload, timeout=10)
            if response.status_code == 200:
                self.logger.info("Сообщение успешно отправлено в Telegram.")
                return response.json()
            else:
                self.logger.error(f"Ошибка отправки в Telegram: {response.text}")
                return None
        except Exception as e:
            self.logger.error(f"Ошибка при отправке сообщения в Telegram: {str(e)}")
            return None


# Пример использования:
# if __name__ == "__main__":
#     tp = TelegramPoster()
#     tp.post("Заголовок новости", "Содержание новости") 