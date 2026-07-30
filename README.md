# FreshrAI - Microservices Architecture

A modern, scalable microservices-based platform built with FastAPI, React, and Redis, designed to provide AI-powered career development tools for freshers and job seekers.

## 🏗️ Architecture Overview

FreshrAI implements a **microservices architecture** with an API Gateway pattern, enabling independent service development, deployment, and scaling. The system uses centralized session management via Redis and Firebase for authentication.

```
┌─────────────────────────────────────────────────────────────────┐
│                         React Frontend                          │
│                    (Vite + Firebase Client)                     │
│                      Port: 5173 (dev)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP/HTTPS
                         │ (axios with credentials)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       API Gateway                               │
│                    (FastAPI + httpx)                           │
│                       Port: 8000                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Reverse Proxy Layer                                     │  │
│  │  • Dynamic route registration                            │  │
│  │  • Request/Response streaming                            │  │
│  │  • Authentication middleware injection                   │  │
│  │  • User ID header propagation (X-User-Id)               │  │
│  └──────────────────────────────────────────────────────────┘  │
└──┬────────┬────────┬────────┬────────┬─────────────────────────┘
   │        │        │        │        │
   │        │        │        │        │
   ▼        ▼        ▼        ▼        ▼
┌────────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐
│ Auth   │ │Billing│ │Inter-│ │Resume│ │ Roadmap  │
│Service │ │Service│ │view  │ │Service│ │ Service  │
│:8001   │ │:8002  │ │:8003 │ │:8004 │ │  :8005   │
└───┬────┘ └───┬───┘ └───┬──┘ └───┬──┘ └────┬─────┘
    │          │         │        │         │
    └──────────┴─────────┴────────┴─────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   Shared Resources   │
              ├──────────────────────┤
              │  • Redis Client      │
              │  • Session Manager   │
              │  • Common Utilities  │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │    Redis Store       │
              │  (Session Storage)   │
              │     Port: 6379       │
              └──────────────────────┘
                         │
              ┌──────────┴───────────┐
              │                      │
              ▼                      ▼
    ┌─────────────────┐    ┌─────────────────┐
    │ MongoDB Atlas   │    │ Firebase Auth   │
    │ (User Data)     │    │ (Token Verify)  │
    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (async Python web framework)
- **Gateway**: httpx (async HTTP client for proxying)
- **Database**: MongoDB (via Beanie ODM)
- **Session Store**: Redis (async redis-py)
- **Authentication**: Firebase Admin SDK
- **Package Manager**: uv (ultra-fast Python package manager)

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **HTTP Client**: Axios
- **Authentication**: Firebase Client SDK
- **Styling**: CSS (custom)

### Infrastructure
- **Container Orchestration**: Docker Compose
- **Session Management**: Redis (7-day expiry, cookie-based)
- **CORS**: Configured for localhost development

## 📦 System Components

### 1. API Gateway (`backend/gateway/`)

The API Gateway serves as the single entry point for all client requests, implementing the **Gateway Aggregation** and **Gateway Routing** patterns.

#### Features:
- **Dynamic Proxy Registration**: Runtime route configuration
- **Two Proxy Modes**:
  - **Simple Proxy** (`register_proxy`): Transparent request forwarding
  - **Authenticated Proxy** (`register_proxy_with_header`): Injects `X-User-Id` header for authenticated requests
- **Connection Pooling**: Persistent httpx clients per service
- **Graceful Shutdown**: Proper cleanup of async connections
- **Health Checks**: Service availability monitoring

#### Proxy Implementation:
```python
# Simple passthrough proxy
register_proxy(app, path_prefix="/auth", target_url="http://127.0.0.1:8001")

