# 🎨 SharedNotes Frontend

Modern web application for the SharedNotes system built with SvelteKit and TypeScript.

## 🏗️ Architecture

- **Framework**: SvelteKit with TypeScript
- **Styling**: TailwindCSS with custom design system
- **State Management**: Svelte 5 runes (reactive state)
- **Authentication**: JWT-based with automatic token refresh
- **API Integration**: Type-safe API clients with full TypeScript support
- **Build Tool**: Vite with HMR (Hot Module Replacement)

## 📁 Project Structure

```text
frontend/
├── .infra/             # Helm templates for k8s deploy
├── public/            # Static assets (favicon, robots.txt, etc.)
├── src/
│   ├── lib/           # Shared utilities, API clients, logger, text utils
│   ├── components/    # Svelte components (UI, forms, layout)
│   ├── routes/        # SvelteKit routes (pages, endpoints)
│   ├── styles/        # TailwindCSS and global styles
│   ├── tests/         # Unit and integration tests (Vitest)
│   └── app.d.ts       # TypeScript app definitions
├── static/            # Static files served at root
├── package.json       # NPM dependencies and scripts
├── svelte.config.js   # SvelteKit configuration
├── tailwind.config.js # TailwindCSS configuration
├── vite.config.ts     # Vite build configuration
├── Jenkinsfile         # Build pipeline
├── Jenkinsfile.release # Release pipeline
└── Dockerfile         # Container configuration
```

## 🚀 Quick Start

### Prerequisites

- Node.js 22+
- npm or pnpm

### Local Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Open browser
open http://localhost:5173
```

### Docker Deployment

```bash
# Build container
docker build -t sharednotes-frontend .

# Run container
docker run -p 3000:3000 sharednotes-frontend
```

### Docker Compose (Recommended)

```bash
# From project root
docker compose -f docker-compose.dev.yml up -d
```

## 🎨 Design System

### Component Library

- **Forms**: Login, Register, Note Creation/Editing
- **Navigation**: Header with user menu, responsive sidebar
- **Notes**: Card-based layout with sharing controls
- **Modals**: Create note, share note, delete confirmation
- **Buttons**: Primary, secondary, outline variants
- **Inputs**: Text fields, textareas with validation states

### Theme Support

- **Light Mode**: Clean, modern interface
- **Dark Mode**: Eye-friendly dark theme
- **Responsive**: Mobile-first design approach

## 🔐 Authentication Flow

### JWT Integration

```text
1. User Login → Auth Service → JWT tokens (access + refresh)
2. API Calls → Automatic token validation
3. Token Refresh → Seamless background renewal
4. Logout → Token invalidation
```

### Security Features

- **Automatic Token Refresh**: Background token renewal
- **Protected Routes**: Authentication guards
- **Secure Storage**: HttpOnly cookies for tokens
- **Input Validation**: Client and server-side validation

## 📝 Features

### ✅ Implemented Features

- [x] User authentication (login/register/logout)
- [x] Responsive navigation with user menu
- [x] Notes CRUD operations (create, read, update, delete)
- [x] Note sharing with other users
- [x] Personal and shared notes separation
- [x] Real-time form validation
- [x] Dark/light theme support
- [x] Mobile-responsive design
- [x] Type-safe API integration
- [x] Automatic token management
- [x] Error handling with user feedback
- [x] Loading states and animations
- [x] Form enhancement with progressive enhancement

### 🚧 Future Enhancements

- [ ] Real-time collaborative editing
- [ ] Note search and filtering
- [ ] Rich text editor (Markdown support)
- [ ] File attachments
- [ ] Note categories and tags
- [ ] Bulk operations
- [ ] Offline support with PWA
- [ ] Push notifications
- [ ] User preferences and settings
- [ ] Note templates

## 🔧 Configuration

### Environment Variables

```env
# API URLs
PUBLIC_AUTH_API_URL=http://localhost:8001/api/v1
PUBLIC_NOTES_API_URL=http://localhost:8002/api/v1

# Application Configuration
VITE_APP_NAME=SharedNotes
VITE_APP_VERSION=1.0.0
```

### Build Configuration

```bash
# Development build
npm run build

# Preview production build
npm run preview

# Type checking
npm run check

# Linting
npm run lint
```

## 🧪 Development

### Code Quality

- **TypeScript**: Full type safety across the application
- **ESLint**: Code linting with Svelte-specific rules
- **Type Checking**: svelte-check for template validation

### Development Tools

```bash
# Start dev server with HMR
npm run dev
```

### Authentication Integration

- **Automatic Token Refresh**: Guard pattern implementation
- **Error Boundaries**: Graceful API error handling
- **Loading States**: User feedback during API calls
- **Form Actions**: SvelteKit form enhancement

## 🏗️ Architecture Patterns

### SvelteKit Features

- **Server-Side Rendering**: SEO-friendly pages
- **Form Actions**: Progressive enhancement
- **Load Functions**: Data fetching with SSR

## 🔗 Service Integration

### Backend Services

- **Auth Service** (Port 8001): User authentication and management
- **Notes Service** (Port 8002): Notes CRUD and sharing operations
- **Frontend** (Port 5173/3000): User interface and experience

### Communication Flow

```text
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Browser   │───▶│   Frontend   │───▶│Auth Service │
│             │    │  (SvelteKit) │    │  (FastAPI)  │
└─────────────┘    └──────────────┘    └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │Notes Service│
                   │  (FastAPI)  │
                   └─────────────┘
```
