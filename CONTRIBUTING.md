# Contributing to Autoposter

Добро пожаловать! Мы рады вашему вкладу в развитие Autoposter. Этот документ описывает процесс внесения изменений в проект.

## 🚀 Быстрый старт

### Требования
- Python 3.10+
- Docker (опционально)
- Git

### Установка для разработки

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/your-org/autoposter.git
   cd autoposter
   ```

2. **Создайте виртуальное окружение:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate     # Windows
   ```

3. **Установите зависимости:**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Создайте файл .env:**
   ```bash
   cp .env.example .env
   # Отредактируйте .env с вашими настройками
   ```

5. **Запустите тесты:**
   ```bash
   pytest
   ```

## 📋 Процесс разработки

### 1. Выберите задачу
- Проверьте [Issues](https://github.com/your-org/autoposter/issues)
- Выберите задачу или создайте новую
- Обсудите изменения в issue перед реализацией

### 2. Создайте ветку
```bash
git checkout -b feature/your-feature-name
# или
git checkout -b fix/issue-number-description
```

### 3. Разрабатывайте
- Следуйте [архитектуре проекта](ARCHITECTURE.md)
- Пишите тесты для нового кода
- Соблюдайте code style (black, isort, flake8)
- Используйте type hints

### 4. Тестируйте
```bash
# Запустите все тесты
pytest

# С coverage
pytest --cov=autoposter

# Только unit-тесты
pytest autoposter/tests/unit/

# Только интеграционные тесты
pytest autoposter/tests/integration/
```

### 5. Проверьте качество кода
```bash
# Форматирование
black autoposter/
isort autoposter/

# Линтинг
flake8 autoposter/

# Типы
mypy autoposter/
```

### 6. Создайте Pull Request
- Убедитесь, что все тесты проходят
- Обновите документацию если нужно
- Напишите понятное описание изменений
- Добавьте ссылки на связанные issues

## 🏗️ Архитектура

Перед внесением изменений ознакомьтесь с [архитектурой проекта](ARCHITECTURE.md).

### Основные принципы:
- **Слоистая архитектура**: API → Services → Clients → Models
- **Type hints**: Всегда используйте типизацию
- **Pydantic**: Для валидации данных
- **SOLID**: Принципы объектно-ориентированного дизайна
- **Тестируемость**: Код должен быть легко тестируемым

### Структура кода:
```
autoposter/
├── api/           # FastAPI роуты
├── services/      # Бизнес-логика
├── clients/       # Внешние API
├── models/        # Pydantic модели
├── core/          # Ядро приложения
└── tests/         # Тесты
```

## 🧪 Написание тестов

### Unit-тесты
- Тестируют отдельные компоненты изолированно
- Используют mock для зависимостей
- Располагаются в `autoposter/tests/unit/`

```python
# Пример unit-теста
def test_hash_generation():
    hash1 = HashManager.generate_hash("Title", "Content")
    hash2 = HashManager.generate_hash("Title", "Content")

    assert hash1 == hash2
    assert len(hash1) == 64
```

### Интеграционные тесты
- Тестируют взаимодействие компонентов
- Могут использовать реальные зависимости (с осторожностью)
- Располагаются в `autoposter/tests/integration/`

```python
# Пример интеграционного теста
def test_api_status_endpoint(client):
    response = client.get("/api/status")
    assert response.status_code == 200

    data = response.json()
    assert "success" in data
    assert "status" in data
```

## 📝 Code Style

### Форматирование
- **Black**: Автоматическое форматирование кода
- **isort**: Сортировка импортов
- **flake8**: Линтинг с ограничением длины строк 100 символов

### Коммиты
Используйте [Conventional Commits](https://conventionalcommits.org/):

```
feat: add new RSS source validation
fix: resolve memory leak in RSS collector
docs: update API documentation
test: add unit tests for hash manager
refactor: simplify news publishing logic
```

### Type Hints
```python
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

def process_news(news: List[NewsItem]) -> Dict[str, Any]:
    # Implementation
    pass

class NewsItem(BaseModel):
    title: str
    content: Optional[str] = None
    url: str
```

## 🔧 Работа с Docker

### Локальная разработка
```bash
# Сборка образа
docker build -t autoposter .

# Запуск с docker-compose
docker-compose up --build
```

### Production деплой
```bash
# Используйте docker-compose.prod.yml для продакшена
docker-compose -f docker-compose.prod.yml up -d
```

## 📊 Мониторинг

### Логи
- Используйте structlog для структурного логирования
- Логи пишутся в `logs/app.log`
- JSON формат для production

### Метрики
- Добавляйте метрики для ключевых операций
- Используйте логи для отладки
- Мониторьте coverage тестов

## 🚨 Обработка ошибок

### Исключения
```python
class AutoposterError(Exception):
    """Базовое исключение autoposter."""
    pass

class RSSCollectorError(AutoposterError):
    """Ошибка сбора RSS."""
    pass
```

### Логирование ошибок
```python
import structlog

logger = structlog.get_logger()

try:
    # risky operation
    pass
except Exception as e:
    logger.error("Operation failed", error=str(e), context=ctx)
    raise
```

## 📚 Документация

### Обновление README
- Держите README актуальным
- Добавляйте примеры использования
- Обновляйте requirements

### Код документация
```python
def publish_news(news: NewsItem) -> Optional[PublicationRecord]:
    """Публикует новость в WordPress.

    Args:
        news: Новость для публикации

    Returns:
        Запись о публикации или None при ошибке

    Raises:
        WordPressClientError: При ошибке API WordPress
    """
```

## 🔐 Безопасность

- Никогда не коммитьте секреты
- Используйте SecretStr для чувствительных данных
- Валидируйте все входные данные
- Следуйте OWASP рекомендациям

## 📞 Поддержка

- **Issues**: Для багов и фич
- **Discussions**: Для вопросов и идей
- **Slack/Discord**: Для быстрого общения (если настроено)

## 🎯 Roadmap

См. [Issues](https://github.com/your-org/autoposter/issues) с меткой `enhancement`

Приоритетные направления:
- Масштабируемость (Redis, PostgreSQL)
- Мониторинг (Prometheus, Grafana)
- Новые источники (Twitter, Telegram)
- Многоязычность

---

Спасибо за вклад в развитие Autoposter! 🚀
