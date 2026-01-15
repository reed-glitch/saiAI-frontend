from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.websocket_service import websocket_handler
from app.core.dependencies import get_current_user
import uuid
import asyncio

router = APIRouter()

@router.websocket("/ws/{search_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    search_id: str,
    db: Session = Depends(get_db)
):
    """Real-time WebSocket connection for search updates"""
    
    # Update handler with database connection
    websocket_handler.real_time_service.db = db
    websocket_handler.connection_manager.db = db
    
    await websocket_handler.handle_websocket(websocket, search_id)

@router.post("/start-real-time-search")
async def start_real_time_search(
    data: dict,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a real-time search with WebSocket updates"""
    
    search_id = str(uuid.uuid4())
    query = data.get("query", "")
    image_path = data.get("image_path")
    search_type = data.get("search_type", "text")  # text, image, hybrid
    
    # Initialize WebSocket handler
    websocket_handler.real_time_service.db = db
    websocket_handler.connection_manager.db = db
    
    print(f"Starting real-time search {search_id}")
    
    # Start search process in background
    search_task = None
    
    if search_type == "text":
        search_task = asyncio.create_task(
            websocket_handler.real_time_service.process_search_with_updates(
                search_id, query, user_id=1  # TODO: Get actual user ID
            )
        )
    elif search_type == "image":
        search_task = asyncio.create_task(
            websocket_handler.real_time_service.process_search_with_updates(
                search_id, "", image_path, user_id=1
            )
        )
    elif search_type == "hybrid":
        search_task = asyncio.create_task(
            websocket_handler.real_time_service.process_hybrid_search(
                search_id, query, image_path, user_id=1
            )
        )
    
    return {
        "search_id": search_id,
        "websocket_url": f"ws://localhost:8000/api/v1/advanced/ws/{search_id}",
        "search_type": search_type,
        "query": query,
        "status": "started",
        "message": f"Real-time {search_type} search initiated"
    }

@router.get("/ws-endpoints")
async def get_websocket_info():
    """Get WebSocket connection info"""
    return {
        "websocket_protocol": "WebSocket",
        "connection_url": "ws://localhost:8000/api/v1/advanced/ws/{search_id}",
        "available_search_types": ["text", "image", "hybrid"],
        "features": {
            "real_time_progress": True,
            "live_search_updates": True,
            "concurrent_connections": True,
            "error_handling": True,
            "search_cancellation": True
        },
        "usage": {
            "connect": "WebSocket connection with unique search_id",
            "start_search": "POST to /start-real-time-search",
            "receive_updates": "Real-time progress and results",
            "disconnect": "Automatic cleanup on disconnect"
        }
    }

@router.get("/active-searches")
async def get_active_searches():
    """Get list of active searches"""
    active_searches = []
    
    for search_id, connection in websocket_handler.connection_manager.active_connections.items():
        status = websocket_handler.connection_manager.get_search_status(search_id)
        
        active_searches.append({
            "search_id": search_id,
            "connected": True,
            "current_stage": status["current_stage"],
            "progress": status["progress"],
            "completed": status["completed"],
            "connection_time": "Connected"
        })
    
    return {
        "total_active": len(active_searches),
        "active_searches": active_searches,
        "timestamp": "real_time"
    }