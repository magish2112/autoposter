# 🚀 Autoposter 2.0

[![CI/CD](https://github.com/your-org/autoposter/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/autoposter/actions/workflows/ci.yml)
[![Coverage](https://codecov.io/gh/your-org/autoposter/branch/main/graph/badge.svg)](https://codecov.io/gh/your-org/autoposter)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Production-ready система автоматизированного постинга новостей из RSS источников в WordPress**

## ✨ Возможности

- 📡 **Автоматический сбор** новостей из RSS источников
- 🌐 **Извлечение полного контента** статей (с поддержкой динамических страниц)
- 🖼️ **Обработка изображений** и загрузка в WordPress Media Library
- 🌍 **Автоматический перевод** через OpenRouter API (GPT)
- 🔄 **Защита от дубликатов** через hash(title+content)
- ⚡ **Retry-механика** при ошибках API
- 📊 **Структурное логирование** с метриками
- 🐳 **Docker** контейнеризация для production
- 🔒 **Строгая типизация** и валидация данных
- 🧪 **Комплексное тестирование** (unit + integration)

## 🏗️ Архитектура

Проект построен по принципам **чистой архитектуры** с разделением на слои:

- **API Layer**: FastAPI роуты с автоматической документацией
- **Services Layer**: Бизнес-логика (сбор, публикация, перевод)
- **Clients Layer**: HTTP клиенты для внешних API (WordPress, OpenRouter)
- **Models Layer**: Pydantic модели с валидацией
- **Core Layer**: Конфигурация, логирование, менеджер хэшей

[📖 Подробная архитектура](ARCHITECTURE.md)

## 🚀 Быстрый старт

### Docker (рекомендуется)

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/your-org/autoposter.git
   cd autoposter
   ```

2. **Создайте .env файл:**
   ```bash
   cp .env.example .env
   # Отредактируйте с вашими настройками
   ```

3. **Запустите с Docker Compose:**
   ```bash
   docker-compose up --build
   ```

4. **Откройте веб-интерфейс:**
   - API: http://localhost:8000
   - Документация: http://localhost:8000/docs

### Локальная установка

1. **Требования:**
   - Python 3.10+
   - pip

2. **Установка:**
   ```bash
   # Создайте виртуальное окружение
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate     # Windows

   # Установите зависимости
   pip install -e ".[dev]"
   ```

3. **Настройка:**
   ```bash
   # Создайте .env файл
   export WORDPRESS_URL="https://your-wordpress-site.com"
   export WORDPRESS_USER="your_username"
   export WORDPRESS_APP_PASSWORD="your_app_password"
   export OPENROUTER_API_KEY="your_openrouter_key"  # опционально
   ```

4. **Запуск:**
   ```bash
   python -m autoposter.main
   ```

## ⚙️ Конфигурация

### Обязательные переменные окружения:

```bash
WORDPRESS_URL=https://your-wordpress-site.com
WORDPRESS_USER=your_wordpress_username
WORDPRESS_APP_PASSWORD=your_wordpress_app_password
SECRET_KEY=your_secret_key_for_jwt
```

### Опциональные переменные:

```bash
OPENROUTER_API_KEY=your_openrouter_api_key
DEBUG=false
MAX_NEWS_PER_SOURCE=10
USE_PUPPETEER=false
TRANSLATION_ENABLED=true
MAX_RETRIES=3
RETRY_DELAY=1.0
```

## 📡 API Использование

### Получить статус
```bash
curl http://localhost:8000/api/status
```

### Запустить автопостинг
```bash
curl -X POST http://localhost:8000/api/run
```

### Получить статистику
```bash
curl http://localhost:8000/api/stats
```

### Обновить источники RSS
```bash
curl -X POST http://localhost:8000/api/sources \
  -H "Content-Type: application/json" \
  -d '{"sources": ["https://example.com/rss", "https://news.com/feed"]}'
```

### Полная документация API
Доступна по адресу: http://localhost:8000/docs

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest

# С coverage отчетом
pytest --cov=autoposter --cov-report=html

# Только unit-тесты
pytest autoposter/tests/unit/

# Только интеграционные тесты
pytest autoposter/tests/integration/
```

## 🐳 Docker команды

```bash
# Сборка образа
docker build -t autoposter .

# Запуск в фоне
docker-compose up -d

# Просмотр логов
docker-compose logs -f autoposter

# Остановка
docker-compose down

# Очистка
docker system prune -a
```

## 🔧 Разработка

### Установка для разработки
```bash
pip install -e ".[dev,browser]"
```

### Code Quality
```bash
# Форматирование
black autoposter/
isort autoposter/

# Линтинг
flake8 autoposter/

# Типы
mypy autoposter/
```

### Структура проекта
```
autoposter/
├── api/                    # FastAPI роуты
├── services/               # Бизнес-логика
├── clients/                # API клиенты
├── models/                 # Pydantic модели
├── core/                   # Ядро приложения
├── tests/                  # Тесты
│   ├── unit/              # Unit-тесты
│   └── integration/       # Интеграционные тесты
└── main.py                # Точка входа
```

## 📊 Мониторинг

### Логи
Логи сохраняются в `logs/app.log` в структурированном формате JSON.

### Метрики
- Количество обработанных новостей
- Статистика публикаций
- Ошибки API
- Время выполнения операций

### Health Check
```bash
curl http://localhost:8000/health
```

## 🤝 Contributing

Мы приветствуем вклад в развитие проекта!

[📋 Руководство по внесению изменений](CONTRIBUTING.md)

### Быстрый старт для контрибьюторов:
1. Fork репозиторий
2. Создайте feature branch
3. Внесите изменения
4. Напишите тесты
5. Создайте Pull Request

## 📈 Roadmap

### v2.1 (следующая версия)
- [ ] Redis для кэширования и очередей
- [ ] PostgreSQL вместо SQLite
- [ ] Webhook уведомления
- [ ] Dashboard с графиками

### Будущие возможности
- [ ] Поддержка Telegram каналов
- [ ] Интеграция с Twitter API
- [ ] Многоязычный интерфейс
- [ ] REST API для управления источниками
- [ ] Prometheus метрики

## 🐛 Troubleshooting

### Распространенные проблемы:

**Ошибка подключения к WordPress:**
- Проверьте URL и учетные данные
- Убедитесь, что Application Passwords включены в WordPress

**Проблемы с Docker:**
```bash
# Очистка контейнеров
docker-compose down -v
docker system prune -a

# Пересборка без кэша
docker-compose build --no-cache
```

**Ошибки зависимостей:**
```bash
# Переустановка зависимостей
pip uninstall autoposter
pip install -e .
```

## 📄 Лицензия

MIT License - см. [LICENSE](LICENSE) файл для деталей.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - современный веб-фреймворк
- [Pydantic](https://pydantic-docs.helpmanual.io/) - валидация данных
- [Tenacity](https://tenacity.readthedocs.io/) - retry логика
- [Structlog](https://www.structlog.org/) - структурное логирование

## 📞 Поддержка

- 🐛 **Bugs**: [GitHub Issues](https://github.com/your-org/autoposter/issues)
- 💡 **Features**: [GitHub Discussions](https://github.com/your-org/autoposter/discussions)
- 📧 **Email**: team@autoposter.local

---

<p align="center">
  <em>Built with ❤️ for automated content publishing</em>
</p>