"""
Token Usage Repository
Tracks and aggregates token usage per hospital
"""
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)

class TokenRepository:
    """Repository for token usage tracking"""
    
    @staticmethod
    def save_token_usage(
        conversation_id: int,
        hospital_user_id: int,
        session_id: str,
        prompt_tokens: int,
        completion_tokens: int,
        total_tokens: int,
        model_name: str = "gpt-4",
        cost_usd: float = 0.0
    ) -> bool:
        """
        Save token usage for a conversation
        
        Args:
            conversation_id: Conversation ID
            hospital_user_id: Hospital user ID
            session_id: Session ID
            prompt_tokens: Input tokens
            completion_tokens: Output tokens
            total_tokens: Total tokens
            model_name: Model used
            cost_usd: Estimated cost in USD
            
        Returns:
            Success status
        """
        try:
            query = """
                INSERT INTO token_usage 
                (conversation_id, hospital_user_id, session_id, prompt_tokens, 
                 completion_tokens, total_tokens, model_name, cost_usd)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            result = execute_query(
                query,
                (conversation_id, hospital_user_id, session_id, prompt_tokens,
                 completion_tokens, total_tokens, model_name, cost_usd)
            )
            
            if result.get('success'):
                # Update hospital summary
                TokenRepository._update_hospital_summary(
                    hospital_user_id, prompt_tokens, completion_tokens, 
                    total_tokens, cost_usd
                )
                logger.info(f"Saved token usage for conversation {conversation_id}: {total_tokens} tokens")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error saving token usage: {e}")
            return False
    
    @staticmethod
    def _update_hospital_summary(
        hospital_user_id: int,
        prompt_tokens: int,
        completion_tokens: int,
        total_tokens: int,
        cost_usd: float
    ):
        """Update hospital token summary (upsert)"""
        try:
            query = """
                INSERT INTO hospital_token_summary
                (hospital_user_id, total_prompt_tokens, total_completion_tokens,
                total_tokens, total_cost_usd, total_conversations)
                VALUES (%s, %s, %s, %s, %s, 1)
                ON DUPLICATE KEY UPDATE
                    total_prompt_tokens = total_prompt_tokens + %s,
                    total_completion_tokens = total_completion_tokens + %s,
                    total_tokens = total_tokens + %s,
                    total_cost_usd = total_cost_usd + %s,
                    total_conversations = total_conversations + 1
            """
            
            # ✅ CAPTURE the result!
            result = execute_query(
                query,
                (hospital_user_id, prompt_tokens, completion_tokens, total_tokens, cost_usd,
                prompt_tokens, completion_tokens, total_tokens, cost_usd)
            )
            
            # ✅ CHECK if it succeeded!
            if result.get('success'):
                logger.info(
                    f"✅ Updated hospital {hospital_user_id} summary: "
                    f"+{total_tokens} tokens, +${cost_usd:.6f}"
                )
            else:
                logger.error(
                    f"❌ Failed to update hospital summary: "
                    f"{result.get('error', 'Unknown error')}"
                )
        
        except Exception as e:
            logger.error(f"❌ Exception updating hospital summary: {e}", exc_info=True)

    
    @staticmethod
    def get_conversation_tokens(conversation_id: int) -> Optional[Dict]:
        """Get token usage for a specific conversation"""
        try:
            query = "SELECT * FROM token_usage WHERE conversation_id = %s"
            result = execute_query(query, (conversation_id,))
            
            if result.get('success') and result.get('data'):
                return result.get('data')[0]
            return None
            
        except Exception as e:
            logger.error(f"Error getting conversation tokens: {e}")
            return None
    
    @staticmethod
    def get_hospital_summary(hospital_user_id: int) -> Dict:
        """Get token usage summary for a hospital"""
        try:
            query = "SELECT * FROM hospital_token_summary WHERE hospital_user_id = %s"
            result = execute_query(query, (hospital_user_id,))
            
            if result.get('success') and result.get('data'):
                return result.get('data')[0]
            
            return {
                'total_prompt_tokens': 0,
                'total_completion_tokens': 0,
                'total_tokens': 0,
                'total_cost_usd': 0.0,
                'total_conversations': 0
            }
            
        except Exception as e:
            logger.error(f"Error getting hospital summary: {e}")
            return {}
    
    @staticmethod
    def get_hospital_usage_by_date(
        hospital_user_id: int,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict]:
        """Get token usage grouped by date for a hospital"""
        try:
            where_clauses = ["hospital_user_id = %s"]
            params = [hospital_user_id]
            
            if start_date:
                where_clauses.append("DATE(created_at) >= %s")
                params.append(start_date)
            
            if end_date:
                where_clauses.append("DATE(created_at) <= %s")
                params.append(end_date)
            
            query = f"""
                SELECT 
                    DATE(created_at) as usage_date,
                    COUNT(*) as conversation_count,
                    SUM(prompt_tokens) as total_prompt_tokens,
                    SUM(completion_tokens) as total_completion_tokens,
                    SUM(total_tokens) as total_tokens,
                    SUM(cost_usd) as total_cost
                FROM token_usage
                WHERE {' AND '.join(where_clauses)}
                GROUP BY DATE(created_at)
                ORDER BY usage_date DESC
            """
            
            result = execute_query(query, tuple(params))
            return result.get('data') if result.get('success') else []
            
        except Exception as e:
            logger.error(f"Error getting usage by date: {e}")
            return []
