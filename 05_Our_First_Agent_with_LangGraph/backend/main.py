import asyncio
import json
import logging
import sys
import os
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import uuid4

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add the parent directory to the path to import the investment agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from investment_research_assistant import (
    create_investment_research_graph,
    run_investment_analysis
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Investment Research Assistant API",
    description="Backend API for the LangGraph Investment Research Assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class AnalysisRequest(BaseModel):
    query: str
    userEmail: str = "shah.khubi@gmail.com"

class AnalysisResponse(BaseModel):
    sessionId: str
    status: str
    message: str

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.sessions: Dict[str, Dict] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        self.sessions[session_id] = {
            "status": "connected",
            "created_at": datetime.now(),
            "current_node": None,
            "tool_calls": [],
            "progress": 0
        }
        logger.info(f"WebSocket connected: {session_id}")

    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
        if session_id in self.sessions:
            del self.sessions[session_id]
        logger.info(f"WebSocket disconnected: {session_id}")

    async def send_update(self, session_id: str, update: Dict[str, Any]):
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(json.dumps(update))
                logger.info(f"Sent update to {session_id}: {update.get('type', 'unknown')}")
            except Exception as e:
                logger.error(f"Error sending update to {session_id}: {e}")
                self.disconnect(session_id)

    async def send_error(self, session_id: str, error: str):
        await self.send_update(session_id, {
            "type": "analysis_error",
            "error": error,
            "timestamp": datetime.now().isoformat()
        })

    async def send_progress(self, session_id: str, node: str, progress: int):
        if session_id in self.sessions:
            self.sessions[session_id]["current_node"] = node
            self.sessions[session_id]["progress"] = progress
        
        await self.send_update(session_id, {
            "type": "agent_update",
            "node": node,
            "progress": progress,
            "timestamp": datetime.now().isoformat()
        })

    async def send_tool_call(self, session_id: str, tool_call: Dict[str, Any]):
        if session_id in self.sessions:
            self.sessions[session_id]["tool_calls"].append(tool_call)
        
        await self.send_update(session_id, {
            "type": "agent_update",
            "toolCall": tool_call,
            "timestamp": datetime.now().isoformat()
        })

    async def send_completion(self, session_id: str, result: Dict[str, Any], email_status: Dict[str, Any]):
        await self.send_update(session_id, {
            "type": "analysis_complete",
            "result": result,
            "emailStatus": email_status,
            "isComplete": True,
            "timestamp": datetime.now().isoformat()
        })

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Investment Research Assistant API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket, session_id)
    try:
        while True:
            # Wait for messages from the client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "start_analysis":
                # Start the analysis in the background
                asyncio.create_task(run_analysis_with_streaming(
                    session_id,
                    message.get("query", ""),
                    message.get("userEmail", "shah.khubi@gmail.com")
                ))
            
    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        logger.error(f"WebSocket error for {session_id}: {e}")
        await manager.send_error(session_id, str(e))
        manager.disconnect(session_id)

async def run_analysis_with_streaming(session_id: str, query: str, user_email: str):
    """Run the investment analysis with real-time streaming updates"""
    try:
        # Send initial progress
        await manager.send_progress(session_id, "Initializing analysis...", 10)
        
        # Create the LangGraph workflow
        investment_graph = create_investment_research_graph()
        
        # Prepare initial state
        initial_state = {
            "messages": [{"role": "user", "content": query}],
            "stock_symbol": "",
            "research_data": {},
            "analysis_complete": False,
            "user_email": user_email,
            "email_status": {}
        }
        
        await manager.send_progress(session_id, "Starting investment analysis...", 20)
        
        # Track progress through the workflow
        node_progress = {
            "investment_agent": 30,
            "execute_tools": 60,
            "continue_research": 75,
            "send_final_email": 95
        }
        
        # Stream through the workflow
        final_state = None
        async for chunk in investment_graph.astream(initial_state, stream_mode="updates"):
            for node, values in chunk.items():
                logger.info(f"Processing node: {node}")
                
                # Update progress based on current node
                progress = node_progress.get(node, 50)
                await manager.send_progress(session_id, f"Processing: {node.replace('_', ' ').title()}", progress)
                
                # Handle tool calls
                if node == "execute_tools" and values.get("messages"):
                    last_message = values["messages"][-1]
                    if hasattr(last_message, 'name') and hasattr(last_message, 'content'):
                        tool_call = {
                            "id": str(uuid4()),
                            "name": last_message.name,
                            "arguments": {},
                            "result": last_message.content[:200] + "..." if len(last_message.content) > 200 else last_message.content,
                            "timestamp": datetime.now().isoformat(),
                            "status": "completed"
                        }
                        await manager.send_tool_call(session_id, tool_call)
                
                final_state = values
        
        # Final progress update
        await manager.send_progress(session_id, "Analysis complete", 100)
        
        # Extract results
        if final_state and final_state.get("messages"):
            analysis_content = final_state["messages"][-1].content if hasattr(final_state["messages"][-1], 'content') else str(final_state["messages"][-1])
            
            # Parse the analysis to extract key information
            result = {
                "content": analysis_content,
                "stockSymbol": extract_stock_symbol(query),
                "recommendation": extract_recommendation(analysis_content),
                "confidence": 0.85  # Mock confidence score
            }
            
            email_status = final_state.get("email_status", {
                "sent": False,
                "error": "Email status not available"
            })
            
            # Send completion message
            await manager.send_completion(session_id, result, email_status)
        
    except Exception as e:
        logger.error(f"Analysis error for session {session_id}: {e}")
        await manager.send_error(session_id, f"Analysis failed: {str(e)}")

def extract_stock_symbol(query: str) -> Optional[str]:
    """Extract stock symbol from query"""
    import re
    # Look for patterns like (AAPL), TSLA, etc.
    patterns = [
        r'\(([A-Z]{1,5})\)',  # (AAPL)
        r'\b([A-Z]{2,5})\b',  # AAPL
    ]
    
    for pattern in patterns:
        match = re.search(pattern, query.upper())
        if match:
            return match.group(1)
    return None

def extract_recommendation(content: str) -> Optional[str]:
    """Extract investment recommendation from analysis content"""
    content_lower = content.lower()
    if "buy" in content_lower and "recommend" in content_lower:
        return "BUY"
    elif "sell" in content_lower and "recommend" in content_lower:
        return "SELL"
    elif "hold" in content_lower and "recommend" in content_lower:
        return "HOLD"
    return None

# Additional REST endpoints for testing
@app.post("/analyze")
async def analyze_investment(request: AnalysisRequest):
    """REST endpoint for investment analysis (alternative to WebSocket)"""
    session_id = str(uuid4())
    
    # Start analysis in background
    asyncio.create_task(run_analysis_with_streaming(
        session_id, 
        request.query, 
        request.userEmail
    ))
    
    return AnalysisResponse(
        sessionId=session_id,
        status="started",
        message="Analysis started. Connect to WebSocket for real-time updates."
    )

@app.get("/sessions/{session_id}")
async def get_session_status(session_id: str):
    """Get the current status of an analysis session"""
    if session_id in manager.sessions:
        return manager.sessions[session_id]
    else:
        raise HTTPException(status_code=404, detail="Session not found")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 