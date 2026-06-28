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

## Endpoints

- `GET /` - basic welcome endpoint
- `GET /health` - health check
