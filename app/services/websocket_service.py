#!/usr/bin/env python3
"""
saiAI Real-time WebSocket Updates
Real-time search progress and live updates
"""

import asyncio
import json
from typing import Dict, List
from fastapi import WebSocket, WebSocketDisconnect
from app.services.advanced_search_service import AdvancedSearchService
from sqlalchemy.orm import Session
from app.database import get_db
import time

class SaiAIConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.search_tasks: Dict[str, Dict] = {}
    
    async def connect(self, websocket: WebSocket, search_id: str):
        """Accept and register new connection"""
        await websocket.accept()
        self.active_connections[search_id] = websocket
        
        await self.send_message(search_id, {
            "type": "connected",
            "message": f"Connected to saiAI search {search_id}",
            "search_id": search_id,
            "timestamp": time.time()
        })
    
    def disconnect(self, search_id: str):
        """Remove and close connection"""
        if search_id in self.active_connections:
            del self.active_connections[search_id]
        
        # Clean up any associated search task
        if search_id in self.search_tasks:
            del self.search_tasks[search_id]
    
    async def send_message(self, search_id: str, message: Dict):
        """Send message to specific search connection"""
        if search_id in self.active_connections:
            try:
                await self.active_connections[search_id].send_text(json.dumps(message))
            except Exception as e:
                print(f"Error sending message to {search_id}: {e}")
    
    async def broadcast_update(self, search_id: str, update: Dict):
        """Send update to all connections for a search"""
        if search_id in self.active_connections:
            await self.send_message(search_id, {
                **update,
                "timestamp": time.time()
            })
    
    async def update_search_progress(self, search_id: str, stage: str, progress: int, message: str = None):
        """Update search progress in real-time"""
        progress_data = {
            "type": "progress",
            "stage": stage,
            "progress": progress,
            "message": message or f"Processing {stage}...",
            "search_id": search_id,
            "timestamp": time.time()
        }
        
        if search_id in self.search_tasks:
            self.search_tasks[search_id]["current_stage"] = stage
            self.search_tasks[search_id]["progress"] = progress
        
        await self.broadcast_update(search_id, progress_data)
    
    async def search_complete(self, search_id: str, results: List[Dict]):
        """Mark search as complete and send results"""
        completion_data = {
            "type": "complete",
            "results": results,
            "total_results": len(results),
            "message": f"Search complete! Found {len(results)} results",
            "search_id": search_id,
            "timestamp": time.time()
        }
        
        if search_id in self.search_tasks:
            self.search_tasks[search_id]["completed"] = True
        
        await self.broadcast_update(search_id, completion_data)
    
    async def error_occurred(self, search_id: str, error: str, stage: str = "unknown"):
        """Handle and broadcast search errors"""
        error_data = {
            "type": "error",
            "error": error,
            "stage": stage,
            "message": f"Error in {stage}: {error}",
            "search_id": search_id,
            "timestamp": time.time()
        }
        
        await self.broadcast_update(search_id, error_data)
    
    def get_search_status(self, search_id: str) -> Dict:
        """Get current search status"""
        return self.search_tasks.get(search_id, {
            "current_stage": "idle",
            "progress": 0,
            "completed": False
        })

# Global connection manager
connection_manager = SaiAIConnectionManager()

