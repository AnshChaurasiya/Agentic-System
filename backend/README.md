# Local AI Agent Platform - Backend

Privacy-first, hybrid local-cloud AI agent platform backend built with FastAPI and Python 3.12+.

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis 7+

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copy environment variables
cp .env.example .env

# Edit .env with your configuration
```

### Database Setup

```bash
# Initialize database (create tables)
alembic upgrade head

# Seed initial data (optional)
python scripts/init_db.py
```

### Running the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the optimized startup script
python -m app.main
```

### Running Background Workers

```bash
# Start Celery worker for background tasks
celery -A app.workers.sync_worker worker --loglevel=info --pool=solo
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_auth.py
```

## 📁 Project Structure

```
app/
├── core/           # Core configuration and security
├── api/            # API routes and endpoints
├── services/       # Business logic layer
├── repositories/   # Database access layer
├── models/         # SQLAlchemy ORM models
├── schemas/        # Pydantic models
├── workers/        # Background tasks (Celery)
└── utils/          # Utility functions
```

## 🔧 Architecture

This backend follows **Clean Architecture** principles:

- **Controllers** (API routes) → Handle HTTP requests/responses
- **Services** → Business logic and orchestration
- **Repositories** → Database operations
- **Models** → Data structures

## 🎯 Key Features

- **Async Everything**: Full async/await support for optimal performance
- **Type Safety**: Complete type hints with mypy validation
- **Repository Pattern**: Clean separation of database concerns
- **Dependency Injection**: FastAPI's DI system used throughout
- **Security**: JWT auth, password hashing, token encryption
- **Optimized**: Designed for low-end systems (8GB RAM minimum)
- **Streaming**: Server-Sent Events for real-time chat
- **Background Tasks**: Celery for sync and heavy operations

## 📊 Performance Optimizations

For low-end systems (8-16GB RAM, weak GPU):

- **Connection pooling**: Limited to 5 concurrent DB connections
- **Lazy loading**: Models loaded on-demand
- **Memory limits**: Max 70% system memory usage
- **CPU inference**: Optimized for CPU-only inference
- **Small models**: Recommended 4GB max model size
- **Context window**: Limited to 2048-4096 tokens
- **Resource monitoring**: psutil tracks system resources

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🔐 Security Features

- JWT-based authentication (HS256)
- Password hashing with bcrypt
- AES-256 encryption for provider tokens
- Rate limiting on all endpoints
- CORS configuration
- SQL injection prevention (parameterized queries)
- Input validation with Pydantic

## 📖 Documentation

See [Project-Documentation.md](../Project-Documentation.md) for comprehensive documentation.
