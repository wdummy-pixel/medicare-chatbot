"""
Widget Routes - Public endpoints for chatbot widget
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import logging
from app.services.config_service import ConfigService

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/config/{hospital_user_id}")
async def get_widget_config(hospital_user_id: int):
    """
    Get chatbot widget configuration for a hospital
    Public endpoint - no authentication required
    """
    try:
        # logger.info(f"📥 Widget config request for hospital: {hospital_user_id}")
        
        config = ConfigService.get_chatbot_config(hospital_user_id)
        
        # Transform to frontend-friendly format
        widget_config = {
            'chatbotName': config.get('bot_name', 'HealthBot'),
            'welcomeMessage': config.get('welcome_message', 'Hello! How can I help you today?'),
            'primaryColor': config.get('primary_color', '#3B82F6'),
            'botIcon': config.get('bot_icon'),
            'hospitalUserId': hospital_user_id
        }
        
        # logger.info(f"✅ Served widget config for hospital {hospital_user_id}")
        return JSONResponse(content=widget_config)
        
    except Exception as e:
        logger.error(f"❌ Error getting widget config: {e}", exc_info=True)
        # Return default config instead of error
        return JSONResponse(
            content={
                'chatbotName': 'HealthBot',
                'welcomeMessage': 'Hello! How can I help you today?',
                'primaryColor': '#3B82F6',
                'botIcon': None,
                'hospitalUserId': hospital_user_id
            }
        )

@router.get("/conversations/{hospital_user_id}")
async def get_hospital_conversations(
    hospital_user_id: int,
    limit: int = 50,
    offset: int = 0
):
    """
    Get all conversations for a hospital (for dashboard)
    """
    try:
        from app.database.repositories.conversation_repository import ConversationRepository
        
        repo = ConversationRepository()
        conversations = repo.get_conversations_by_hospital(
            hospital_user_id=hospital_user_id,
            limit=limit,
            offset=offset
        )
        
        return JSONResponse(content={
            'success': True,
            'data': conversations,
            'count': len(conversations)
        })
        
    except Exception as e:
        logger.error(f"Error getting conversations: {e}")
        raise HTTPException(status_code=500, detail=str(e))
