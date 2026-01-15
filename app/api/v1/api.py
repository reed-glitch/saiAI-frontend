from fastapi import APIRouter
from app.api.v1.endpoints import auth, videos, scenes, search, ai_search_simple, standalone_ai, websocket_endpoints, performance

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(videos.router, prefix="/videos", tags=["videos"])
api_router.include_router(scenes.router, prefix="/scenes", tags=["scenes"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(ai_search_simple.router, prefix="/advanced", tags=["advanced_search"])
api_router.include_router(standalone_ai.router, prefix="/ai", tags=["standalone_ai"])
api_router.include_router(websocket_endpoints.router, prefix="/websocket", tags=["websocket"])
api_router.include_router(performance.router, prefix="/performance", tags=["performance"])