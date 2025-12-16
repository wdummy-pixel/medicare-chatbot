"""
Background Service for Session Cleanup
Automatically closes inactive sessions
"""

import asyncio
import logging
from datetime import datetime
from app.database.repositories.conversation_repository import ConversationRepository
from app.core.config import settings

logger = logging.getLogger(__name__)

class SessionCleanupService:
    """Service to periodically close inactive sessions"""
    
    def __init__(self, check_interval_minutes: int = 5, timeout_minutes: int = 15):
        self.check_interval_minutes = check_interval_minutes
        self.timeout_minutes = timeout_minutes
        self.is_running = False
        self.conversation_repo = ConversationRepository()
    
    async def start(self):
        """Start the cleanup service"""
        self.is_running = True
        logger.info(f"🚀 Session cleanup service started (check every {self.check_interval_minutes}min, timeout: {self.timeout_minutes}min)")
        
        while self.is_running:
            try:
                await asyncio.sleep(self.check_interval_minutes * 60)
                
                if self.is_running:  # Check again after sleep
                    await self.cleanup_inactive_sessions()
            except asyncio.CancelledError:
                logger.info("🛑 Cleanup task cancelled")
                break
            except Exception as e:
                logger.error(f"Error in cleanup service: {e}")
    
    async def cleanup_inactive_sessions(self):
        """Close inactive sessions - mark as 'abandoned' (timeout)"""
        try:
            closed_count = self.conversation_repo.close_inactive_sessions(
                timeout_minutes=self.timeout_minutes
            )
            
            if closed_count > 0:
                logger.info(f"🗑️ Closed {closed_count} inactive sessions at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        except Exception as e:
            logger.error(f"Error cleaning up sessions: {e}")
    
    def stop(self):
        """Stop the cleanup service"""
        self.is_running = False
        logger.info("🛑 Session cleanup service stopped")

# Global instance
cleanup_service = SessionCleanupService(
    check_interval_minutes=getattr(settings, 'SESSION_CLEANUP_INTERVAL', 5),
    timeout_minutes=getattr(settings, 'SESSION_TIMEOUT_MINUTES', 15)
)