# Authenticated proxy with user context
register_proxy_with_header(app, path_prefix="/billing", target_url="http://127.0.0.1:8002")
```

**Key Files**:
- `main.py` - Gateway application entry point
- `utils/proxy.py` - Proxy registration and request forwarding
- `utils/cors.py` - CORS configuration

### 2. Auth Service (`backend/services/auth/`)

Handles all authentication and user management operations using Firebase Authentication.

#### Features:
- **Firebase Token Verification**: Server-side token validation
- **User Registration/Login**: Automatic user creation on first login
- **Session Management**: Cookie-based sessions stored in Redis (7-day expiry)
- **User Profile**: MongoDB storage for extended user data
- **Session Validation**: Endpoint for checking session validity

#### Endpoints:
- `POST /api/login` - Login or register with Firebase token
- `POST /api/logout` - Clear session and logout
- `GET /api/me` - Get current user from session
- `GET /api/session/validate` - Validate active session

**Key Files**:
- `main.py` - Service entry point
- `routes/routes.py` - API route definitions
- `controllers/controller.py` - Business logic
- `models/user.py` - User data model (Beanie)
- `config/firebase.py` - Firebase Admin initialization
- `config/db.py` - MongoDB connection management

### 3. Shared Module (`backend/shared/`)

Centralized utilities and clients shared across all microservices.

#### Components:

##### Redis Client (`redis_client.py`)
- **Singleton Pattern**: Single Redis connection per service
- **Async Support**: Full async/await compatibility
- **Auto-Reconnect**: Health checks and connection monitoring
- **Configuration**: Environment-based setup

##### Session Manager (`session_manager.py`)
- **Create Session**: Generate UUID-based session IDs
- **Get Session**: Retrieve user data from session
- **Delete Session**: Logout functionality
- **Refresh Session**: Extend session expiry
- **Update Session**: Modify session data

**Session Data Structure**:
```json
{
  "userId": "firebase_uid",
  "email": "user@example.com",
  "displayName": "John Doe",
  "photoURL": "https://..."
}
```

**Session Key Format**: `session:<uuid>`  
**Default Expiry**: 7 days (604,800 seconds)

### 4. Future Services (Planned)

The architecture is designed to support additional microservices:

- **Billing Service** (`backend/services/billing/`) - Payment processing and subscription management
- **Interview Service** (`backend/services/interview/`) - AI-powered mock interviews
- **Resume Service** (`backend/services/resume/`) - Resume building and analysis
- **Roadmap Service** (`backend/services/roadmap/`) - Personalized career roadmaps

Each service will:
- Run on its own port
- Have independent deployment lifecycle
- Share common utilities via `backend/shared/`
- Be registered with the gateway via proxy routes

## 🔐 Authentication Flow

```
┌─────────┐                ┌─────────┐              ┌──────────┐
│ Browser │                │ Gateway │              │   Auth   │
│         │                │  :8000  │              │ Service  │
└────┬────┘                └────┬────┘              └────┬─────┘
     │                          │                        │
     │ 1. Login with           │                        │
     │    Firebase Token       │                        │
     ├────────────────────────>│                        │
     │                          │                        │
     │                          │ 2. Forward to         │
     │                          │    /auth/api/login    │
     │                          ├───────────────────────>│
     │                          │                        │
     │                          │                   3. Verify token
     │                          │                      with Firebase
     │                          │                        │
     │                          │                   4. Create/fetch
     │                          │                      user in MongoDB
     │                          │                        │
     │                          │                   5. Create session
     │                          │                      in Redis
     │                          │                        │
     │                          │ 6. Return user data   │
     │                          │    + Set-Cookie       │
     │                          │<───────────────────────┤
     │                          │                        │
     │ 7. User data +          │                        │
     │    session cookie       │                        │
     │<─────────────────────────┤                        │
     │                          │                        │
     │ 8. Subsequent requests  │                        │
     │    (with cookie)        │                        │
     ├────────────────────────>│                        │
     │                          │                        │
     │                          │ 9. Validate session   │
     │                          │    from Redis         │
     │                          ├───────────────────────>│
     │                          │                        │
     │                          │ 10. Session data      │
     │                          │<───────────────────────┤
     │                          │                        │
     │ 11. Protected resource  │                        │
     │<─────────────────────────┤                        │
     │                          │                        │
```

### Detailed Steps:

1. **Client Authentication**: User logs in via Firebase on frontend
2. **Token Submission**: Frontend sends Firebase ID token to `/auth/api/login`
3. **Gateway Proxy**: Gateway forwards to Auth Service at `http://127.0.0.1:8001/api/login`
4. **Token Verification**: Auth Service verifies token with Firebase Admin SDK
5. **User Management**: Create or fetch user from MongoDB
6. **Session Creation**: Generate UUID session ID and store user data in Redis
7. **Cookie Response**: Set httpOnly cookie with session ID (7-day expiry)
8. **Authenticated Requests**: Subsequent requests include session cookie
9. **Session Validation**: Services retrieve user data from Redis using session ID
10. **User Context**: User information available throughout request lifecycle

## 🔄 Request Flow Patterns

### Pattern 1: Unauthenticated Request (Public Endpoints)

```
Frontend ──┬─> Gateway ──┬─> Auth Service (/api/login)
           │             │
           │             └─> Other Services (future)
           │
           └─> Response with session cookie
```

### Pattern 2: Authenticated Request (Protected Endpoints)

```
Frontend ──(session cookie)──> Gateway ──┬─> Validate session
                                          │   in middleware
                                          │
                                          ├─> Inject X-User-Id
                                          │   header
                                          │
                                          └─> Forward to target
                                              service with user
                                              context
```

### Pattern 3: Service-to-Service Communication (Future)

```
Service A ──> Gateway ──> Service B
    │                         │
    └─────────────────────────┘
    (Internal auth token or service account)
```

