"""
Database Repositories for Bot Conversations and Messages
Matches exact schema from database
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
from app.database.connection import execute_query

logger = logging.getLogger(__name__)


class ConversationRepository:
    """Repository for bot_conversations table"""
    
    @staticmethod
    def get_or_create_conversation(
        hospital_user_id: int,
        user_identifier: str
    ) -> Dict:
        """
        Get existing conversation or create new one
        Returns: {'id': int, 'hospital_user_id': int, ...}
        """
        try:
            # Check if conversation exists
            query = """
            SELECT id, hospital_user_id, user_identifier, summary, started_at
            FROM bot_conversations
            WHERE hospital_user_id = %s AND user_identifier = %s
            ORDER BY started_at DESC
            LIMIT 1
            """
            result = execute_query(query, (hospital_user_id, user_identifier))
            
            if result.get('success') and result.get('data'):
                conversation = result['data'][0]
                logger.info(f"✅ Retrieved conversation {conversation['id']}")
                return conversation
            
            # Create new conversation
            insert_query = """
            INSERT INTO bot_conversations (hospital_user_id, user_identifier, started_at)
            VALUES (%s, %s, NOW())
            """
            insert_result = execute_query(insert_query, (hospital_user_id, user_identifier))
            
            if insert_result.get('success'):
                conversation_id = insert_result.get('last_id')
                
                # Fetch the created conversation
                fetch_query = "SELECT * FROM bot_conversations WHERE id = %s"
                fetch_result = execute_query(fetch_query, (conversation_id,))
                
                if fetch_result.get('success') and fetch_result.get('data'):
                    conversation = fetch_result['data'][0]
                    logger.info(f"✅ Created conversation {conversation_id}")
                    return conversation
            
            raise Exception("Failed to create conversation")
            
        except Exception as e:
            logger.error(f"Error in get_or_create_conversation: {e}")
            raise
    
    @staticmethod
    def update_summary(conversation_id: int, summary: str):
        """Update conversation summary"""
        try:
            query = "UPDATE bot_conversations SET summary = %s WHERE id = %s"
            result = execute_query(query, (summary, conversation_id))
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Error updating conversation summary: {e}")
            return False
    
    @staticmethod
    def get_conversations_by_hospital(
        hospital_user_id: int,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict]:
        """Get all conversations for a hospital"""
        try:
            query = """
            SELECT 
                c.*,
                (SELECT COUNT(*) FROM bot_messages WHERE conversation_id = c.id) as message_count,
                (SELECT content FROM bot_messages WHERE conversation_id = c.id ORDER BY timestamp DESC LIMIT 1) as last_message
            FROM bot_conversations c
            WHERE c.hospital_user_id = %s
            ORDER BY c.started_at DESC
            LIMIT %s OFFSET %s
            """
            result = execute_query(query, (hospital_user_id, limit, offset))
            return result.get('data', [])
        except Exception as e:
            logger.error(f"Error getting conversations: {e}")
            return []


class MessageRepository:
    """Repository for bot_messages table"""
    
    @staticmethod
    def save_message(conversation_id: int, sender: str, content: str) -> Dict:
        """Save a message to the database"""
        try:
            query = """
            INSERT INTO bot_messages (conversation_id, sender, content, timestamp)
            VALUES (%s, %s, %s, %s)
            """
            result = execute_query(query, (conversation_id, sender, content, datetime.now()))
            
            if result.get('success'):
                logger.info(f"✅ Saved {sender} message to conversation {conversation_id}")
                return {"success": True, "message_id": result.get('last_id')}
            
            return {"success": False, "error": "Failed to save message"}
        except Exception as e:
            logger.error(f"Error saving message: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_conversation_messages(conversation_id: int, limit: int = 100) -> List[Dict]:
        """Get all messages for a conversation"""
        try:
            query = """
            SELECT id, conversation_id, sender, content, timestamp
            FROM bot_messages
            WHERE conversation_id = %s
            ORDER BY timestamp ASC
            LIMIT %s
            """
            result = execute_query(query, (conversation_id, limit))
            return result.get('data', [])
        except Exception as e:
            logger.error(f"Error getting messages: {e}")
            return []
    
    @staticmethod
    def get_recent_messages_by_hospital(hospital_user_id: int, limit: int = 100) -> List[Dict]:
        """Get recent messages across all conversations for a hospital"""
        try:
            query = """
            SELECT m.*, c.user_identifier, c.hospital_user_id
            FROM bot_messages m
            INNER JOIN bot_conversations c ON m.conversation_id = c.id
            WHERE c.hospital_user_id = %s
            ORDER BY m.timestamp DESC
            LIMIT %s
            """
            result = execute_query(query, (hospital_user_id, limit))
            return result.get('data', [])
        except Exception as e:
            logger.error(f"Error getting recent messages: {e}")
            return []


class ConfigRepository:
    """Repository for chatbot_configs table"""
    
    @staticmethod
    def get_config_by_hospital(hospital_user_id: int) -> Optional[Dict]:
        """Get chatbot config for a hospital"""
        try:
            query = """
            SELECT id, user_id, bot_name, welcome_message, primary_color, bot_icon
            FROM chatbot_configs
            WHERE user_id = %s
            LIMIT 1
            """
            result = execute_query(query, (hospital_user_id,))
            
            if result.get('success') and result.get('data'):
                return result['data'][0]
            return None
        except Exception as e:
            logger.error(f"Error getting config: {e}")
            return None
    
    @staticmethod
    def create_default_config(hospital_user_id: int) -> Optional[Dict]:
        """Create default config for a hospital"""
        try:
            query = """
            INSERT INTO chatbot_configs (user_id, bot_name, welcome_message, primary_color, bot_icon)
            VALUES (%s, %s, %s, %s, %s)
            """
            values = (
                hospital_user_id,
                'HealthBot',
                'Hello! How can I help you today?',
                '#3B82F6',
                None
            )
            result = execute_query(query, values)
            
            if result.get('success'):
                config_id = result.get('last_id')
                return ConfigRepository.get_config_by_hospital(hospital_user_id)
            return None
        except Exception as e:
            logger.error(f"Error creating default config: {e}")
            return None
