# Investment Research Assistant - Full-Stack Application

A modern React/TypeScript frontend with FastAPI backend that integrates with the LangGraph investment research agent, providing real-time streaming analysis with professional UI.

## 🏗️ Architecture Overview

```
Frontend (React/TypeScript)  ←→  Backend (FastAPI)  ←→  LangGraph Agent
     ↓                              ↓                      ↓
- Modern UI/UX                - WebSocket streaming     - Investment analysis
- Real-time updates           - CORS handling           - Tool calling
- Progress tracking           - Session management      - Email reports
- Email confirmation          - Error handling          - Financial data
```

## 📋 Prerequisites

- **Node.js 18+** (for React frontend)
- **Python 3.9+** (for LangGraph agent and FastAPI backend)
- **uv** (for Python dependency management) - [Install uv](https://docs.astral.sh/uv/)
- **Gmail API credentials** (already configured in your LangGraph agent)
- **OpenAI API key** (already configured)
- **Tavily API key** (for web search, already configured)

## 🚀 Quick Start Guide

### 1. Backend Setup (FastAPI Server)

```bash
# Navigate to the backend directory (IMPORTANT!)
cd backend

# Install dependencies with uv
uv sync

# Start the FastAPI server (must be run from backend directory)
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend server will start on `http://localhost:8000`

### 2. Frontend Setup (React App)

```bash
# Navigate to the frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Start the React development server
npm start
```

The frontend will start on `http://localhost:3000`

### 3. Access the Application

Open your browser and navigate to: **http://localhost:3000**

## 📁 Project Structure

```
05_Our_First_Agent_with_LangGraph/
├── investment_research_assistant.py    # Original LangGraph agent
├── backend/                           # FastAPI backend
│   ├── main.py                       # WebSocket server
│   ├── pyproject.toml                # uv dependencies & config
│   └── README.md                     # Backend setup guide
├── frontend/                         # React frontend
│   ├── public/
│   ├── src/
│   │   ├── components/              # React components
│   │   │   ├── QueryForm.tsx        # Investment query form
│   │   │   ├── AnalysisProgress.tsx # Real-time progress
│   │   │   └── ResultsDisplay.tsx   # Final results
│   │   ├── hooks/
│   │   │   └── useWebSocket.ts      # WebSocket connection
│   │   ├── types.ts                 # TypeScript definitions
│   │   ├── App.tsx                  # Main application
│   │   └── index.tsx                # React entry point
│   ├── package.json                 # Node.js dependencies
│   └── tailwind.config.js           # Tailwind CSS config
└── FRONTEND_SETUP.md               # This file
```

## 🔧 Detailed Setup Instructions

### Backend Dependencies

```bash
# Install all dependencies with uv (automatically reads pyproject.toml)
cd backend
uv sync

# Or install development dependencies too
uv sync --dev
```

### Frontend Dependencies

```bash
# Core React dependencies
npm install react@^18.2.0 react-dom@^18.2.0
npm install @types/react@^18.0.0 @types/react-dom@^18.0.0
npm install typescript@^4.9.5

# UI and Animation libraries
npm install tailwindcss@^3.3.0 autoprefixer@^10.4.14 postcss@^8.4.24
npm install framer-motion@^10.16.0
npm install lucide-react@^0.263.1

# WebSocket and HTTP client
npm install socket.io-client@^4.7.2
npm install axios@^1.4.0

# Additional utilities
npm install uuid@^9.0.0 @types/uuid@^9.0.2
npm install react-syntax-highlighter@^15.5.0
npm install @types/react-syntax-highlighter@^15.5.7
```

## 🎯 Features Showcase

### ✨ Real-Time Features

1. **Live Progress Tracking**
   - See which LangGraph node is currently executing
   - Progress bar showing completion percentage
   - Real-time tool call execution display

2. **Tool Call Visualization**
   - View each tool call with arguments and results
   - Color-coded status indicators
   - Timestamped execution timeline

3. **Streaming Analysis**
   - Watch the analysis unfold in real-time
   - No page refreshes needed
   - Immediate error feedback

### 🎨 UI/UX Features

1. **Professional Design**
   - Dark theme optimized for financial data
   - Gradient accents and smooth animations
   - Responsive layout for all devices

2. **Interactive Elements**
   - Example query suggestions
   - Copy-to-clipboard functionality
   - Animated state transitions

3. **Email Confirmation**
   - Visual confirmation of email delivery
   - Error handling with detailed messages
   - Recipient and message ID display

## 🔗 API Endpoints

### WebSocket Connection
```
ws://localhost:8000/ws/{session_id}
```

### REST Endpoints
```
GET  /                          # API status
GET  /health                    # Health check
POST /analyze                   # Start analysis (alternative)
GET  /sessions/{session_id}     # Session status
```

## 📱 Usage Flow

1. **Start Analysis**
   - Enter investment query (e.g., "Analyze Tesla stock")
   - Provide email address for report delivery
   - Click "Start Analysis"

2. **Watch Progress**
   - Real-time progress updates
   - Tool execution timeline
   - Node-by-node processing status

3. **View Results**
   - Comprehensive investment analysis
   - Investment recommendation (BUY/SELL/HOLD)
   - Email delivery confirmation
   - Copy or download results

## 🛠️ Development Commands

### Backend Development
```bash
# Start with auto-reload (using uv)
cd backend
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Alternative: Start production server
uv run uvicorn main:app --host 0.0.0.0 --port 8000

# View API documentation
open http://localhost:8000/docs

# Code quality tools
uv run ruff check .    # Linting
uv run black .         # Code formatting
uv run pytest         # Run tests
```

### Frontend Development
```bash
# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

## 🐛 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   ```bash
   # Check if backend is running
   curl http://localhost:8000/health
   
   # Restart backend server (MUST be run from backend directory)
   cd backend
   uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Gmail API Errors**
   - Ensure Gmail credentials are properly configured
   - Check the original `investment_research_assistant.py` is working
   - Verify email permissions in Google Cloud Console

3. **Frontend Build Errors**
   ```bash
   # Clear node modules and reinstall
   rm -rf node_modules package-lock.json
   npm install
   ```

4. **CORS Issues**
   - Backend is configured for `localhost:3000`
   - If using different ports, update CORS settings in `main.py`

### Environment Variables

Create `.env` files if needed:

**Frontend `.env`:**
```
REACT_APP_BACKEND_URL=http://localhost:8000
```

**Backend `.env`:**
```
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## 🚀 Production Deployment

### Frontend (Build & Deploy)
```bash
cd frontend
npm run build
# Deploy the 'build' folder to your hosting service
```

### Backend (Production Server)
```bash
cd backend
# Install production dependencies
uv sync

# Run production server
uv run uvicorn main:app --host 0.0.0.0 --port 8000

# Or with gunicorn for better production performance
uv add gunicorn
uv run gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📊 Performance Notes

- **WebSocket connections** are automatically managed
- **Memory usage** is optimized with connection cleanup
- **Real-time updates** are throttled to prevent UI flooding
- **Error handling** includes automatic reconnection logic

## 🎉 Success!

You now have a full-stack investment research assistant with:
- ✅ Beautiful, professional React/TypeScript frontend
- ✅ Real-time WebSocket streaming from LangGraph agent
- ✅ Complete progress tracking and tool call visualization
- ✅ Email confirmation and results display
- ✅ Production-ready architecture

Visit `http://localhost:3000` and start analyzing investments! 🚀📈 