## 🚀 Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- uv (Python package manager)
- MongoDB Atlas account
- Firebase project

### Backend Setup

1. **Install uv** (if not already installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. **Navigate to backend**:
```bash
cd backend
```

3. **Install dependencies**:
```bash
uv sync
```

4. **Start Redis**:
```bash
docker-compose up -d
```

5. **Configure environment variables**:

Create `backend/gateway/.env`:
```env
PORT=8000
AUTH_SERVICE_URL=http://127.0.0.1:8001
REDIS_URL=redis://localhost:6379
```

Create `backend/services/auth/.env`:
```env
PORT=8001
MONGODB_URI=mongodb+srv://...
REDIS_URL=redis://localhost:6379
FIREBASE_PROJECT_ID=your-project-id
```

6. **Add Firebase Service Account**:
- Download `serviceAccountKey.json` from Firebase Console
- Place in `backend/services/auth/`

7. **Start services**:

Terminal 1 (Gateway):
```bash
cd backend/gateway
uv run python main.py
```

Terminal 2 (Auth Service):
```bash
cd backend/services/auth
uv run python main.py
```

### Frontend Setup

1. **Navigate to frontend**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Configure environment**:

Create `frontend/.env`:
```env
VITE_FIREBASE_API_KEY=your-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-app.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-app.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
VITE_FIREBASE_APP_ID=your-app-id
```

4. **Start development server**:
```bash
npm run dev
```

5. **Access application**:
- Frontend: http://localhost:5173
- Gateway: http://localhost:8000
- Auth Service: http://localhost:8001

## 📁 Project Structure

```
FreshrAI/
├── backend/
│   ├── gateway/                    # API Gateway service
│   │   ├── main.py                # Gateway entry point
│   │   ├── .env                   # Gateway configuration
│   │   └── utils/
│   │       ├── cors.py            # CORS setup
│   │       └── proxy.py           # Proxy registration logic
│   │
│   ├── services/                   # Microservices directory
│   │   ├── auth/                  # Authentication service
│   │   │   ├── main.py           # Service entry point
│   │   │   ├── .env              # Service configuration
│   │   │   ├── serviceAccountKey.json  # Firebase credentials
│   │   │   ├── config/           # Configuration modules
│   │   │   │   ├── db.py        # MongoDB connection
│   │   │   │   └── firebase.py  # Firebase Admin setup
│   │   │   ├── controllers/      # Business logic
│   │   │   │   └── controller.py
│   │   │   ├── models/           # Data models
│   │   │   │   ├── user.py      # User model (Beanie)
│   │   │   │   └── auth_model.py # Request/response models
│   │   │   └── routes/           # API routes
│   │   │       └── routes.py
│   │   ├── billing/              # Billing service (future)
│   │   ├── interview/            # Interview service (future)
│   │   ├── resume/               # Resume service (future)
│   │   └── roadmap/              # Roadmap service (future)
│   │
│   ├── shared/                    # Shared utilities
│   │   ├── redis_client.py       # Redis client singleton
│   │   └── session_manager.py    # Session management utilities
│   │
│   ├── pyproject.toml            # Python dependencies
│   ├── uv.lock                   # Dependency lock file
│   └── docker-compose.yml        # Redis container config
│
├── frontend/                      # React application
│   ├── src/
│   │   ├── App.jsx               # Main app component
│   │   ├── main.jsx              # React entry point
│   │   ├── components/           # Reusable components
│   │   │   └── LoginModel.jsx
│   │   ├── pages/                # Page components
│   │   │   ├── Home.jsx
│   │   │   └── Dashboard.jsx
│   │   └── utils/                # Utilities
│   │       ├── axios.js          # API client config
│   │       └── firebase.js       # Firebase client setup
│   ├── .env                      # Frontend configuration
│   ├── package.json              # Node dependencies
│   └── vite.config.js            # Vite configuration
│
└── README.md                      # This file
```

## 🔧 Configuration

### Environment Variables

#### Gateway (`.env`)
```env
PORT=8000
AUTH_SERVICE_URL=http://127.0.0.1:8001
BILLING_SERVICE_URL=http://127.0.0.1:8002  # Future
REDIS_URL=redis://localhost:6379
REDIS_PASSWORD=                             # Optional
REDIS_DB=0
```

#### Auth Service (`.env`)
```env
PORT=8001
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/freshrAI
REDIS_URL=redis://localhost:6379
FIREBASE_PROJECT_ID=your-project-id
```

#### Frontend (`.env`)
```env
VITE_FIREBASE_API_KEY=AIza...
VITE_FIREBASE_AUTH_DOMAIN=your-app.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-app.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
VITE_FIREBASE_APP_ID=1:123456789:web:abc123
```

## 📡 API Documentation

### Gateway Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Gateway health check |
| `/health` | GET | Gateway status |
| `/auth/*` | ALL | Proxy to Auth Service |

### Auth Service Endpoints

| Endpoint | Method | Auth Required | Description |
|----------|--------|---------------|-------------|
| `/api/login` | POST | No | Login or register with Firebase token |
| `/api/logout` | POST | Yes (cookie) | Logout and clear session |
| `/api/me` | GET | Yes (cookie) | Get current user data |
| `/api/session/validate` | GET | Yes (cookie) | Validate session status |
| `/health` | GET | No | Service health check |

#### Request/Response Examples

**Login:**
```bash
POST http://localhost:8000/auth/api/login
Content-Type: application/json

{
  "token": "firebase_id_token_here"
}
```

Response:
```json
{
  "message": "Login successful",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "displayName": "John Doe",
    "photoURL": "https://..."
  }
}
```

**Get Current User:**
```bash
GET http://localhost:8000/auth/api/me
Cookie: session=<session-uuid>
```

Response:
```json
{
  "userId": "firebase_uid",
  "email": "user@example.com",
  "displayName": "John Doe",
  "photoURL": "https://..."
}
```

## 🔒 Security Considerations

### Session Security
- **httpOnly Cookies**: Prevents XSS attacks
- **SameSite=Lax**: CSRF protection
- **7-Day Expiry**: Automatic session cleanup
- **Secure Flag**: Enabled in production (HTTPS)

### Authentication
- **Firebase Token Verification**: Server-side validation
- **No Password Storage**: Firebase handles authentication
- **Token Expiration**: Firebase tokens expire automatically

### CORS Configuration
- **Development**: `localhost:5173` allowed
- **Production**: Configure specific origins
- **Credentials**: `allow_credentials=True` for cookies

## 🚦 Health Checks

Each service exposes health check endpoints:

```bash
# Gateway health
curl http://localhost:8000/health

# Auth service health (includes Redis status)
curl http://localhost:8001/health
```

Response format:
```json
{
  "status": "ok",
  "service": "gateway",
  "redis": "connected"
}
```

## 🧪 Testing

### Manual Testing with cURL

**Login:**
```bash
curl -X POST http://localhost:8000/auth/api/login \
  -H "Content-Type: application/json" \
  -d '{"token": "firebase_token"}' \
  -c cookies.txt
```

**Get User (with session):**
```bash
curl http://localhost:8000/auth/api/me \
  -b cookies.txt
```

**Logout:**
```bash
curl -X POST http://localhost:8000/auth/api/logout \
  -b cookies.txt \
  -c cookies.txt
```

## 🔮 Future Enhancements

### Planned Features
1. **Service Discovery**: Consul or Eureka integration
2. **Load Balancing**: Multiple instances per service
3. **Circuit Breaker**: Resilience patterns (Hystrix/resilience4j equivalent)
4. **Rate Limiting**: Per-user and per-service limits
5. **Distributed Tracing**: OpenTelemetry integration
6. **API Gateway Caching**: Redis-based response caching
7. **WebSocket Support**: Real-time communication
8. **GraphQL Gateway**: Federated GraphQL layer

### Service Roadmap
- **Billing Service**: Stripe integration, subscription management
- **Interview Service**: AI-powered mock interviews, feedback analysis
- **Resume Service**: ATS optimization, template generation
- **Roadmap Service**: Personalized learning paths, skill gap analysis

## 🐛 Troubleshooting

### Common Issues

**Redis Connection Failed:**
```bash
docker-compose up -d  # Ensure Redis is running
docker ps              # Verify container is up
```

**MongoDB Connection Error:**
- Check `MONGODB_URI` in `.env`
- Verify network access in MongoDB Atlas
- Whitelist your IP address

**Firebase Token Invalid:**
- Check `serviceAccountKey.json` is present
- Verify `FIREBASE_PROJECT_ID` matches Firebase Console
- Ensure token is not expired

**CORS Errors:**
- Verify frontend URL in `backend/gateway/utils/cors.py`
- Check `withCredentials: true` in axios config
- Ensure cookies are being set (check browser DevTools)

**Session Not Persisting:**
- Verify Redis is running
- Check cookie settings in browser DevTools
- Confirm `withCredentials: true` in axios

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Firebase Admin SDK](https://firebase.google.com/docs/admin/setup)
- [Redis Python Client](https://redis.readthedocs.io/)
- [Beanie ODM](https://beanie-odm.dev/)
- [React Documentation](https://react.dev/)
- [Vite Guide](https://vitejs.dev/)

## 📄 License

[Add your license information here]

## 👥 Contributors

[Add contributor information here]

---

**Built with ❤️ for Freshers**
