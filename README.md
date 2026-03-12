# Local AI Agent Platform

Privacy-first, hybrid local-cloud AI agent platform for running AI models locally with optional cloud provider integration.

## 🎯 Project Overview

This platform enables users to:
- **Run AI models locally** (LM Studio, Ollama, llama.cpp)
- **Create custom AI agents** with dynamic prompt engineering
- **Chat in real-time** with streaming responses
- **Work offline** with automatic cloud sync when online
- **Maintain privacy** with local-first architecture
- **Scale to cloud** providers (OpenAI, Claude, etc.) when needed

## 🏗️ Architecture

- **Frontend**: Next.js 14+ (App Router), TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.12+, SQLAlchemy (Async)
- **Database**: PostgreSQL (local) + Supabase (cloud sync)
- **Cache/Queue**: Redis + Celery
- **AI Runtime**: llama.cpp / Ollama for local models

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ or 20+
- **Python** 3.12+
- **PostgreSQL** 15+
- **Redis** 7+
- **Git**

### 1. Clone Repository

```bash
git clone <repository-url>
cd Agentic-System
```

### 2. Start Database Services

```bash
# Start PostgreSQL + Redis using Docker Compose
docker-compose up -d

# Or start with management tools (pgAdmin, Redis Commander)
docker-compose --profile tools up -d

# Verify services are running
docker-compose ps
```

### 3. Setup Backend

```bash
cd backend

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

# Copy and configure environment
cp .env.example .env
# Edit .env with your settings

# Initialize database
alembic upgrade head
python scripts/init_db.py

# Run backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 4. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env.local
# Edit .env.local with your settings

# Run development server
npm run dev
```

Frontend will be available at: http://localhost:3000

### 5. Start Background Workers (Optional)

```bash
cd backend

# Activate venv if not already active
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Start Celery worker
celery -A app.workers.sync_worker worker --loglevel=info --pool=solo
```

## 📁 Project Structure

```
Agentic-System/
├── frontend/              # Next.js frontend application
│   ├── src/
│   │   ├── app/          # App Router pages
│   │   ├── components/   # React components
│   │   ├── hooks/        # Custom hooks
│   │   ├── lib/          # Utilities
│   │   ├── store/        # State management
│   │   ├── styles/       # Global styles
│   │   └── types/        # TypeScript types
│   └── public/           # Static assets
│
├── backend/              # FastAPI backend application
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── core/        # Core configuration
│   │   ├── models/      # Database models
│   │   ├── repositories/# Data access layer
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── services/    # Business logic
│   │   ├── utils/       # Utilities
│   │   └── workers/     # Background tasks
│   ├── alembic/         # Database migrations
│   ├── tests/           # Test suite
│   └── scripts/         # Utility scripts
│
├── docker-compose.yml    # Docker services
└── Project-Documentation.md  # Comprehensive docs
```

## 🛠️ Development Tools

### Database Management

- **pgAdmin**: http://localhost:5050 (if started with `--profile tools`)
  - Email: admin@aiagent.local
  - Password: admin

- **Redis Commander**: http://localhost:8081 (if started with `--profile tools`)

### Code Quality

```bash
# Backend
cd backend
black .                    # Format code
flake8 .                   # Lint code
mypy app/                  # Type checking
pytest                     # Run tests

# Frontend
cd frontend
npm run lint               # Lint code
npm run type-check         # Type checking
```

## 📊 System Requirements

### Minimum Requirements (Development & Demo)
- **CPU**: Intel i5-10310U or equivalent
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 10GB free space
- **GPU**: Not required (CPU inference optimized)

### Optimizations for Low-End Systems
- Reduced connection pooling (5 connections)
- Lazy model loading
- Memory-efficient context windows (2048-4096 tokens)
- CPU-optimized inference
- Resource monitoring and limits
- Small model recommendations (≤4GB)

## 🔐 Security

- JWT-based authentication
- Password hashing with bcrypt
- AES-256 encryption for API tokens
- Rate limiting on all endpoints
- CORS configuration
- SQL injection prevention
- Input validation with Pydantic

## 📚 Documentation

- **[Project Documentation](./Project-Documentation.md)**: Comprehensive development guide
- **[API Documentation](http://localhost:8000/docs)**: Interactive API docs (when backend is running)
- **[Frontend README](./frontend/README.md)**: Frontend-specific documentation
- **[Backend README](./backend/README.md)**: Backend-specific documentation

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest                           # Run all tests
pytest --cov=app                 # With coverage
pytest tests/unit/              # Unit tests only
pytest tests/integration/        # Integration tests only
```

### Frontend Tests
```bash
cd frontend
npm test                         # Run tests (when implemented)
```

## 🚢 Deployment

### Production Build

```bash
# Frontend
cd frontend
npm run build
npm start

# Backend
cd backend
gunicorn app.main:app --workers 2 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment (Coming Soon)
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 📈 Development Progress

See [progress.md](./progress.md) for current development status and roadmap.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](./LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Next.js](https://nextjs.org/) - React framework
- [llama.cpp](https://github.com/ggerganov/llama.cpp) - Local model inference
- [shadcn/ui](https://ui.shadcn.com/) - Beautiful UI components
- [Supabase](https://supabase.com/) - Cloud database platform

## 📞 Support

For questions or issues, please:
- Open an issue on GitHub
- Check the documentation
- Review the API docs at http://localhost:8000/docs

---

**Built with ❤️ for privacy-conscious AI enthusiasts**
