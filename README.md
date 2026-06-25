# Chess Analyzer

Backend for **Chess Analyzer**, a production-grade chess analysis platform.

API-first Django service built on a HackSoft-style split-settings layout, with
Django REST Framework, JWT authentication (SimpleJWT), and an OpenAPI 3 schema
served via drf-spectacular.

## Stack

- Django 5.2 with split settings (`config/django/{base,local,production,tests}.py`)
- Django REST Framework + drf-spectacular (OpenAPI 3) + SimpleJWT
- django-allauth with its first-party **headless** REST API (account lifecycle
  for the SPA, under `/api/auth/`) — no wrapper layer
- django-cors-headers (Vite dev frontend on `http://localhost:5173`)
- PostgreSQL, WhiteNoise, django-anymail (Brevo)
- pytest + pytest-django + factory_boy for tests
- Managed with [uv](https://docs.astral.sh/uv/)

## Quickstart

```bash
# 1. Install dependencies (creates .venv)
uv sync

# 2. Create your local env file and fill in the values
cp .env.example .env

# 3. Apply database migrations
uv run python manage.py migrate

# 4. Run the development server
uv run python manage.py runserver

# 5. Run the test suite
uv run pytest
```

## API

| Endpoint                     | Description                                       |
| ---------------------------- | ------------------------------------------------- |
| `/api/v1/health/`            | Public health check (`{status, version}`)         |
| `/api/v1/auth/token/`        | Obtain a JWT access/refresh pair (email + password) |
| `/api/v1/auth/token/refresh/`| Refresh the access token (rotates refresh)        |
| `/api/v1/auth/token/logout/` | Blacklist a refresh token (authenticated)         |
| `/api/v1/me/`                | Current user's profile — `GET` / `PATCH`          |
| `/api/v1/accounts/`          | Linked chess accounts — `GET` (list) / `POST` (link) |
| `/api/v1/accounts/{id}/`     | Linked account — `GET` / `PATCH` / `DELETE`       |
| `/api/auth/app/v1/...`       | allauth headless API — "app" client (SPA)         |
| `/api/auth/browser/v1/...`   | allauth headless API — "browser" client           |
| `/api/schema/`               | OpenAPI 3 schema (YAML)                            |
| `/api/docs/`                 | Swagger UI                                         |
