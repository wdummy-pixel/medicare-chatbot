"""
Message Repository
Handles bot_messages table operations
"""
from datetime import datetime
from typing import Dict, List, Optional
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)

class MessageRepository:
    """Repository for bot_messages table"""
    
    def save_message(
        self,
        conversation_id: int,
        sender: str,
        content: str,
        response_time_ms: Optional[int] = None
    ) -> Dict:
        """Save a message to the database with optional response time"""
        query = """
        INSERT INTO bot_messages
        (conversation_id, sender, content, timestamp)
        VALUES (%s, %s, %s, %s)
        """
        return execute_query(query, (conversation_id, sender, content, datetime.now()))
    
    def get_conversation_messages(
        self,
        conversation_id: int,
        limit: int = 100
    ) -> List[Dict]:
        """Get all messages for a conversation"""
        query = """
        SELECT * FROM bot_messages
        WHERE conversation_id = %s
        ORDER BY timestamp ASC
        LIMIT %s
        """
        result = execute_query(query, (conversation_id, limit))
        return result.get('data', [])
    
    def get_average_response_time(self, conversation_id: int) -> int:
        """Calculate average response time for a conversation"""
        query = """
        SELECT 
            AVG(time_diff) as avg_response_ms
        FROM (
            SELECT 
                conversation_id,
                TIMESTAMPDIFF(MICROSECOND, 
                    (SELECT timestamp 
                     FROM bot_messages prev 
                     WHERE prev.conversation_id = curr.conversation_id 
                     AND prev.sender = 'user' 
                     AND prev.timestamp < curr.timestamp 
                     ORDER BY prev.timestamp DESC 
                     LIMIT 1
                    ), 
                    curr.timestamp
                ) / 1000 as time_diff
            FROM bot_messages curr
            WHERE curr.conversation_id = %s 
            AND curr.sender = 'bot'
        ) response_times
        WHERE time_diff IS NOT NULL
        """
        
        result = execute_query(query, (conversation_id,))
        if result.get('success') and result.get('data'):
            avg_ms = result['data'][0].get('avg_response_ms')
            return int(avg_ms) if avg_ms else 0
        return 0
    
    def delete_old_messages(self, days: int = 30) -> Dict:
        """Delete messages older than specified days"""
        query = """
        DELETE FROM bot_messages
        WHERE timestamp < DATE_SUB(NOW(), INTERVAL %s DAY)
        """
        return execute_query(query, (days,))
