# AI Business Email Assistant Backend

This folder contains the backend service for the AI Business Email Assistant.

## Requirements

- Python 3.11+
- PostgreSQL

## Install

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Database migrations

Render uses PostgreSQL. Before starting the app on Render, run:

```bash
alembic upgrade head
```

You can also run the same command locally after setting DATABASE_URL.

## Endpoints

- `GET /` - basic welcome endpoint
- `GET /health` - health check
