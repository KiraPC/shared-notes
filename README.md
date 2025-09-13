# SharedNotes

A modern, full-stack note-taking application built with microservices architecture.

## 🏗️ Architecture

This project consists of three main services:

- **Frontend** - SvelteKit 5 with TypeScript and TailwindCSS ([README](./frontend/README.md))
- **Auth Service** - FastAPI authentication microservice ([README](./backend/auth-service/README.md) to view exposed APIs)
- **Notes Service** - FastAPI notes management microservice ([README](./backend/notes-service/README.md) to view exposed APIs)
- **Database** - PostgreSQL (separate instances for each service)
- **Search Engine** - OpenSearch for full-text search capabilities
- **Logging Stack** - Fluent Bit + OpenSearch for centralized logging

## 📊 Centralized Logging & Monitoring

### Architecture Overview

```text
                                                       ┌─────────────┐
            ┌─────────────────┐                        │             │
            │                 │                        │             │
            │    Frontend     ├────────────────────────►             │
            │                 │                        │             │
            └───────────────┬┬┘     ┌─────────────┐    │             │
                            ││      │             │    │             │
                            │└──────►     Auth    ├────►             │
                            │       │             │    │             │
                            │       └───────┬─────┘    │             │
                            │               │          │             │
                            │         ┌─────▼────┐     │    Fluent   │
                            │         │          │     │     Bit     │
                            │         │ Postgres │     │             │
                            │         │  Auth    │     │             │
                            │         └──────────┘     │             │
                            │                          │             │
┌──────────┐         ┌──────▼──────────┐               │             │
│ Postgres │         │                 │               │             │
│   Note   ◄─────────┤    Notes        ├───────────────►             │
│          │         │                 │               │             │
└────┬─────┘         └─────────────────┘               │             │
     │                                                 │             │
     │                                                 └─────────────┘
     │                                                        │       
     │                                                        │       
     │                                                        │       
     │               ┌────────────────────────────────────────▼──────┐
     │               │                                               │
     └───────────────►                  OpenSearch                   │
                     │                                               │
                     │                                               │
                     └───────────────────────────────────────────────┘
                                             ▲                        
                                             │                        
                                             │                        
                                   ┌─────────┴───────┐                
                                   │                 │                
                                   │    Dashboard    │                
                                   │                 │                
                                   └─────────────────┘                          
```

### Structured JSON Logging

All services produce structured JSON logs with consistent schema:

```json
{
  "timestamp": "2025-09-12T08:30:15Z",
  "level": "INFO",
  "ms-name": "auth-service",
  "event_type": "http_response",
  "method": "POST",
  "path": "/api/v1/sessions/",
  "status_code": 201,
  "response_time_ms": 45.2,
  "user_id": "123",
  "client_ip": "192.168.1.100"
}
```

### Service Identification

Each service has unique identifiers for log aggregation:

- `ms-name: auth-service` - Authentication service logs
- `ms-name: notes-service` - Notes management service logs  
- `ms-name: frontend-sveltekit` - Frontend application logs

### Log Collection Pipeline

1. **Application Logs** → Structured JSON format
2. **Docker Containers** → Fluentd logging driver
3. **Fluent Bit** → Log collection and filtering (JSON only)
4. **OpenSearch** → Indexing and storage (`sharednotes-logs-*`)
5. **Dashboards** → Real-time visualization and analysis

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 22+ (for local development)
- Python 3.13+ (for local development)

### Run with Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd shared-notes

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
- ✅ Tag-based organization and filtering
- ✅ Full-text search across all notes
- ✅ Real-time search indexing

### Security

- ✅ Password hashing with bcrypt
- ✅ SQL injection protection
- ✅ CORS configuration
- ✅ Environment-based configuration

### Monitoring & Observability

- ✅ **Structured JSON logging across all services**
- ✅ **Centralized log collection with Fluent Bit**
- ✅ **Real-time log aggregation in OpenSearch**
- ✅ **HTTP request/response tracking**
- ✅ **Performance metrics and SLA monitoring**

### User Experience

- ✅ Responsive design for all devices
- ✅ Real-time updates
- ✅ Loading states and error handling
- ✅ Clean, modern UI with TailwindCSS
- ✅ Tag management interface
- ✅ Advanced search functionality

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

## 📊 Project Structure

```text
shared-notes/
├── backend/
│   ├── auth-service/          # Authentication microservice
│   │   ├── .infra/            # Kubernetes Helm charts
│   │   │   ├── templates/     # K8s deployment templates
│   │   │   ├── dev/           # Development values
│   │   │   ├── prod/          # Production values
│   │   │   └── Chart.yaml     # Helm chart metadata
│   │   ├── Jenkinsfile        # Build pipeline (dev deployment)
│   │   ├── Jenkinsfile.release # Production release pipeline
│   │   └── app/               # FastAPI application
│   └── notes-service/         # Notes management microservice
│       ├── .infra/            # Kubernetes Helm charts
│       ├── Jenkinsfile        # Build pipeline (dev deployment)
│       ├── Jenkinsfile.release # Production release pipeline
│       └── app/               # FastAPI application with tags/search
├── frontend/                  # SvelteKit frontend application
│   ├── .infra/                # Kubernetes Helm charts
│   ├── Jenkinsfile            # Build pipeline (dev deployment)
│   ├── Jenkinsfile.release    # Production release pipeline
│   └── src/                   # SvelteKit application
├── fluent-bit/                # Log collection configuration
│   ├── fluent-bit.conf        # Docker Compose logging config
│   ├── parsers.conf           # Log parsing rules
│   └── k8s/                   # Kubernetes logging config
│       ├── fluent-bit.conf    # K8s Fluent Bit configuration
├── volumes/                   # Docker volumes (development only)
├── sharingnotes.postman_collection.json # API testing collection
├── docker-compose.dev.yml     # Development environment only
├── docker-compose.prod.yml    # Docker Compose file for running the application in production (as an alternative to Kubernetes deployment)
└── README.md                  # This file
```

## Dashboards & Visualization

- **OpenSearch Dashboards**: <http://localhost:5601>
- **API Documentation**:
  - Auth API: <http://localhost:8001/docs>
  - Notes API: <http://localhost:8002/docs>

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

### DevOps & Infrastructure

- **Local Development**: Docker & Docker Compose
- **Production Orchestration**: Kubernetes cluster
- **CI/CD**: Jenkins pipelines with Git integration
- **Container Registry**: Private Container Registry
- **Package Management**: Helm charts for Kubernetes deployment
- **Networking**: Kubernetes Ingress with SSL/TLS
- **Log Pipeline**: Container → Fluent Bit → OpenSearch → Dashboards
- **Monitoring**: Health checks, metrics endpoints, alerting-ready

### Health Checks

- Frontend: <http://localhost:5173/health>
- Auth API: <http://localhost:8001/health/>
- Notes API: <http://localhost:8002/health/>
