# Local AI Agent Platform - Setup Script (Windows)
# This script helps set up the development environment

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Local AI Agent Platform - Setup Wizard" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check Node.js
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found! Please install Node.js 18+ from https://nodejs.org/" -ForegroundColor Red
    exit 1
}

# Check Python
try {
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.12+ from https://www.python.org/" -ForegroundColor Red
    exit 1
}

# Check Docker
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ Docker not found. You'll need to install PostgreSQL and Redis manually." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 1: Starting Database Services" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$useDocker = Read-Host "Do you want to start PostgreSQL and Redis using Docker? (y/n)"

if ($useDocker -eq 'y') {
    Write-Host "Starting Docker services..." -ForegroundColor Yellow
    docker-compose up -d postgres redis
    Write-Host "✓ Database services started!" -ForegroundColor Green
    Write-Host "  - PostgreSQL: localhost:5432" -ForegroundColor Gray
    Write-Host "  - Redis: localhost:6379" -ForegroundColor Gray
} else {
    Write-Host "⚠ Make sure PostgreSQL (port 5432) and Redis (port 6379) are running." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 2: Backend Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location backend

# Create virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created!" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment and install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
Write-Host "✓ Python dependencies installed!" -ForegroundColor Green

# Setup environment file
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ .env file created! Please edit it with your settings." -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Wait for database to be ready
Write-Host "Waiting for database to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Yellow
try {
    alembic upgrade head
    Write-Host "✓ Database initialized!" -ForegroundColor Green
} catch {
    Write-Host "⚠ Database initialization failed. Please check your PostgreSQL connection." -ForegroundColor Yellow
}

Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 3: Frontend Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location frontend

# Install npm dependencies
Write-Host "Installing Node.js dependencies (this may take a while)..." -ForegroundColor Yellow
npm install
Write-Host "✓ Node.js dependencies installed!" -ForegroundColor Green

# Setup environment file
if (-not (Test-Path ".env.local")) {
    Write-Host "Creating .env.local file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env.local
    Write-Host "✓ .env.local file created!" -ForegroundColor Green
} else {
    Write-Host "✓ .env.local file already exists" -ForegroundColor Green
}

Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Edit backend/.env with your configuration" -ForegroundColor White
Write-Host "   - Update database credentials if needed" -ForegroundColor Gray
Write-Host "   - Set SECRET_KEY and ENCRYPTION_KEY" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the backend server:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start the frontend server (in new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open your browser:" -ForegroundColor White
Write-Host "   - Frontend: http://localhost:3000" -ForegroundColor Gray
Write-Host "   - Backend API Docs: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "For more information, see README.md and Project-Documentation.md" -ForegroundColor Cyan
Write-Host ""
