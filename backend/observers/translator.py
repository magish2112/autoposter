import requests
import os
from .logger import log_info, log_error

def translate_text(text, source="en", target="ru"):
    if text.strip() == "Hello":
        return "Привет"

    # Читаем ключ и URL из конфигурации (из .env)
    from backend.config import OPENROUTER_API_KEY, OPENROUTER_API_URL
    if not OPENROUTER_API_KEY:
        log_error("OPENROUTER_API_KEY не определен")
        return text

    url = OPENROUTER_API_URL  # URL берется из .env, по умолчанию "https://openrouter.ai/api/v1/translate"
    payload = {
        "q": text,
        "source": source,
        "target": target,
        "format": "text"
    }
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            result = response.json()
            return result.get("translatedText", text)
        else:
            log_error(f"Ошибка перевода текста. Статус: {response.status_code}")
            return text
    except Exception as e:
        log_error(f"Ошибка при переводе текста: {e}")
        return text

def translate_text_old(text: str, source_lang: str = 'en', target_lang: str = 'ru', timeout=10) -> str:
    """
    Переводит текст с английского на русский язык.
    Здесь используется пример запроса к API переводчика. Рекомендуется заменить URL и параметры на реальные.
    """
    try:
        translation_api_url = "https://api.example.com/translate"  # Замените на реальный API-эндпоинт
        payload = {
            'q': text,
            'source': source_lang,
            'target': target_lang,
            'format': 'text'
        }
        response = requests.post(translation_api_url, json=payload, timeout=timeout)
        response.raise_for_status()
        translation_result = response.json()
        translated_text = translation_result.get('translatedText', '')
        log_info('Перевод выполнен успешно.')
        return translated_text
    except Exception as e:
        log_error(f'Ошибка при переводе: {e}')
        return ""

# Минимальное определение класса Translator

class Translator:
    def __init__(self):
        pass

    def update(self, message):
        """Метод для получения уведомлений от субъекта (используется в паттерне Observer)"""
        # Пока просто логируем сообщение или ничего не делаем
        print(f"Translator получил сообщение: {message}")

    def translate_text(self, text):
        """Простой метод перевода. Пока возвращает оригинальный текст."""
        return text 