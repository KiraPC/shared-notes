# 📝 SharedNotes Notes Service

Notes management and sharing microservice for the SharedNotes system.

## 🏗️ Architecture

- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL (notes data and sharing relationships)
- **Authentication**: JWT validation from Auth Service
- **Authorization**: Owner-based permissions with sharing capabilities
- **Documentation**: OpenAPI/Swagger auto-generated
- **Container**: Docker ready

## 📁 Project Structure

```text
notes-service/
├── app/
│   ├── core/           # Configuration, database, JWT validation
│   ├── models/         # SQLAlchemy models (Note, NoteShare)
│   ├── schemas/        # Pydantic schemas for validation
│   ├── services/       # Business logic (Notes, Shares, Auth validation)
│   └── routers/        # API endpoints (RESTful)
├── tests/              # Test suite
├── main.py             # FastAPI application entry point
├── requirements.txt    # Python dependencies
├── Dockerfile         # Container configuration
└── .env.example       # Environment variables template
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Auth Service running

### Docker Deployment

```bash
# Build container
docker build -t sharednotes-notes .

# Run container
docker run -p 8002:8002 sharednotes-notes
```

### Docker Compose (Recommended)

```bash
# From project root
docker compose -f docker-compose.dev.yml up -d
```

## API Documentation

When the service is running:

- **Swagger UI**: <http://localhost:8002/docs>
- **ReDoc**: <http://localhost:8002/redoc>
- **OpenAPI JSON**: <http://localhost:8002/openapi.json>

## RESTful API Endpoints

### Health & Monitoring

```http
GET  /health/          # Service health check
```

### Notes Management

```http
POST   /api/v1/notes/              # Create new note
GET    /api/v1/notes/              # List user's own notes
GET    /api/v1/notes/shared        # List notes shared with user
GET    /api/v1/notes/{note_id}     # Get specific note details
PUT    /api/v1/notes/{note_id}     # Update note (owner only)
DELETE /api/v1/notes/{note_id}     # Delete note (owner only)
```

### Note Sharing

```http
POST   /api/v1/notes/{note_id}/shares         # Share note with user
GET    /api/v1/notes/{note_id}/shares         # List note shares
DELETE /api/v1/notes/{note_id}/shares/{id}    # Remove share (owner only)
```

## 🔐 Authentication Integration

### JWT Token Validation

All API endpoints require valid JWT token from Auth Service:

```http
Authorization: Bearer <jwt_access_token>
```

### Permission System

- **Note Owner**: Full CRUD permissions (create, read, update, delete)
- **Shared User**: Read-only access to shared notes
- **JWT Validation**: Real-time token verification with Auth Service

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 📊 Database Schema

### Notes Table

```sql
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    owner_id INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Note Shares Table

```sql
CREATE TABLE note_shares (
    id SERIAL PRIMARY KEY,
    note_id INTEGER REFERENCES notes(id) ON DELETE CASCADE,
    shared_with_user_id INTEGER NOT NULL,
    shared_with_username VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(note_id, shared_with_user_id)
);
```

## 🔧 Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5433/sharednotes_notes

# Auth Service Integration
AUTH_SERVICE_URL=http://localhost:8001
SECRET_KEY=your-super-secret-key-same-as-auth-service
ALGORITHM=HS256

# CORS
ALLOWED_HOSTS=["*"]

# Application
DEBUG=true
APP_NAME=SharedNotes Notes Service
PORT=8002
```

## ✅ Implementation Status

### ✅ Completed Features

- [x] FastAPI application setup
- [x] PostgreSQL database integration
- [x] SQLAlchemy models (Note, NoteShare)
- [x] JWT token validation with Auth Service
- [x] RESTful API endpoints for notes CRUD
- [x] Note sharing system with user permissions
- [x] Owner-based authorization controls
- [x] Comprehensive API documentation
- [x] Docker containerization
- [x] Health check endpoints
- [x] Input validation with Pydantic
- [x] CORS configuration
- [x] Error handling and logging
- [x] Microservice communication with Auth Service

### 🚧 Todo/Future Enhancements

- [ ] Note versioning and history
- [ ] Rich text content support (Markdown)
- [ ] Note categories and tags
- [ ] Full-text search capabilities
- [ ] Note templates
- [ ] Bulk operations (share multiple notes)
- [ ] Note export functionality (PDF, HTML)
- [ ] Real-time collaborative editing
- [ ] Note comments and annotations
- [ ] File attachments support

## 🏗️ Architecture Flow

```text
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Client    │───▶│ Notes Service│───▶│ PostgreSQL  │
│             │    │   (FastAPI)  │    │  Database   │
└─────────────┘    └──────────────┘    └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │  JWT Verify │
                   └─────────────┘
```

### Note Management Flow

1. **Create Note**: POST /notes/ → JWT validation → Note created in DB
2. **List Notes**: GET /notes/ → JWT validation → User's notes returned
3. **Share Note**: POST /notes/{id}/shares → Owner check → Share created
4. **Access Shared**: GET /notes/shared → JWT validation → Shared notes returned
5. **Update Note**: PUT /notes/{id} → Owner verification → Note updated
6. **Delete Note**: DELETE /notes/{id} → Owner verification → Note + shares deleted

### Security Model

- **Authentication**: JWT token validation
- **Authorization**: Owner-based permissions for note operations
- **Sharing**: Explicit user-to-user note sharing with username validation
- **Data Isolation**: Users can only access their own notes and explicitly shared notes

## Service Dependencies

- **Auth Service**: Required for JWT validation and user verification
- **PostgreSQL**: Dedicated database for notes and sharing data
- **Docker Network**: Container communication for microservice architecture

## 📈 Performance Considerations

- **Database Indexing**: Optimized queries on owner_id and shared_with_user_id
- **JWT Caching**: Token validation caching to reduce Auth Service calls
- **Pagination**: Built-in support for large note collections
- **Async Operations**: Non-blocking database operations with SQLAlchemy async
