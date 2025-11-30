# Cash Gift AI Backend

AI-powered gift money management system backend service.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy (async)
- **Migrations**: Alembic
- **Cache**: Redis
- **AI Services**: KIMI LLM API + Tencent Cloud OCR

## Project Structure

```
backend/
├── app/
│   ├── api/           # API routes
│   │   └── v1/        # API version 1
│   ├── core/          # Core configuration
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas
│   ├── services/      # Business logic
│   └── main.py        # FastAPI application entry
├── alembic/           # Database migrations
├── tests/             # Test files
├── pyproject.toml     # Project dependencies
└── alembic.ini        # Alembic configuration
```

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. Install dependencies:
```bash
pip install -e ".[dev]"
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start development server:
```bash
uvicorn app.main:app --reload
```

## Testing

```bash
pytest
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
