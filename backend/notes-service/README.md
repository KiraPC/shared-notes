# 📝 SharedNotes Notes Service

Notes management and sharing microservice for the SharedNotes system.

## 🏗️ Architecture

- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL (notes, sharing relationships, tags)
- **Search Engine**: OpenSearch integration for full-text search
- **Authentication**: JWT validation from Auth Service
- **Authorization**: Owner-based permissions with sharing capabilities
- **Logging**: Structured JSON logging
- **Event System**: Real-time database triggers for search indexing
- **Documentation**: OpenAPI/Swagger auto-generated
- **Container**: Docker ready

## 📁 Project Structure

```text
notes-service/
├── .infra/             # Helm templates for k8s deploy
├── app/
│   ├── core/           # Configuration, database, JWT validation, logging
│   ├── middleware/     # Request logging and monitoring
│   ├── models/         # SQLAlchemy models (Note, NoteShare, Tag)
│   ├── schemas/        # Pydantic schemas for validation
│   ├── services/       # Business logic (Notes, Shares, Tags, Search)
│   ├── routers/        # API endpoints (RESTful)
│   └── events/         # Database triggers and event handling
├── tests/              # Test suite
├── main.py             # FastAPI application entry point
├── requirements.txt    # Python dependencies
├── Dockerfile         # Container configuration
├── Jenkinsfile         # Build pipeline
├── Jenkinsfile.release # Release pipeline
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
GET    /api/v1/notes/              # List user's own notes (with tag filtering)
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

### Tag Management

```http
GET    /api/v1/tags/               # List user's tags
POST   /api/v1/tags/               # Create new tag
GET    /api/v1/tags/{name}         # Get tag by name
PUT    /api/v1/tags/{name}         # Update tag
DELETE /api/v1/tags/{name}         # Delete tag
```

### Search

```http
GET    /api/v1/search/             # Full-text search across user's notes
```

## 📊 Structured Logging

### JSON Logging Features

- **Service Identification**: `ms-name: notes-service` for log aggregation
- **Request Tracking**: HTTP method, path, response time, status codes
- **User Context**: User ID and username when available
- **Error Tracking**: Structured error logging with context
- **Performance Monitoring**: Response time tracking for SLA monitoring

### Log Output Example

```json
{
  "timestamp": "2025-09-12T08:30:15Z",
  "level": "INFO",
  "ms-name": "notes-service",
  "event_type": "http_response",
  "method": "POST",
  "path": "/api/v1/notes/",
  "status_code": 201,
  "response_time_ms": 87.5,
  "user_id": "123",
  "client_ip": "192.168.1.100"
}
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

### Tags Table

```sql
CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(7) DEFAULT '#3B82F6',
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(name, user_id)
);
```

### Note-Tag Relationship Table

```sql
CREATE TABLE note_tags (
    note_id INTEGER REFERENCES notes(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY(note_id, tag_id)
);
```

## 🔍 Search Integration

### OpenSearch Features

- **Full-text Search**: Advanced text search across note titles and content
- **Real-time Indexing**: Automatic document updates via database triggers
- **Performance Optimized**: Async search queries with pagination support

### Search Capabilities

- **Text Matching**: Search in note titles and content
- **User Scoping**: Only search notes owned by or shared with the user
- **Relevance Scoring**: OpenSearch relevance ranking
- **Fast Response**: Sub-second search performance

## 🔧 Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5433/sharednotes_notes

# Auth Service Integration
AUTH_SERVICE_URL=http://localhost:8001
JWT_SECRET_KEY=your-super-secret-key-same-as-auth-service
JWT_ALGORITHM=HS256

# OpenSearch Integration
OPENSEARCH_HOST=opensearch
OPENSEARCH_PORT=9200

# CORS
ALLOWED_HOSTS=["*"]

