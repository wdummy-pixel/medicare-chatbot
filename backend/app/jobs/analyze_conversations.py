"""
Background job to analyze conversations
Run this periodically (e.g., every hour via cron or scheduler)
"""

import asyncio
import logging
from app.database.connection import execute_query
from app.services.analytics_service import ConversationAnalytics
from app.database.repositories import ConversationRepository
logger = logging.getLogger(__name__)

async def analyze_pending_conversations():
    """Analyze all closed conversations that haven't been analyzed yet"""
    try:
        # Find conversations that are closed but not yet analyzed
        query = """
        SELECT bc.id
        FROM bot_conversations bc
        LEFT JOIN conversation_analytics ca ON bc.id = ca.conversation_id
        WHERE bc.status = 'closed'
        AND ca.id IS NULL
        AND bc.ended_at > DATE_SUB(NOW(), INTERVAL 7 DAY)
        LIMIT 50
        """
        result = execute_query(query, ())
        conversations = result.get('data', [])
        
        if not conversations:
            logger.info("No pending conversations to analyze")
            return
        
        logger.info(f"Found {len(conversations)} conversations to analyze")
        
        success_count = 0
        fail_count = 0
        
        for conv in conversations:
            try:
                await ConversationAnalytics.analyze_conversation(conv['id'])
                success_count += 1
            except Exception as e:
                logger.error(f"Failed to analyze conversation {conv['id']}: {e}")
                fail_count += 1
        
        logger.info(f"✅ Analysis complete: {success_count} succeeded, {fail_count} failed")
        
    except Exception as e:
        logger.error(f"Error in analyze_pending_conversations: {e}", exc_info=True)

async def close_stale_conversations():
    """Close conversations that have been inactive for more than 15 minutes"""
    try:
        closed_count = ConversationRepository.close_inactive_sessions(timeout_minutes=15)
        logger.info(f"Closed {closed_count} stale conversations")
    except Exception as e:
        logger.error(f"Error closing stale conversations: {e}")

if __name__ == "__main__":
    # Run both tasks
    asyncio.run(analyze_pending_conversations())
    asyncio.run(close_stale_conversations())
