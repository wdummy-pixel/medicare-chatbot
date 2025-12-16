"""
Health Check & System Routes
System health, metrics, and session management
"""
from fastapi import APIRouter
from datetime import datetime
import logging

from app.services.session_service import SessionService
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()
session_service = SessionService()


@router.get("/health")
async def health_check():
    """Enhanced health check with session metrics"""
    cleaned = session_service.cleanup_old_sessions()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": settings.VERSION,
        "database": settings.DB_NAME,
        "sessions": {
            "active": session_service.get_active_sessions_count(),
            "authenticated": session_service.get_authenticated_sessions_count(),
            "cleaned_up": cleaned
        },
        "config": {
            "mcp_server": "in-process",
            "llm": "azure-openai",
            "auth": "jwt",
            "multi_tenant": True
        }
    }


@router.get("/sessions")
async def list_sessions():
    """List active sessions (for debugging/monitoring)"""
    return {
        "total_sessions": session_service.get_active_sessions_count(),
        "authenticated_sessions": session_service.get_authenticated_sessions_count()
    }
