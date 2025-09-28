# Архитектура Autoposter

## Обзор

Autoposter - это система автоматизированного постинга новостей из RSS источников в WordPress. Проект построен с использованием принципов чистой архитектуры, разделения ответственности и современных практик Python-разработки.

## Архитектурные принципы

- **Слоистая архитектура**: Разделение на API, сервисы, клиенты и модели
- **Принцип единственной ответственности**: Каждый модуль отвечает за одну задачу
- **Инверсия зависимостей**: Высокий уровень не зависит от низкого уровня
- **Type hints**: Строгая типизация для надежности
- **Тестируемость**: Архитектура ориентирована на unit и интеграционное тестирование

## Структура проекта

```
autoposter/
├── api/                    # API слой (FastAPI роуты)
│   ├── __init__.py
│   └── routes.py
├── services/               # Бизнес-логика
│   ├── autoposter.py       # Основной сервис
│   ├── rss_collector.py    # Сбор новостей из RSS
│   └── news_publisher.py   # Публикация в WordPress
├── clients/                # Внешние API клиенты
│   ├── wordpress.py        # WordPress REST API
│   └── openrouter.py       # OpenRouter API для перевода
├── models/                 # Pydantic модели данных
│   ├── news.py            # Модели новостей
│   ├── config.py          # Конфигурационные модели
│   └── api.py             # API модели запросов/ответов
├── core/                  # Ядро приложения
│   ├── config.py          # Загрузка конфигурации
│   ├── logging.py         # Настройка логирования
│   └── hash_manager.py    # Защита от дубликатов
├── tests/                 # Тесты
│   ├── unit/             # Unit-тесты
│   └── integration/      # Интеграционные тесты
└── main.py               # Точка входа
```

## Поток данных

### 1. Сбор новостей (RSS Collection)

```mermaid
graph TD
    A[RSS Sources] --> B[RSSCollector]
    B --> C[Fetch RSS Feed]
    C --> D[Parse Entries]
    D --> E[Fetch Full Content]
    E --> F[Extract Images]
    F --> G[Generate Hash]
    G --> H[Check Duplicates]
    H --> I[Create NewsItem]
```

**Описание:**
- RSSCollector получает список источников
- Для каждого источника парсит RSS ленту
- Извлекает полное содержимое статей
- Генерирует хэш для защиты от дубликатов
- Создает объекты NewsItem

### 2. Публикация новостей (News Publishing)

```mermaid
graph TD
    A[NewsItem] --> B[NewsPublisher]
    B --> C{Translation?}
    C -->|Yes| D[OpenRouter Client]
    C -->|No| E[Use Original]
    D --> F[Translate Title/Content]
    F --> G[Upload Featured Image]
    G --> H[Create WordPress Post]
    H --> I[PublicationRecord]
```

**Описание:**
- NewsPublisher получает пакет новостей
- Опционально переводит контент через OpenRouter API
- Загружает изображения в WordPress Media Library
- Создает посты в WordPress с метаданными
- Возвращает записи о публикациях

### 3. API слой (API Layer)

```mermaid
graph TD
    A[HTTP Request] --> B[FastAPI Router]
    B --> C[Request Validation]
    C --> D[Pydantic Models]
    D --> E[AutoposterService]
    E --> F[Business Logic]
    F --> G[Response Model]
    G --> H[JSON Response]
```

**Описание:**
- FastAPI обрабатывает HTTP запросы
- Pydantic валидирует входные данные
- Запросы передаются в AutoposterService
- Бизнес-логика выполняется через сервисы
- Результаты сериализуются в JSON

## Ключевые компоненты

### AutoposterService
Основной сервис, координирующий всю работу:
- Управляет жизненным циклом автопостинга
- Координирует сбор и публикацию новостей
- Предоставляет статус и статистику

### RSSCollector
Сервис сбора новостей:
- Поддерживает множественные RSS источники
- Извлекает полное содержимое статей
- Реализует защиту от дубликатов через хэши
- Опционально использует Puppeteer для динамических страниц

### NewsPublisher
Сервис публикации:
- Публикует новости в WordPress
- Управляет загрузкой изображений
- Интегрируется с OpenRouter для перевода
- Реализует retry-механику с tenacity

### HashManager
Менеджер хэшей для защиты от дубликатов:
- Генерирует SHA256 хэши на основе title+content
- Хранит обработанные хэши в SQLite
- Предоставляет API для проверки дубликатов

### WordPress Client
HTTP клиент для WordPress REST API:
- Создание постов с метаданными
- Загрузка медиа файлов
- Retry-механика для надежности
- Обработка ошибок API

## Безопасность

- **SecretStr** для чувствительных данных (пароли, API ключи)
- **Валидация входных данных** через Pydantic
- **HTTPS-only** для внешних API
- **Логирование** без чувствительных данных
- **Docker** для изоляции

## Мониторинг и логирование

- **Structlog** для структурного логирования
- **JSON формат** для production сред
- **Уровни логирования** (DEBUG, INFO, WARNING, ERROR)
- **Метрики публикаций** и статистика
- **Health checks** в Docker

## Тестирование

- **Unit-тесты** для отдельных компонентов
- **Интеграционные тесты** для API
- **Mock объекты** для внешних зависимостей
- **Coverage** не менее 80%
- **CI/CD** с автоматическим запуском тестов

## Развертывание

- **Docker** для контейнеризации
- **Docker Compose** для локальной разработки
- **GitHub Actions** для CI/CD
- **Health checks** для оркестрации
- **Environment variables** для конфигурации

## Масштабируемость

- **Асинхронная обработка** (готовность к asyncio)
- **Батчевая обработка** новостей
- **Модульная архитектура** для легкого расширения
- **Конфигурируемые лимиты** (max_news_per_source, etc.)
- **Очистка старых данных** для оптимизации

## Будущие улучшения

- **Redis** для кэширования и очередей
- **Celery** для фоновых задач
- **PostgreSQL** вместо SQLite для production
- **Prometheus** для метрик
- **Webhook уведомления** о публикациях
