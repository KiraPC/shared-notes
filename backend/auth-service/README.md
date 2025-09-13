# 🔐 SharedNotes Auth Service

Authentication and user management microservice for the SharedNotes system.

## 🏗️ Architecture

- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL (user data and refresh tokens)
- **Authentication**: JWT (JSON Web Tokens) with refresh token rotation
- **Password Security**: bcrypt hashing
- **Logging**: Structured JSON logging with Fluent Bit integration
- **Monitoring**: Request/response tracking and performance metrics
- **Documentation**: OpenAPI/Swagger auto-generated
- **Container**: Docker ready

## 📁 Project Structure

```text
auth-service/
├── .infra/             # Helm templates for k8s deploy
├── app/
│   ├── core/           # Configuration, database, security, logging
│   ├── middleware/     # Request logging and monitoring
│   ├── models/         # SQLAlchemy models (User, RefreshToken)
│   ├── schemas/        # Pydantic schemas for validation
│   ├── services/       # Business logic (User, JWT, RefreshToken)
│   └── routers/        # API endpoints (RESTful)
├── tests/              # Test suite
├── main.py             # FastAPI application entry point
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container configuration
├── Jenkinsfile         # Build pipeline
├── Jenkinsfile.release # Release pipeline
└── .env.example        # Environment variables template
```

## 📊 Structured Logging

### JSON Logging Features

- **Service Identification**: `ms-name: auth-service` for log aggregation
- **Request Tracking**: HTTP method, path, response time, status codes
- **User Context**: User ID and username when available
- **Error Tracking**: Structured error logging with stack traces
- **Performance Monitoring**: Response time tracking for SLA monitoring

### Log Output Example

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

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+

### Docker Deployment

```bash
# Build container
docker build -t sharednotes-auth .

# Run container
docker run -p 8001:8001 sharednotes-auth
```

### Docker Compose (Recommended)

```bash
# From project root
docker compose -f docker-compose.dev.yml up -d
```

## API Documentation

When the service is running:

- **Swagger UI**: <http://localhost:8001/docs>
- **ReDoc**: <http://localhost:8001/redoc>
- **OpenAPI JSON**: <http://localhost:8001/openapi.json>

## RESTful API Endpoints

### Health & Monitoring

```http
GET  /health/          # Service health check
```

### User Management

```http
POST   /api/v1/users/              # Register new user
GET    /api/v1/users/{user_id}     # Get user profile
PUT    /api/v1/users/{user_id}     # Update user profile
DELETE /api/v1/users/{user_id}     # Deactivate user account
GET    /api/v1/users/search        # Search users by username
```

### Session Management (Authentication)

```http
POST   /api/v1/sessions/           # Login (create session)
GET    /api/v1/sessions/           # List user active sessions
DELETE /api/v1/sessions/           # Logout from all devices
DELETE /api/v1/sessions/{id}       # Logout from specific session
```

### Token Management

```http
POST   /api/v1/tokens/             # Refresh access token
```

## 🔐 Authentication System

### JWT Implementation

- **Access Token**: Short-lived (30 minutes), used for API authorization
- **Refresh Token**: Long-lived (7 days), stored securely in database
- **Token Rotation**: Automatic refresh token rotation for enhanced security
- **Multi-Device**: Support for multiple active sessions per user

### Security Features

- **bcrypt Password Hashing**: Configurable rounds (default: 12)
- **Refresh Token Hashing**: SHA256 hashed tokens in database
- **Session Tracking**: IP address and User-Agent logging
- **Token Validation**: Type checking (access vs refresh)
- **Secure Logout**: Database-based token invalidation

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 📊 Database Schema

### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Refresh Tokens Table

```sql
CREATE TABLE refresh_tokens (
    id VARCHAR(36) PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    token_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500)
);
```

## 🔧 Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/sharednotes_auth

# JWT Settings
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security
BCRYPT_ROUNDS=12

# CORS
ALLOWED_HOSTS=["*"]

# Application
DEBUG=true
APP_NAME=SharedNotes Auth Service
LOG_LEVEL=INFO
```

## ✅ Implementation Status

### ✅ Completed Features

- [x] FastAPI application setup
- [x] PostgreSQL database integration
- [x] SQLAlchemy models (User, RefreshToken)
- [x] JWT authentication system with refresh tokens
- [x] Password hashing with bcrypt
- [x] RESTful API endpoints
- [x] Session management with database storage
- [x] User registration and profile management
- [x] Multi-device session support
- [x] Comprehensive API documentation
- [x] Docker containerization
- [x] Health check endpoints
- [x] Input validation with Pydantic
- [x] CORS configuration
- [x] Structured JSON logging
- [x] Request/response middleware for monitoring

### 🚧 Todo/Future Enhancements

- [ ] Email verification system
- [ ] Password reset functionality
- [ ] OAuth2 integration (Google, GitHub)
- [ ] Metrics endpoint for Prometheus monitoring
- [ ] User roles and permissions
- [ ] Account lockout after failed attempts
- [ ] Two-factor authentication (2FA)

## 🏗️ Architecture Flow

```text
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Client    │───▶│ Auth Service │───▶│ PostgreSQL  │
│             │    │   (FastAPI)  │    │  Database   │
└─────────────┘    └──────────────┘    └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │Other Services│
                   │(JWT Verify) │
                   └─────────────┘
```

### Authentication Flow

1. **POST /users/** → User Registration → User created in DB
2. **POST /sessions/** → Login → JWT tokens + Refresh token stored
3. **API Requests** → JWT validation → Access granted/denied
4. **POST /tokens/** → Token refresh → New access token issued
5. **DELETE /sessions/** → Logout → Refresh token invalidated
