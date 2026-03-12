#!/bin/bash

# Local AI Agent Platform - Setup Script (Linux/Mac)
# This script helps set up the development environment

echo "========================================"
echo "Local AI Agent Platform - Setup Wizard"
echo "========================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Node.js found: $NODE_VERSION${NC}"
else
    echo -e "${RED}✗ Node.js not found! Please install Node.js 18+ from https://nodejs.org/${NC}"
    exit 1
fi

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python found: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}✗ Python not found! Please install Python 3.12+ from https://www.python.org/${NC}"
    exit 1
fi

# Check Docker
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✓ Docker found: $DOCKER_VERSION${NC}"
else
    echo -e "${YELLOW}⚠ Docker not found. You'll need to install PostgreSQL and Redis manually.${NC}"
fi

echo ""
echo "========================================"
echo "Step 1: Starting Database Services"
echo "========================================"

read -p "Do you want to start PostgreSQL and Redis using Docker? (y/n): " USE_DOCKER

if [ "$USE_DOCKER" = "y" ]; then
    echo -e "${YELLOW}Starting Docker services...${NC}"
    docker-compose up -d postgres redis
    echo -e "${GREEN}✓ Database services started!${NC}"
    echo -e "  - PostgreSQL: localhost:5432"
    echo -e "  - Redis: localhost:6379"
else
    echo -e "${YELLOW}⚠ Make sure PostgreSQL (port 5432) and Redis (port 6379) are running.${NC}"
fi

echo ""
echo "========================================"
echo "Step 2: Backend Setup"
echo "========================================"

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created!${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment and install dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
echo -e "${GREEN}✓ Python dependencies installed!${NC}"

# Setup environment file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created! Please edit it with your settings.${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# Wait for database to be ready
echo -e "${YELLOW}Waiting for database to be ready...${NC}"
sleep 5

# Initialize database
echo -e "${YELLOW}Initializing database...${NC}"
if alembic upgrade head; then
    echo -e "${GREEN}✓ Database initialized!${NC}"
else
    echo -e "${YELLOW}⚠ Database initialization failed. Please check your PostgreSQL connection.${NC}"
fi

cd ..

echo ""
echo "========================================"
echo "Step 3: Frontend Setup"
echo "========================================"

cd frontend

# Install npm dependencies
echo -e "${YELLOW}Installing Node.js dependencies (this may take a while)...${NC}"
npm install
echo -e "${GREEN}✓ Node.js dependencies installed!${NC}"

# Setup environment file
if [ ! -f ".env.local" ]; then
    echo -e "${YELLOW}Creating .env.local file from template...${NC}"
    cp .env.example .env.local
    echo -e "${GREEN}✓ .env.local file created!${NC}"
else
    echo -e "${GREEN}✓ .env.local file already exists${NC}"
fi

cd ..

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${CYAN}Next steps:${NC}"
echo ""
echo -e "${NC}1. Edit backend/.env with your configuration${NC}"
echo -e "   - Update database credentials if needed"
echo -e "   - Set SECRET_KEY and ENCRYPTION_KEY"
echo ""
echo -e "${NC}2. Start the backend server:${NC}"
echo -e "   cd backend"
echo -e "   source venv/bin/activate"
echo -e "   uvicorn app.main:app --reload"
echo ""
echo -e "${NC}3. Start the frontend server (in new terminal):${NC}"
echo -e "   cd frontend"
echo -e "   npm run dev"
echo ""
echo -e "${NC}4. Open your browser:${NC}"
echo -e "   - Frontend: http://localhost:3000"
echo -e "   - Backend API Docs: http://localhost:8000/docs"
echo ""
echo -e "${CYAN}For more information, see README.md and Project-Documentation.md${NC}"
echo ""
