"""Клиент для OpenRouter API (перевод текстов)."""

import requests
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import structlog

from ..models.config import OpenRouterConfig
from ..core.logging import logger


class OpenRouterClientError(Exception):
    """Ошибка OpenRouter API."""
    pass


class OpenRouterClient:
    """Клиент для работы с OpenRouter API."""

    def __init__(self, config: OpenRouterConfig):
        """Инициализирует клиент OpenRouter.

        Args:
            config: Конфигурация OpenRouter
        """
        self.config = config
        self.api_key = config.api_key.get_secret_value()
        self.model = config.model
        self.base_url = "https://openrouter.ai/api/v1"

        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'https://autoposter.example.com',
            'X-Title': 'Autoposter News Translator'
        })

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((requests.RequestException, OpenRouterClientError)),
        reraise=True
    )
    def translate_text(
        self,
        text: str,
        source_lang: str = "en",
        target_lang: str = "ru"
    ) -> str:
        """Переводит текст с одного языка на другой.

        Args:
            text: Текст для перевода
            source_lang: Исходный язык
            target_lang: Целевой язык

        Returns:
            Переведенный текст

        Raises:
            OpenRouterClientError: При ошибке перевода
        """
        if not text.strip():
            return text

        prompt = f"""Translate the following text from {source_lang} to {target_lang}.
        Keep the formatting and structure intact. Only return the translated text, no explanations:

        {text}"""

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 4000,
            "temperature": 0.3
        }

        try:
            logger.info(
                "Отправка запроса на перевод",
                text_length=len(text),
                source_lang=source_lang,
                target_lang=target_lang
            )

            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=60
            )
            response.raise_for_status()

            data = response.json()
            translated_text = data["choices"][0]["message"]["content"].strip()

            logger.info(
                "Текст переведен успешно",
                original_length=len(text),
                translated_length=len(translated_text)
            )

            return translated_text

        except requests.HTTPError as e:
            logger.error(
                "Ошибка OpenRouter API",
                status_code=response.status_code,
                response_text=response.text[:500]
            )
            raise OpenRouterClientError(f"OpenRouter API error: {e}")
        except KeyError as e:
            logger.error("Неверный формат ответа от OpenRouter", error=str(e))
            raise OpenRouterClientError(f"Invalid response format: {e}")
        except requests.RequestException as e:
            logger.error("Ошибка сети при запросе к OpenRouter", error=str(e))
            raise OpenRouterClientError(f"Network error: {e}")

    def is_available(self) -> bool:
        """Проверяет доступность OpenRouter API.

        Returns:
            True если API доступен
        """
        try:
            # Простой запрос для проверки
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 10
            }

            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=10
            )

            return response.status_code == 200

        except Exception as e:
            logger.warning("OpenRouter API недоступен", error=str(e))
            return False
