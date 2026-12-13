# Job Vacancy Aggregator & Parser

A web application for collecting job listings from popular job boards (**HeadHunter**, **SuperJob**, and **Zarplata.ru**) with search, deduplication, and detailed vacancy views.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Parsers](#parsers)
- [Database](#database)
- [Configuration](#configuration)

## 🎯 Project Overview

The project consists of two main components:

1. **Parsers** — automated job scraping from HeadHunter, SuperJob, and Zarplata.ru using Playwright.
2. **Web Application** — FastAPI backend with a clean frontend for searching and browsing aggregated job listings.

### Key Features

- ✅ Automated scraping across three major job boards
- ✅ Job title deduplication using fuzzy matching (`RapidFuzz`)
- ✅ Full-text search across job titles and descriptions
- ✅ Detailed breakdown of each job listing
- ✅ Aggregation of offers from multiple platforms under a unified profession entry
- ✅ Salary parsing and normalization
- ✅ Extraction of structured attributes (company, experience, schedule, work format, skills)

## 🏗️ Architecture

The project follows layered clean architecture principles:

```
┌─────────────────┐
│   FastAPI API   │  ← REST API endpoints
└────────┬────────┘
         │
┌────────▼────────┐
│    Services     │  ← Business logic
└────────┬────────┘
         │
┌────────▼────────┐
│  Repositories   │  ← Data access layer
└────────┬────────┘
         │
┌────────▼────────┐
│   Models (ORM)  │  ← Tortoise ORM models
└────────┬────────┘
         │
┌────────▼────────┐
│   SQLite DB     │  ← Database (or PostgreSQL)
└─────────────────┘
```

### Components

- **Models** — ORM models (`Job`, `Vacancy`, `Attributes`)
- **Repositories** — data access layer with base CRUD operations
- **Services** — business logic and validation
- **Parsers** — Playwright-based web scrapers
- **API** — FastAPI endpoints serving JSON and HTML views
- **Design** — static HTML/CSS/JS frontend

## 🛠️ Tech Stack

### Backend

- **Python 3.12+**
- **FastAPI** — modern async web framework
- **Tortoise ORM** — asynchronous ORM
- **SQLite** (with optional **PostgreSQL** support)
- **Pydantic / Pydantic Settings** — data validation and configuration
- **Structlog** — structured logging
- **Playwright** — browser automation for scraping
- **RapidFuzz** — fuzzy string matching for deduplication

### Frontend

- **HTML5 / CSS3**
- **Vanilla JavaScript**

### Infrastructure

- **Aerich** — database migrations

## 📁 Project Structure

```
job-vacancy-aggregator/
├── src/
│   ├── core/                     # Core configuration
│   │   ├── config.py             # Pydantic Settings
│   │   ├── database.py           # Tortoise ORM setup
│   │   └── logger_setup.py       # Structlog configuration
│   │
│   ├── models/                   # ORM models
│   │   ├── jobs.py               # Job (normalized profession)
│   │   ├── vacancies.py          # Vacancy (source listing)
│   │   └── attributes.py         # Extended vacancy attributes
│   │
│   ├── reps/                     # Data access repositories
│   │   ├── base.py
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── services/                 # Business logic
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── schemas/                  # Pydantic schemas
│   │   ├── jobs.py
│   │   ├── vacancies.py
│   │   └── attributes.py
│   │
│   ├── parsers/                  # Site scrapers
│   │   ├── parserhh.py           # HeadHunter parser
│   │   ├── parsersuperjob.py     # SuperJob parser
│   │   └── parserzarplataru.py   # Zarplata.ru parser
│   │
│   ├── scripts/                  # Utilities
│   │   └── deduplicate_jobs_by_title.py
│   │
│   ├── design/                   # Frontend templates
│   │   ├── index.html            # Search page
│   │   └── product.html          # Job detail page
│   │
│   └── main.py                   # FastAPI entry point
│
├── migrations/                   # Aerich DB migrations
├── parser_lab.sqlite             # Pre-populated SQLite database
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.12+

### Local Setup

1. **Clone the repository**

```bash
git clone https://github.com/lilachtune/job-vacancy-aggregator.git
cd job-vacancy-aggregator
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure environment variables** (optional)

Create a `.env` file (see `.env.example`):

```env
DEBUG=True
ENVIRONMENT=dev
APP_VERSION=0.1.0
```

4. **Run the application**

```bash
python -m uvicorn src.main:app --reload
```

The app will be available at `http://localhost:8000`.

## 📖 Usage

1. Open `http://localhost:8000` in your browser.
2. Enter a search query (e.g., `"разработчик"`, `"менеджер"`).
3. Browse matching professions with minimum salary and offer counts.
4. Click **"Подробнее"** to view all aggregated listings for a profession.

## 🔌 API Documentation

### Endpoints

- `GET /` — Main search page.
- `GET /search?q={query}` — Search professions by job title and description (`q` min length 1).
- `GET /product/{job_id}` — Detailed JSON response with profession summary (`min_salary`, `max_salary`, `offers_count`, `sites`) and all linked vacancy offers.
- `GET /product-page/{job_id}` — HTML detail page for a profession.

### Interactive Docs

FastAPI automatically serves OpenAPI docs:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤖 Parsers

- **HeadHunter (`src/parsers/parserhh.py`)** — dismisses popups, paginates search results, scrapes listing cards and detailed vacancy pages (title, salary, company, experience, schedule, work format, employment type, description).
- **SuperJob (`src/parsers/parsersuperjob.py`)** — scrapes job listings from SuperJob.ru.
- **Zarplata (`src/parsers/parserzarplataru.py`)** — scrapes job listings from Zarplata.ru.

## 💾 Database

### Data Models

```
Job (1) ──< (N) Vacancy (1) ──< (N) Attributes
```

- **`Job`**: Normalized profession title (`id`, `name`, `created_at`, `updated_at`).
- **`Vacancy`**: Individual listing linked to a `Job` (`id`, `job_id`, `name`, `website_name`, `salary`, `website_url`, `original_text`, timestamps).
- **`Attributes`**: Structured attributes linked to a `Vacancy` (`company_name`, `description`, `payment_frequency`, `experience`, `employment_type`, `hours`, `schedule`, `work_format`, `skills` JSON array).

### Migrations (Aerich)

```bash
aerich migrate
aerich upgrade
aerich downgrade
```

## 📝 Configuration

Settings are managed in `src/core/config.py` and can be overridden via environment variables:

| Variable                | Description                        | Default               |
| ----------------------- | ---------------------------------- | --------------------- |
| `DEBUG`                 | Debug mode                         | `False`               |
| `ENVIRONMENT`           | Environment (`dev`/`prod`)         | `dev`                 |
| `APP_VERSION`           | Application version                | `0.1.0`               |
| `DATABASE__SQLITE_PATH` | Path to SQLite database            | `./parser_lab.sqlite` |
| `DATABASE__HOST`        | PostgreSQL host (optional)         | `None`                |
| `DATABASE__PORT`        | PostgreSQL port (optional)         | `None`                |
| `DATABASE__USER`        | PostgreSQL user (optional)         | `None`                |
| `DATABASE__PASSWORD`    | PostgreSQL password (optional)     | `None`                |
| `DATABASE__NAME`        | PostgreSQL database name (optional)| `None`                |

If all PostgreSQL parameters are provided, the application automatically switches from SQLite to PostgreSQL.