class RealTimeSearchService:
    """Handles real-time search operations with WebSocket updates"""
    
    def __init__(self, db: Session):
        self.db = db
        self.advanced_search = AdvancedSearchService(db)
    
    async def process_search_with_updates(self, search_id: str, query: str, image_path: str = None, user_id: int = 1):
        """Process search with real-time progress updates"""
        try:
            # Start search
            await connection_manager.update_search_progress(
                search_id, "initializing", 0, "Initializing search..."
            )
            
            # Phase 1: Feature extraction
            await connection_manager.update_search_progress(
                search_id, "feature_extraction", 10, "Extracting features from query..."
            )
            
            await asyncio.sleep(0.5)  # Simulate processing time
            
            if image_path and os.path.exists(image_path):
                features = self.advanced_search.ai_search.extract_image_features(image_path)
                if "error" not in features:
                    await connection_manager.update_search_progress(
                        search_id, "feature_complete", 25, "Features extracted successfully"
                    )
                else:
                    await connection_manager.error_occurred(
                        search_id, "Feature extraction failed", "feature_extraction"
                    )
                    return
            
            # Phase 2: Search execution
            await connection_manager.update_search_progress(
                search_id, "searching", 30, "Performing search..."
            )
            
            await asyncio.sleep(1.0)  # Simulate search time
            
            # Phase 3: Processing results
            await connection_manager.update_search_progress(
                search_id, "processing_results", 70, "Processing search results..."
            )
            
            # Execute search
            if image_path:
                results = self.advanced_search.ai_search_by_image(image_path, user_id, 10)
            else:
                results = self.advanced_search.text_search(query, user_id, 10)
            
            await asyncio.sleep(0.5)
            
            await connection_manager.update_search_progress(
                search_id, "complete", 95, "Finalizing results..."
            )
            
            # Phase 4: Complete
            await connection_manager.search_complete(search_id, results)
            
        except Exception as e:
            await connection_manager.error_occurred(
                search_id, str(e), "search_processing"
            )
    
    async def process_hybrid_search(self, search_id: str, query: str, image_path: str, user_id: int = 1):
        """Process hybrid search with real-time updates"""
        try:
            # Initialize hybrid search
            await connection_manager.update_search_progress(
                search_id, "initializing", 0, "Initializing hybrid search..."
            )
            
            # Phase 1: Text search
            await connection_manager.update_search_progress(
                search_id, "text_search", 20, "Searching text content..."
            )
            
            text_results = self.advanced_search.text_search(query, user_id, 5)
            await asyncio.sleep(0.5)
            
            # Phase 2: Image search
            await connection_manager.update_search_progress(
                search_id, "image_search", 40, "Analyzing image similarity..."
            )
            
            image_results = []
            if image_path:
                image_results = self.advanced_search.ai_search_by_image(image_path, user_id, 5)
            
            await asyncio.sleep(0.5)
            
            # Phase 3: Combine and rank
            await connection_manager.update_search_progress(
                search_id, "hybrid_ranking", 60, "Combining and ranking results..."
            )
            
            # Combine results with AI-powered ranking
            combined_results = []
            for result in text_results:
                result["relevance_score"] = result.get("relevance_score", 0) * 0.6
                combined_results.append(result)
            
            for result in image_results:
                result["relevance_score"] = result.get("ai_confidence", 0) * 0.8
                combined_results.append(result)
            
            # Sort by relevance score
            combined_results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            final_results = combined_results[:10]
            
            await asyncio.sleep(0.5)
            
            # Phase 4: Complete
            await connection_manager.update_search_progress(
                search_id, "complete", 95, "Hybrid search complete!"
            )
            
            await connection_manager.search_complete(search_id, final_results)
            
        except Exception as e:
            await connection_manager.error_occurred(
                search_id, str(e), "hybrid_search"
            )
    
    async def process_batch_search(self, search_ids: List[str], queries: List[str], user_id: int = 1):
        """Process multiple searches in parallel with progress updates"""
        search_tasks = []
        
        for i, (search_id, query) in enumerate(zip(search_ids, queries)):
            task = asyncio.create_task(
                self.process_search_with_updates(search_id, query, user_id=user_id)
            )
            search_tasks.append(task)
        
        # Wait for all searches to complete
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        return {"completed": len([r for r in results if not isinstance(r, Exception)]),
                "errors": len([r for r in results if isinstance(r, Exception)]),
                "search_tasks": results}

class WebSocketSearchHandler:
    """WebSocket endpoint for real-time search updates"""
    
    def __init__(self):
        self.connection_manager = connection_manager
        self.real_time_service = RealTimeSearchService(None)
    
    async def handle_websocket(self, websocket: WebSocket, search_id: str):
        """Handle WebSocket connection and messages"""
        await self.connection_manager.connect(websocket, search_id)
        
        try:
            while True:
                # Wait for incoming messages
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message["type"] == "start_search":
                    query = message.get("query", "")
                    image_path = message.get("image_path")
                    
                    # Start real-time search
                    await self.real_time_service.process_search_with_updates(
                        search_id, query, image_path
                    )
                
                elif message["type"] == "start_hybrid":
                    query = message.get("query", "")
                    image_path = message.get("image_path")
                    
                    # Start hybrid search
                    await self.real_time_service.process_hybrid_search(
                        search_id, query, image_path
                    )
                
                elif message["type"] == "get_status":
                    status = self.connection_manager.get_search_status(search_id)
                    await self.connection_manager.send_message(search_id, status)
                
                elif message["type"] == "ping":
                    await self.connection_manager.send_message(search_id, {
                        "type": "pong",
                        "timestamp": time.time()
                    })
                
        except WebSocketDisconnect:
            self.connection_manager.disconnect(search_id)
            print(f"WebSocket disconnected: {search_id}")
        
        except Exception as e:
            print(f"WebSocket error for {search_id}: {e}")
            await self.connection_manager.error_occurred(
                search_id, str(e), "websocket_communication"
            )

# Export WebSocket handler for use in FastAPI endpoints
websocket_handler = WebSocketSearchHandler()