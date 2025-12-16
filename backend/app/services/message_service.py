"""
Message Service - With Response Time Tracking
"""
from typing import Dict, Optional, List
import logging
import time
from app.database.repositories.conversation_repository import ConversationRepository
from app.database.repositories.message_repository import MessageRepository

logger = logging.getLogger(__name__)

class MessageService:
    """Service for managing messages and conversations"""
    
    def __init__(self):
        self.conversation_repo = ConversationRepository()
        self.message_repo = MessageRepository()
        self.message_timings = {}  # Track user message timestamps
    
    async def get_or_create_conversation(
        self,
        session_id: str,
        hospital_user_id: int,
        patient_id: Optional[int] = None,
        patient_email: Optional[str] = None,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
        force_new: bool = False
    ) -> Dict:
        """
        Get or create conversation with proper user identification
        """
        try:
            # Format user_identifier
            if patient_id:
                user_identifier = patient_email if patient_email else f"patient:{patient_id}"
            else:
                user_identifier = f"guest:{session_id}"
            
            conversation = self.conversation_repo.get_or_create_conversation(
                hospital_user_id=hospital_user_id,
                user_identifier=user_identifier,
                patient_id=patient_id,
                user_agent=user_agent,
                ip_address=ip_address,
                force_new=force_new
            )
            
            return conversation
        except Exception as e:
            logger.error(f"Error in get_or_create_conversation: {e}")
            raise
    
    async def save_user_message(
        self,
        conversation_id: int,
        message_text: str
    ) -> bool:
        """Save user message and track timing for response time calculation"""
        try:
            # Store timestamp when user sent message
            self.message_timings[conversation_id] = time.time()
            
            result = self.message_repo.save_message(
                conversation_id=conversation_id,
                sender='user',
                content=message_text
            )
            
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Error saving user message: {e}")
            return False
    
    async def save_bot_message(
        self,
        conversation_id: int,
        message_text: str
    ) -> bool:
        """Save bot message and calculate response time"""
        try:
            # Calculate response time if we have the user message timestamp
            response_time_ms = None
            if conversation_id in self.message_timings:
                response_time_ms = int((time.time() - self.message_timings[conversation_id]) * 1000)
                logger.info(f"⏱️ Bot response time: {response_time_ms}ms for conversation {conversation_id}")
                # Clear timing after calculating
                del self.message_timings[conversation_id]
            
            result = self.message_repo.save_message(
                conversation_id=conversation_id,
                sender='bot',
                content=str(message_text),
                response_time_ms=response_time_ms
            )
            
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Error saving bot message: {e}")
            return False
    
    async def get_conversation_history(
        self,
        conversation_id: int,
        limit: int = 100
    ) -> List[Dict]:
        """Get conversation message history"""
        try:
            return self.message_repo.get_conversation_messages(
                conversation_id=conversation_id,
                limit=limit
            )
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
