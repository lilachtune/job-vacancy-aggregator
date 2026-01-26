# Система парсинга и поиска вакансий

Веб-приложение для сбора вакансий с популярных сайтов поиска работы (HeadHunter, SuperJob, Zarplata) с возможностью поиска и просмотра детальной информации о вакансиях.

## 📋 Содержание

- [Описание проекта](#описание-проекта)
- [Архитектура](#архитектура)
- [Технологический стек](#технологический-стек)
- [Структура проекта](#структура-проекта)
- [Установка и запуск](#установка-и-запуск)
- [Использование](#использование)
- [API документация](#api-документация)
- [Парсеры](#парсеры)
- [База данных](#база-данных)
- [Docker](#docker)
- [Разработка](#разработка)

## 🎯 Описание проекта

Проект состоит из двух основных компонентов:

1. **Парсеры** — автоматизированный сбор вакансий с сайтов HeadHunter, SuperJob и Zarplata с использованием Playwright
2. **Веб-приложение** — FastAPI backend с простым фронтендом для поиска и просмотра вакансий

### Основные возможности

- ✅ Автоматический парсинг вакансий с трех популярных сайтов
- ✅ Дедупликация вакансий по названию профессии с использованием fuzzy matching
- ✅ Поиск вакансий по названию и описанию
- ✅ Детальная информация о каждой вакансии
- ✅ Агрегация предложений от разных сайтов для одной профессии
- ✅ Парсинг и нормализация зарплат
- ✅ Извлечение дополнительных атрибутов (компания, опыт, график, формат работы)

## 🏗️ Архитектура

Проект следует принципам чистой архитектуры с разделением на слои:

```
┌─────────────────┐
│   FastAPI API   │  ← REST API endpoints
└────────┬────────┘
         │
┌────────▼────────┐
│    Services     │  ← Бизнес-логика
└────────┬────────┘
         │
┌────────▼────────┐
│  Repositories   │  ← Доступ к данным
└────────┬────────┘
         │
┌────────▼────────┐
│   Models (ORM)  │  ← Tortoise ORM модели
└────────┬────────┘
         │
┌────────▼────────┐
│   SQLite DB     │  ← База данных
└─────────────────┘
```

### Компоненты

- **Models** — ORM модели (Job, Vacancy, Attributes)
- **Repositories** — слой доступа к данным с базовым CRUD
- **Services** — бизнес-логика и валидация
- **Parsers** — модули парсинга с использованием Playwright
- **API** — FastAPI endpoints для веб-интерфейса
- **UI** — статические HTML/CSS/JS файлы

## 🛠️ Технологический стек

### Backend

- **Python 3.12+** — основной язык программирования
- **FastAPI** — современный веб-фреймворк для API
- **Tortoise ORM** — асинхронная ORM для работы с БД
- **SQLite** — база данных (с поддержкой PostgreSQL)
- **Pydantic** — валидация данных и настройки
- **Structlog** — структурированное логирование
- **Playwright** — автоматизация браузера для парсинга
- **RapidFuzz** — fuzzy matching для дедупликации

### Frontend

- **HTML5/CSS3** — чистый HTML и CSS
- **Vanilla JavaScript** — без фреймворков

### Инфраструктура

- **Poetry** — управление зависимостями
- **Docker** — контейнеризация
- **Aerich** — миграции базы данных

## 📁 Структура проекта

```
lab1/
├── src/
│   ├── core/              # Ядро приложения
│   │   ├── config.py      # Настройки (Pydantic Settings)
│   │   ├── database.py    # Конфигурация Tortoise ORM
│   │   └── logger_setup.py # Настройка логирования
│   │
│   ├── models/             # ORM модели
│   │   ├── jobs.py         # Модель профессии
│   │   ├── vacancies.py   # Модель вакансии
│   │   └── attributes.py  # Дополнительные атрибуты
│   │
│   ├── reps/       # Слой доступа к данным
│   │   ├── base.py        # Базовый репозиторий
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── services/           # Бизнес-логика
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── schemas/            # Pydantic схемы
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── parsers/            # Парсеры сайтов
│   │   ├── parserhh.py    # HeadHunter парсер
│   │   ├── parsersuperjob.py
│   │   └── parserzarplataru.py
│   │
│   ├── scripts/            # Утилиты
│   │   └── deduplicate_jobs_by_title.py
│   │
│   ├── design/                  # Фронтенд
│   │   ├── index.html      # Главная страница поиска
│   │   └── product.html    # Страница деталей вакансии
│   │
│   └── main.py             # Точка входа FastAPI
│
├── migrations/             # Миграции базы данных
├── browse_fingerprints/    # Профили браузеров для парсинга
├── screenshots/            # Скриншоты (для отладки)
├── parser_lab.sqlite       # База данных SQLite
│
├── Dockerfile              # Docker образ
├── docker-compose.yml      # Docker Compose конфигурация
├── pyproject.toml          # Poetry зависимости
└── README.md              # Документация
```

## 🚀 Установка и запуск

### Требования

- Python 3.12+
- Poetry
- Docker (опционально)

### Локальная установка

1. **Клонируйте репозиторий**

```bash
git clone <repository-url>
cd first_lab
```

2. **Установите зависимости**

```bash
poetry install
```

3. **Настройте переменные окружения** (опционально)

Создайте файл `.env`:

```env
DEBUG=True
ENVIRONMENT=dev
APP_VERSION=0.1.0
```

4. **Инициализируйте базу данных**

База данных будет создана автоматически при первом запуске. Для применения миграций:

```bash
poetry run aerich upgrade
```

5. **Запустите приложение**

```bash
poetry run uvicorn src.main:app --reload
```

Приложение будет доступно по адресу: `http://localhost:8000`

### Запуск через Docker

1. **Соберите образ**

```bash
docker-compose build
```

2. **Запустите контейнер**

```bash
docker-compose up -d
```

3. **Проверьте логи**

```bash
docker-compose logs -f
```

Приложение будет доступно по адресу: `http://localhost:8000`

## 📖 Использование

### Веб-интерфейс

1. Откройте браузер и перейдите на `http://localhost:8000`
2. Введите поисковый запрос (например, "разработчик", "менеджер")
3. Просмотрите список найденных профессий с минимальной зарплатой и количеством предложений
4. Нажмите "Подробнее" для просмотра всех вакансий по выбранной профессии

### Парсинг вакансий

Для сбора вакансий с сайтов используйте парсеры:

```bash
# HeadHunter
poetry run python -m src.parsers.hh_parser

# SuperJob
poetry run python -m src.parsers.superjob_parser

# Zarplata
poetry run python -m src.parsers.zarplataru_parser
```

### Дедупликация вакансий

После парсинга выполните дедупликацию для объединения похожих профессий:

```bash
poetry run python -m src.scripts.deduplicate_jobs_by_title
```

## 🔌 API документация

### Endpoints

#### `GET /`

Главная страница с поиском вакансий.

#### `GET /search?q={query}`

Поиск профессий по названию и описанию вакансий.

**Параметры:**

- `q` (обязательный) — поисковый запрос (минимум 1 символ)

**Пример запроса:**

```bash
curl "http://localhost:8000/search?q=разработчик"
```

**Пример ответа:**

```json
{
  "total": 5,
  "items": [
    {
      "job_id": 1,
      "title": "Python разработчик",
      "min_salary": 80000,
      "offers_count": 12,
      "sites": ["hh.ru", "superjob.ru"]
    }
  ]
}
```

#### `GET /product/{job_id}`

Получение детальной информации о профессии и всех связанных вакансиях.

**Параметры:**

- `job_id` (path) — ID профессии

**Пример запроса:**

```bash
curl "http://localhost:8000/product/1"
```

**Пример ответа:**

```json
{
  "job_id": 1,
  "title": "Python разработчик",
  "offers_count": 12,
  "min_salary": 80000,
  "max_salary": 200000,
  "sites": ["hh.ru", "superjob.ru"],
  "offers": [
    {
      "id": 1,
      "website_name": "hh.ru",
      "website_url": "https://hh.ru/vacancy/123",
      "salary": "от 100 000 до 150 000 руб.",
      "parsed_salary_from": 100000,
      "parsed_salary_to": 150000,
      "company_name": "ООО Компания",
      "experience": "от 3 лет",
      "schedule": "Полный день",
      "work_format": "Удаленно",
      "employment_type": "Полная занятость"
    }
  ]
}
```

#### `GET /product-page/{job_id}`

HTML-страница с деталями профессии.

### Интерактивная документация

FastAPI автоматически генерирует интерактивную документацию:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤖 Парсеры

### HeadHunter Parser (`hh_parser.py`)

Парсер для сайта HeadHunter.ru.

**Особенности:**

- Автоматическое закрытие всплывающих окон
- Навигация по страницам результатов
- Парсинг всех карточек вакансий на странице
- Извлечение детальной информации с каждой страницы вакансии

**Извлекаемые данные:**

- Название вакансии
- Зарплата
- Компания
- Опыт работы
- График работы
- Формат работы (удаленно/офис)
- Тип занятости
- Описание вакансии

### SuperJob Parser (`superjob_parser.py`)

Парсер для сайта SuperJob.ru.

### Zarplata Parser (`zarplata_parser.py`)

Парсер для сайта Zarplata.ru.

## 💾 База данных

### Модели данных

#### Job (Профессия)

Нормализованное название профессии, к которой привязаны вакансии.

| Поле       | Тип         | Описание           |
| ---------- | ----------- | ------------------ |
| id         | Integer     | Первичный ключ     |
| name       | String(255) | Название профессии |
| created_at | DateTime    | Дата создания      |
| updated_at | DateTime    | Дата обновления    |

#### Vacancy (Вакансия)

Конкретная вакансия с сайта.

| Поле          | Тип          | Описание                                         |
| ------------- | ------------ | ------------------------------------------------ |
| id            | Integer      | Первичный ключ                                   |
| job_id        | ForeignKey   | Связь с Job                                      |
| name          | String(500)  | Название вакансии                                |
| website_name  | String(255)  | Название сайта (hh.ru, superjob.ru, zarplata.ru) |
| salary        | String(500)  | Зарплата (текст)                                 |
| website_url   | String(1000) | URL вакансии                                     |
| original_text | Text         | Полный текст описания                            |
| created_at    | DateTime     | Дата создания                                    |
| updated_at    | DateTime     | Дата обновления                                  |

#### Attributes (Атрибуты)

Дополнительные атрибуты вакансии.

| Поле              | Тип         | Описание          |
| ----------------- | ----------- | ----------------- |
| id                | Integer     | Первичный ключ    |
| vacancy_id        | ForeignKey  | Связь с Vacancy   |
| company_name      | String(500) | Название компании |
| description       | Text        | Описание вакансии |
| payment_frequency | String(500) | Частота выплат    |
| experience        | String(500) | Требуемый опыт    |
| employment_type   | String(500) | Тип занятости     |
| hours             | String(500) | Рабочие часы      |
| schedule          | String(500) | График работы     |
| work_format       | String(500) | Формат работы     |
| skills            | JSON        | Навыки (массив)   |
| created_at        | DateTime    | Дата создания     |
| updated_at        | DateTime    | Дата обновления   |

### Схема базы данных

```
Job (1) ──< (N) Vacancy (1) ──< (N) Attributes
```

- Одна профессия (Job) может иметь множество вакансий (Vacancy)
- Одна вакансия (Vacancy) может иметь множество атрибутов (Attributes)

### Миграции

Проект использует Aerich для управления миграциями:

```bash
# Создание миграции
poetry run aerich migrate

# Применение миграций
poetry run aerich upgrade

# Откат миграции
poetry run aerich downgrade
```

## 🐳 Docker

### Сборка образа

```bash
docker build -t vacancy-parser .
```

### Запуск через Docker Compose

```bash
# Запуск в фоне
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

### Volumes

- `./parser_lab.sqlite:/app/parser_lab.sqlite` — база данных
- `./browse_fingerprints:/app/browse_fingerprints` — профили браузеров для парсинга

## 🔧 Разработка

### Настройка окружения разработки

1. Установите dev-зависимости:

```bash
poetry install --with dev
```

2. Установите pre-commit хуки:

```bash
poetry run pre-commit install
```

### Форматирование кода

```bash
# Black (форматирование)
poetry run black src/

# isort (сортировка импортов)
poetry run isort src/
```

### Линтинг

```bash
# Flake8
poetry run flake8 src/
```

### Тестирование

```bash
# Запуск тестов
poetry run pytest

# С покрытием
poetry run pytest --cov=src
```

### Логирование

Проект использует структурированное логирование через `structlog`. Логи настраиваются в `src/core/logger_setup.py`.

Уровни логирования:

- `DEBUG` — детальная отладочная информация
- `INFO` — общая информация о работе
- `WARNING` — предупреждения
- `ERROR` — ошибки

SQL-запросы отключены в продакшене (уровень WARNING для Tortoise ORM).

## 📝 Конфигурация

Настройки приложения находятся в `src/core/config.py` и могут быть переопределены через переменные окружения:

| Переменная              | Описание                              | По умолчанию          |
| ----------------------- | ------------------------------------- | --------------------- |
| `DEBUG`                 | Режим отладки                         | `False`               |
| `ENVIRONMENT`           | Окружение (dev/prod)                  | `dev`                 |
| `APP_VERSION`           | Версия приложения                     | `0.1.0`               |
| `DATABASE__SQLITE_PATH` | Путь к SQLite БД                      | `./parser_lab.sqlite` |
| `DATABASE__HOST`        | Хост PostgreSQL (опционально)         | `None`                |
| `DATABASE__PORT`        | Порт PostgreSQL (опционально)         | `None`                |
| `DATABASE__USER`        | Пользователь PostgreSQL (опционально) | `None`                |
| `DATABASE__PASSWORD`    | Пароль PostgreSQL (опционально)       | `None`                |
| `DATABASE__NAME`        | Имя БД PostgreSQL (опционально)       | `None`                |

Если указаны все параметры PostgreSQL, приложение автоматически переключится на PostgreSQL вместо SQLite.

## 🎨 UI

Веб-интерфейс реализован на чистом HTML/CSS/JavaScript без использования фреймворков.

**Особенности:**

- Адаптивный дизайн
- Поиск в реальном времени
- Карточки вакансий с детальной информацией
- Плавные анимации
- Адаптивный дизайн для мобильных устройств
