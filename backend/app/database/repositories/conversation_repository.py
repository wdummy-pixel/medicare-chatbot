"""
Enhanced Conversation Repository with Session Management
Handles bot_conversations table with proper session tracking
"""
from typing import Dict, List, Optional
from datetime import datetime
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)


class ConversationRepository:
    """Repository for bot_conversations table with session tracking"""
    
    @staticmethod
    def close_previous_sessions(
        hospital_user_id: int,
        user_identifier: str,
        patient_id: Optional[int] = None,
        exclude_conversation_id: Optional[int] = None,
        trigger_analytics: bool = False  # ✅ Changed default to False
    ) -> int:
        """
        Close any previous active sessions for the same user
        Returns: Number of sessions closed
        """
        try:
            # Build query based on authentication status
            if patient_id:
                # For authenticated users - close by patient_id
                query = """
                UPDATE bot_conversations
                SET ended_at = NOW(),
                    status = 'closed'
                WHERE hospital_user_id = %s
                AND patient_id = %s
                AND status = 'active'
                AND id != COALESCE(%s, 0)
                """
                params = (hospital_user_id, patient_id, exclude_conversation_id)
            else:
                # For guest users - close by user_identifier (except current session)
                query = """
                UPDATE bot_conversations
                SET ended_at = NOW(),
                    status = 'closed'
                WHERE hospital_user_id = %s
                AND user_identifier = %s
                AND status = 'active'
                AND id != COALESCE(%s, 0)
                """
                params = (hospital_user_id, user_identifier, exclude_conversation_id)
            
            result = execute_query(query, params)
            closed_count = result.get('affected_rows', 0)
            
            if closed_count > 0:
                logger.info(f"✅ Closed {closed_count} previous active sessions for {user_identifier}")
                
                # ✅ REMOVED: Don't trigger analytics here anymore
                # Analytics should be triggered from the API endpoint using BackgroundTasks
            
            return closed_count
            
        except Exception as e:
            logger.error(f"Error closing previous sessions: {e}")
            return 0
    
    @staticmethod
    def get_or_create_conversation(
        hospital_user_id: int,
        user_identifier: str,
        patient_id: Optional[int] = None,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
        force_new: bool = False  # Add this parameter
    ) -> Dict:
        """
        Get active conversation or create new one
        
        Args:
            hospital_user_id: Hospital/client user ID
            user_identifier: Unique identifier for user (email or guest:sessionId)
            patient_id: Optional patient ID for authenticated users
            user_agent: Browser user agent
            ip_address: Client IP address
            force_new: If True, always create new conversation (close previous ones)
            
        Returns:
            Conversation dictionary
        """
        try:
            if not force_new:
                # If force_new is True, skip searching for existing conversation
                
                # Build query based on authentication status
                if patient_id:
                    # For authenticated users - search by patient_id (more reliable)
                    query = """
                    SELECT 
                        id, hospital_user_id, user_identifier, patient_id,
                        summary, started_at, last_activity, ended_at, status
                    FROM bot_conversations
                    WHERE hospital_user_id = %s
                    AND patient_id = %s
                    AND status = 'active'
                    AND last_activity >= DATE_SUB(NOW(), INTERVAL 15 MINUTE)
                    ORDER BY started_at DESC
                    LIMIT 1
                    """
                    params = (hospital_user_id, patient_id)
                else:
                    # For guest users - search by user_identifier (session-based)
                    query = """
                    SELECT 
                        id, hospital_user_id, user_identifier, patient_id,
                        summary, started_at, last_activity, ended_at, status
                    FROM bot_conversations
                    WHERE hospital_user_id = %s
                    AND user_identifier = %s
                    AND status = 'active'
                    AND last_activity >= DATE_SUB(NOW(), INTERVAL 15 MINUTE)
                    ORDER BY started_at DESC
                    LIMIT 1
                    """
                    params = (hospital_user_id, user_identifier)
                
                result = execute_query(query, params)
                
                if result.get('success') and result.get('data'):
                    conversation = result['data'][0]
                    logger.info(f"✅ Retrieved active conversation {conversation['id']} for {user_identifier}")
                    
                    # Update last_activity
                    ConversationRepository.update_activity(conversation['id'])
                    return conversation
            
            # Close any previous active sessions before creating new one
            ConversationRepository.close_previous_sessions(
                hospital_user_id=hospital_user_id,
                user_identifier=user_identifier,
                patient_id=patient_id
            )
            
            # Create new conversation
            insert_query = """
            INSERT INTO bot_conversations (
                hospital_user_id, user_identifier, patient_id,
                user_agent, ip_address, started_at, last_activity, status
            ) VALUES (%s, %s, %s, %s, %s, NOW(), NOW(), 'active')
            """
            
            insert_result = execute_query(
                insert_query,
                (hospital_user_id, user_identifier, patient_id, user_agent, ip_address)
            )
            
            if insert_result.get('success'):
                conversation_id = insert_result.get('last_id')
                
                # Fetch the created conversation
                fetch_query = "SELECT * FROM bot_conversations WHERE id = %s"
                fetch_result = execute_query(fetch_query, (conversation_id,))
                
                if fetch_result.get('success') and fetch_result.get('data'):
                    conversation = fetch_result['data'][0]
                    user_type = "authenticated" if patient_id else "guest"
                    force_msg = " (forced new)" if force_new else ""
                    logger.info(f"✅ Created new {user_type} conversation {conversation_id} for {user_identifier}{force_msg}")
                    return conversation
            
            raise Exception("Failed to create conversation")
            
        except Exception as e:
            logger.error(f"Error in get_or_create_conversation: {e}")
            raise
    
    @staticmethod
    def update_activity(conversation_id: int) -> bool:
        """Update last_activity timestamp"""
        try:
            query = """
            UPDATE bot_conversations
            SET last_activity = NOW()
            WHERE id = %s AND status = 'active'
            """
            result = execute_query(query, (conversation_id,))
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Error updating activity: {e}")
            return False
    
    @staticmethod
    def end_conversation(conversation_id: int, summary: Optional[str] = None) -> bool:
        """Explicitly end a conversation"""
        try:
            query = """
            UPDATE bot_conversations
            SET ended_at = NOW(),
                status = 'closed',
                summary = COALESCE(%s, summary)
            WHERE id = %s AND status = 'active'
            """
            result = execute_query(query, (summary, conversation_id))
            
            if result.get('success') and result.get('affected_rows', 0) > 0:
                logger.info(f"✅ Ended conversation {conversation_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error ending conversation: {e}")
            return False
    
    @staticmethod
    def close_inactive_sessions(timeout_minutes: int = 15) -> int:
        """
        Close sessions inactive for specified minutes
        Returns: Number of sessions closed
        """
        try:
            query = """
            UPDATE bot_conversations
            SET ended_at = last_activity,
                status = 'closed'
            WHERE status = 'active'
            AND last_activity < DATE_SUB(NOW(), INTERVAL %s MINUTE)
            AND ended_at IS NULL
            """
            result = execute_query(query, (timeout_minutes,))
            closed_count = result.get('affected_rows', 0)
            
            if closed_count > 0:
                logger.info(f"✅ Closed {closed_count} inactive sessions")
            
            return closed_count
        except Exception as e:
            logger.error(f"Error closing inactive sessions: {e}")
            return 0
    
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
        offset: int = 0,
        status_filter: Optional[str] = None
    ) -> List[Dict]:
        """Get all conversations for a hospital"""
        try:
            where_clauses = ["bc.hospital_user_id = %s"]
            params = [hospital_user_id]
            
            if status_filter:
                where_clauses.append("bc.status = %s")
                params.append(status_filter)
            
            params.extend([limit, offset])
            
            query = f"""
            SELECT 
                bc.*,
                (SELECT COUNT(*) FROM bot_messages WHERE conversation_id = bc.id) as message_count,
                (SELECT content FROM bot_messages WHERE conversation_id = bc.id ORDER BY timestamp DESC LIMIT 1) as last_message
            FROM bot_conversations bc
            WHERE {' AND '.join(where_clauses)}
            ORDER BY bc.started_at DESC
            LIMIT %s OFFSET %s
            """
            
            result = execute_query(query, tuple(params))
            return result.get('data', [])
        except Exception as e:
            logger.error(f"Error getting conversations: {e}")
            return []
    
    @staticmethod
    def get_analytics_by_conversation(conversation_id: int) -> Optional[Dict]:
        """Get analytics for a specific conversation"""
        try:
            query = "SELECT * FROM conversation_analytics WHERE conversation_id = %s"
            result = execute_query(query, (conversation_id,))
            
            if result.get('success') and result.get('data'):
                return result['data'][0]
            return None
        except Exception as e:
            logger.error(f"Error getting conversation analytics: {e}")
            return None
    
    @staticmethod
    def get_analytics_summary(hospital_user_id: int, days: int = 30) -> Dict:
        """Get aggregated analytics summary"""
        try:
            query = """
            SELECT 
                COUNT(*) as total_conversations,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active_conversations,
                SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) as closed_conversations,
                AVG(duration_minutes) as avg_duration_minutes,
                AVG(message_count) as avg_messages_per_conversation,
                SUM(message_count) as total_messages,
                AVG(patient_satisfaction_score) as avg_satisfaction,
                AVG(user_engagement_score) as avg_engagement,
                AVG(bot_effectiveness_score) as avg_bot_effectiveness
            FROM conversation_analytics
            WHERE hospital_user_id = %s
            AND started_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
            """
            result = execute_query(query, (hospital_user_id, days))
            
            if result.get('success') and result.get('data'):
                return result['data'][0]
            return {}
        except Exception as e:
            logger.error(f"Error getting analytics summary: {e}")
            return {}
