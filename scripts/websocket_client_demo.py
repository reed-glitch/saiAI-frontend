#!/usr/bin/env python3
"""
saiAI WebSocket Client Demo
Connects to saiAI WebSocket for real-time search updates
"""

import asyncio
import json
import websockets
import time

class SaiAIWebSocketClient:
    """WebSocket client for testing saiAI real-time features"""
    
    def __init__(self, uri: str):
        self.uri = uri
        self.websocket = None
        self.search_id = None
        self.search_type = None
        self.results = []
    
    async def connect(self):
        """Connect to saiAI WebSocket"""
        try:
            self.websocket = await websockets.connect(self.uri)
            print(f"Connected to saiAI WebSocket: {self.uri}")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    async def start_text_search(self, search_id: str, query: str):
        """Start a text search via WebSocket"""
        if not self.websocket:
            print("Not connected to WebSocket")
            return
        
        message = {
            "type": "start_search",
            "search_type": "text",
            "query": query
        }
        
        await self.websocket.send(json.dumps(message))
        print(f"Started text search: {query}")
    
    async def start_image_search(self, search_id: str, image_path: str):
        """Start an image search via WebSocket"""
        if not self.websocket:
            print("Not connected to WebSocket")
            return
        
        message = {
            "type": "start_search",
            "search_type": "image",
            "image_path": image_path
        }
        
        await self.websocket.send(json.dumps(message))
        print(f"Started image search: {image_path}")
    
    async def start_hybrid_search(self, search_id: str, query: str, image_path: str):
        """Start a hybrid search via WebSocket"""
        if not self.websocket:
            print("Not connected to WebSocket")
            return
        
        message = {
            "type": "start_hybrid",
            "search_type": "hybrid",
            "query": query,
            "image_path": image_path
        }
        
        await self.websocket.send(json.dumps(message))
        print(f"Started hybrid search: query='{query}', image='{image_path}'")
    
    async def listen_for_updates(self):
        """Listen for real-time updates"""
        if not self.websocket:
            print("Not connected to WebSocket")
            return
        
        try:
            while True:
                message = await self.websocket.recv()
                data = json.loads(message)
                
                message_type = data.get("type", "unknown")
                timestamp = data.get("timestamp", 0)
                
                if message_type == "progress":
                    stage = data.get("stage", "unknown")
                    progress = data.get("progress", 0)
                    message_text = data.get("message", "")
                    
                    print(f"[PROGRESS] {timestamp} - {stage}: {progress}% - {message_text}")
                    
                elif message_type == "complete":
                    results = data.get("results", [])
                    total = data.get("total_results", 0)
                    
                    print(f"[COMPLETE] {timestamp} - Found {total} results")
                    
                    # Display results summary
                    for i, result in enumerate(results[:5], 1):
                        result_type = result.get("type", "unknown")
                        similarity = result.get("similarity_score", 0)
                        title = result.get("title", "")
                        url = result.get("url", "")
                        
                        print(f"  {i}. {result_type} - {title} (similarity: {similarity:.2f})")
                        print(f"     URL: {url}")
                    
                    self.results = results
                    
                elif message_type == "error":
                    error = data.get("error", "Unknown error")
                    stage = data.get("stage", "unknown")
                    print(f"[ERROR] {timestamp} - {stage}: {error}")
                    
                elif message_type == "connected":
                    print(f"[CONNECTED] {timestamp} - Connected to saiAI WebSocket")
                    print(f"Search ID: {data.get('search_id')}")
                    
                elif message_type == "pong":
                    print(f"[PONG] {timestamp} - Server heartbeat")
                
        except websockets.exceptions.ConnectionClosed:
            print("WebSocket connection closed")
            break
        except Exception as e:
            print(f"Error receiving messages: {e}")
    
    async def ping_server(self):
        """Send ping to keep connection alive"""
        if self.websocket:
            message = {
                "type": "ping",
                "timestamp": time.time()
            }
            await self.websocket.send(json.dumps(message))
            print("Sent ping to server")
    
    async def disconnect(self):
        """Disconnect from WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.websocket = None
            print("Disconnected from WebSocket")

async def test_real_time_search():
    """Test real-time search functionality"""
    client = SaiAIWebSocketClient("ws://localhost:8000/api/v1/advanced/ws/test-search-123")
    
    # Connect to WebSocket
    if not await client.connect():
        return
    
    try:
        # Test 1: Text search
        print("\n=== Testing Text Search ===")
        await client.start_text_search("test-search-123", "red background scene")
        await asyncio.sleep(8)  # Wait for results
        await client.listen_for_updates()
        
        # Test 2: Image search
        print("\n=== Testing Image Search ===")
        # Note: This would require an actual image file
        # await client.start_image_search("test-search-123", "path/to/image.jpg")
        # await asyncio.sleep(8)
        # await client.listen_for_updates()
        
        # Test 3: Hybrid search
        print("\n=== Testing Hybrid Search ===")
        # Note: This would require both query and image
        # await client.start_hybrid_search("test-search-123", "red car", "path/to/image.jpg")
        # await asyncio.sleep(8)
        # await client.listen_for_updates()
        
        # Test 4: Multiple searches
        print("\n=== Testing Multiple Searches ===")
        # Simulate concurrent searches with different types
        search_tasks = []
        
        # Start several searches concurrently
        for i in range(3):
            search_id = f"concurrent-search-{i}"
            message = {
                "type": "start_search",
                "search_type": "text",
                "query": f"concurrent query {i}",
                "search_id": search_id
            }
            await client.websocket.send(json.dumps(message))
            search_tasks.append(search_id)
        
        # Listen for updates
        await asyncio.sleep(10)
        
        # Get status of all searches
        status_message = {
            "type": "get_status",
            "search_id": "status-check"
        }
        await client.websocket.send(json.dumps(status_message))
        
        await asyncio.sleep(2)
        await client.listen_for_updates()
        
    finally:
        await client.disconnect()

if __name__ == "__main__":
    print("saiAI WebSocket Client Demo")
    print("=" * 50)
    
    try:
        asyncio.get_event_loop().run_until_complete(
            asyncio.create_task(test_real_time_search())
        )
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"Test failed: {e}")