"""
Session Management Service
Handles session lifecycle and cleanup
"""
from typing import Dict, Optional
from datetime import datetime, timedelta
import logging
from app.models.session_models import SessionData
from app.core.config import settings

logger = logging.getLogger(__name__)

# In-memory session storage
session_store: Dict[str, SessionData] = {}


class SessionService:
    """Service for managing chat sessions"""
    
    @staticmethod
    def get_or_create_session(session_id: str, hospital_user_id: int) -> SessionData:
        """Get existing session or create new one"""
        if session_id in session_store:
            session = session_store[session_id]
            session.update_activity()
            return session
        
        # Create new session
        session = SessionData(
            session_id=session_id,
            hospital_user_id=hospital_user_id
        )
        session_store[session_id] = session
        logger.info(f"📝 Created new session: {session_id} for hospital: {hospital_user_id}")
        return session
    
    @staticmethod
    def get_session(session_id: str) -> Optional[SessionData]:
        """Get session by ID"""
        return session_store.get(session_id)
    
    @staticmethod
    def clear_session(session_id: str) -> bool:
        """
        Clear a session's state (history, agent, conversation_id)
        Returns: True if session was found and cleared, False otherwise
        """
        session = session_store.get(session_id)
        if session:
            session.history = []
            session.agent = None
            session.conversation_id = None
            logger.info(f"🧹 Cleared session state for {session_id}")
            return True
        logger.warning(f"⚠️ Session {session_id} not found for clearing")
        return False
    
    # ✅ ADD THIS NEW METHOD TOO (OPTIONAL)
    @staticmethod
    def delete_session(session_id: str) -> bool:
        """
        Completely delete a session from memory
        Returns: True if session was deleted, False if not found
        """
        if session_id in session_store:
            del session_store[session_id]
            logger.info(f"🗑️ Deleted session {session_id}")
            return True
        return False
    
    @staticmethod
    def cleanup_old_sessions():
        """Remove sessions that haven't been active recently"""
        current_time = datetime.now()
        timeout = timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
        
        expired_sessions = [
            session_id for session_id, session in session_store.items()
            if current_time - session.last_activity > timeout
        ]
        
        for session_id in expired_sessions:
            session_store.pop(session_id, None)
            logger.info(f"🗑️ Cleaned up expired session: {session_id}")
        
        return len(expired_sessions)
    
    @staticmethod
    def get_active_sessions_count() -> int:
        """Get count of active sessions"""
        return len(session_store)
    
    @staticmethod
    def get_authenticated_sessions_count() -> int:
        """Get count of authenticated sessions"""
        return sum(1 for session in session_store.values() if session.is_authenticated())
