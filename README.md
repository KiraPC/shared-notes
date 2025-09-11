# SharedNotes - Collaborative Note-Taking Platform

A modern, full-stack note-taking application built with microservices architecture, featuring real-time collaboration and secure authentication.

## 🏗️ Architecture

This project consists of three main services:

- **Frontend** - SvelteKit 5 with TypeScript and TailwindCSS ([README](./frontend/README.md))
- **Auth Service** - FastAPI authentication microservice ([README](./backend/auth-service/README.md) to view exposed APIs)
- **Notes Service** - FastAPI notes management microservice ([README](./backend/notes-service/README.md) to view exposed APIs)
- **Database** - PostgreSQL (separate instances for each service)

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 22+ (for local development)
- Python 3.13+ (for local development)

### Run with Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd dtd-assestments

# Start all services
docker compose -f docker-compose.dev.yml up

# Access the application
open http://localhost:5173
```

The application will be available at:

- **Frontend**: <http://localhost:5173>
- **Auth API**: <http://localhost:8001>
- **Notes API**: <http://localhost:8002>

## 📝 Features

### Authentication

- ✅ User registration and login
- ✅ JWT-based authentication with refresh tokens
- ✅ HTTP-only cookies for security
- ✅ Server-side session management

### Notes Management

- ✅ Create, read, update, delete notes
- ✅ Rich text editing interface
- ✅ Note sharing and collaboration
- ✅ Personal and shared note views

### Security

- ✅ Password hashing with bcrypt
- ✅ SQL injection protection
- ✅ CORS configuration
- ✅ Environment-based configuration

### User Experience

- ✅ Responsive design for all devices
- ✅ Real-time updates
- ✅ Loading states and error handling
- ✅ Clean, modern UI with TailwindCSS

## 🛠️ Development

### Local Development Setup

#### Backend Services

```bash
# Auth Service
cd backend/auth-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# Notes Service
cd backend/notes-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

### API Documentation

- **Auth API**: <http://localhost:8001/docs>
- **Notes API**: <http://localhost:8002/docs>

## 🐳 Docker Configuration

### Development Environment

```bash
docker compose -f docker-compose.dev.yml up
```

Features:

- Hot reload for all services
- Volume mounting for development
- Separate PostgreSQL instances
- Health checks for all services

### Production Environment

```bash
docker compose -f docker-compose.prod.yml up
```

Features:

- Optimized builds
- Production-ready configuration
- SSL/TLS support
- Horizontal scaling ready

## 📊 Project Structure

```text
dtd-assestments/
├── backend/
│   ├── auth-service/          # Authentication microservice (see README.md)
│   └── notes-service/         # Notes management microservice (see README.md)
├── frontend/                  # SvelteKit frontend application (see README.md)
├── volumes/                   # Docker volumes for data persistence
├── docker-compose.dev.yml     # Development environment
├── docker-compose.prod.yml    # Production environment (future)
└── README.md                  # This file
```

## 🧪 Testing

### Backend Testing

```bash
# Auth Service
cd backend/auth-service
pytest

# Notes Service
cd backend/notes-service
pytest
```

### Frontend Testing

```bash
cd frontend
npm run test
```

## 🔧 Technology Stack

### FE

- **Framework**: SvelteKit 5
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **Build Tool**: Vite
- **Authentication**: Cookie-based sessions

### BE

- **Framework**: FastAPI
- **Language**: Python 3.11+
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT with bcrypt
- **API Documentation**: OpenAPI/Swagger

### DevOps

- **Containerization**: Docker & Docker Compose
- **Development**: Hot reload, volume mounting
- **Database**: PostgreSQL with persistent volumes
- **Networking**: Internal Docker networking

### Health Checks

- Frontend: <http://localhost:5173/health>
- Auth API: <http://localhost:8001/health/>
- Notes API: <http://localhost:8002/health/>