# Application
DEBUG=true
APP_NAME=SharedNotes Notes Service
VERSION=1.0.0
LOG_LEVEL=INFO
```

## ✅ Implementation Status

### ✅ Completed Features

- [x] FastAPI application setup
- [x] PostgreSQL database integration
- [x] SQLAlchemy models (Note, NoteShare, Tag)
- [x] JWT token validation with Auth Service
- [x] RESTful API endpoints for notes CRUD
- [x] Comprehensive tag management system
- [x] Tag-based note filtering and organization
- [x] Note sharing system with user permissions
- [x] OpenSearch integration for full-text search
- [x] Real-time search indexing with database triggers
- [x] Advanced search capabilities across notes
- [x] Owner-based authorization controls
- [x] Comprehensive API documentation
- [x] Docker containerization
- [x] Health check endpoints
- [x] Input validation with Pydantic
- [x] CORS configuration
- [x] Structured JSON logging
- [x] Request/response middleware for monitoring
- [x] Event-driven architecture with database triggers
- [x] Microservice communication with Auth Service

### 🚧 Todo/Future Enhancements

- [ ] Note versioning and history tracking
- [ ] Rich text content support (Markdown rendering)
- [ ] Advanced search filters (date range, tag combinations)
- [ ] Note templates and quick-start options
- [ ] Bulk operations (share multiple notes, bulk tagging)
- [ ] Note export functionality (PDF, HTML, Markdown)
- [ ] Real-time collaborative editing with WebSockets
- [ ] Note comments and annotations system
- [ ] File attachments and media support
- [ ] Advanced analytics and usage metrics
- [ ] Note encryption for sensitive content
- [ ] Integration with external storage services

## 🏗️ Architecture Flow

```text
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Client    │───▶│ Notes Service│───▶│ PostgreSQL  │
│             │    │   (FastAPI)  │    │  Database   │
└─────────────┘    └──────────────┘    └─────────────┘
                          │                    │
                          ▼                    ▼
                   ┌─────────────┐    ┌─────────────┐
                   │ Auth Service│    │  OpenSearch │
                   │(JWT Verify) │    │   (Search)  │
                   └─────────────┘    └─────────────┘
```

### Note Management Flow

1. **Create Note**: POST /notes/ → JWT validation → Note + tags created in DB → OpenSearch indexed
2. **List Notes**: GET /notes/ → JWT validation → User's notes
3. **Filter by Tags**: GET /notes/?tag_names=[] → Tag-based filtering → Filtered results
4. **Share Note**: POST /notes/{id}/shares → Owner check → Share created
5. **Search Notes**: GET /search/?q=query → Full-text search → Ranked results
6. **Update Note**: PUT /notes/{id} → Owner verification → Note → Search reindexed
7. **Delete Note**: DELETE /notes/{id} → Owner verification → Note → Search reindexed

### Tag Management Flow

1. **List Tags**: GET /tags/ → JWT validation → User's tags returned
2. **Create Tag**: POST /tags/ → User scoped → Tag created with color
3. **Auto-create**: Note creation with new tag names → Tags auto-created
4. **Update Tag**: PUT /tags/{name} → Owner verification → Tag updated
5. **Delete Tag**: DELETE /tags/{name} → Owner verification → Tag and associations removed

### Search Integration Flow

1. **Real-time Indexing**: Database triggers → OpenSearch document updates
2. **Search Query**: User search → OpenSearch query → Filtered by user permissions
3. **Result Ranking**: OpenSearch relevance → Sorted results → Response to client
4. **Performance**: Async operations → Sub-second response times

## 🚀 Advanced Features

### Event-Driven Architecture

- **Database Triggers**: Automatic OpenSearch synchronization
- **Real-time Updates**: Immediate search index updates
- **Performance**: Async event processing

### Security Model

- **Authentication**: JWT token validation
- **Authorization**: Owner-based permissions for all operations
- **Data Isolation**: Users can only access their data and shared content
- **Tag Privacy**: Tags are private to each user
- **Search Security**: Search results filtered by user permissions

## Service Dependencies

- **Auth Service**: Required for JWT validation and user verification
- **PostgreSQL**: Dedicated database for notes, sharing, and tags data
- **OpenSearch**: Search engine for full-text search capabilities
- **Docker Network**: Container communication for microservice architecture
