# Investment Research Backend

FastAPI backend server with WebSocket support for real-time streaming from the LangGraph Investment Research Assistant.

## 🚀 Quick Start with uv

### Prerequisites
- Python 3.9+
- [uv](https://docs.astral.sh/uv/) installed

### Installation & Setup

```bash
# Navigate to backend directory (IMPORTANT!)
cd backend

# Install dependencies with uv
uv sync

# Start development server (MUST be run from backend directory)
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

> **Important:** All `uv run` commands must be executed from the `backend/` directory, not the project root.

The server will be available at `http://localhost:8000`

## 📋 Available Commands

```bash
# Install dependencies
uv sync

# Start development server (with auto-reload)
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Start production server
uv run uvicorn main:app --host 0.0.0.0 --port 8000

# Install development dependencies
uv sync --dev

# Run linting
uv run ruff check .

# Format code
uv run black .

# Run tests
uv run pytest
```

## 🔧 Development

### Environment
- Development dependencies include pytest, black, ruff for testing and code quality
- Auto-reload enabled in development mode
- CORS configured for frontend integration

### WebSocket Endpoints
- `ws://localhost:8000/ws/{session_id}` - Real-time analysis streaming

### REST Endpoints
- `GET /` - API status
- `GET /health` - Health check
- `POST /analyze` - Start analysis (alternative to WebSocket)
- `GET /sessions/{session_id}` - Session status
- `GET /docs` - FastAPI auto-generated documentation

## 🏗️ Architecture

The backend serves as a bridge between the React frontend and the LangGraph agent:

1. **WebSocket Server** - Handles real-time connections
2. **Connection Manager** - Manages multiple concurrent sessions
3. **Analysis Orchestrator** - Streams updates from LangGraph execution
4. **Session Management** - Tracks progress and state per user

## 🔗 Integration

This backend integrates with:
- **Frontend**: React app on `localhost:3000`
- **LangGraph Agent**: `../investment_research_assistant.py`
- **External APIs**: OpenAI, Tavily, Yahoo Finance, Gmail (via LangGraph agent) 