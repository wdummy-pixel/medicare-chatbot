"""
Analytics API Router
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from typing import Optional
import logging
from fastapi.responses import JSONResponse
from app.database.repositories.conversation_repository import ConversationRepository
from app.core.security import get_current_user
from app.services.analytics_service import ConversationAnalyticsService
from app.database.repositories.token_repository import TokenRepository

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])
logger = logging.getLogger(__name__)

# Add this new endpoint
@router.post("/analyze/{conversation_id}")
async def analyze_conversation(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Manually trigger AI analysis for a specific conversation
    Usage: POST /api/analytics/analyze/123
    """
    try:
        analytics = await ConversationAnalyticsService.analyze_conversation(conversation_id)
        
        if not analytics:
            raise HTTPException(status_code=404, detail="Conversation not found or analysis failed")
        
        return {
            "success": True,
            "message": "Conversation analyzed successfully",
            "analytics": analytics
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Add bulk analysis endpoint
@router.post("/analyze-bulk")
async def analyze_bulk_conversations(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Analyze multiple conversations at once
    Body: { "conversation_ids":  }[1][2]
    """
    try:
        body = await request.json()
        conversation_ids = body.get("conversation_ids", [])
        
        if not conversation_ids:
            raise HTTPException(status_code=400, detail="No conversation IDs provided")
        
        results = []
        for conv_id in conversation_ids:
            analytics = await ConversationAnalyticsService.analyze_conversation(conv_id)
            results.append({
                "conversation_id": conv_id,
                "success": analytics is not None,
                "analytics": analytics
            })
        
        return {
            "success": True,
            "analyzed": len([r for r in results if r["success"]]),
            "total": len(conversation_ids),
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze/{conversation_id}")
async def analyze_conversation(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Trigger AI analysis for a specific conversation
    
    **Usage:**
    ```
    POST /api/analytics/analyze/123
    ```
    """
    try:
        analytics = await ConversationAnalyticsService.analyze_conversation(conversation_id)
        
        if not analytics:
            raise HTTPException(status_code=404, detail="Conversation not found or analysis failed")
        
        return {
            "success": True,
            "message": "Conversation analyzed successfully",
            "analytics": analytics
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/{conversation_id}")
async def get_conversation_analytics(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Get analytics for a specific conversation
    
    **Returns:**
    - All AI-analyzed data for the conversation
    """
    try:
        analytics = ConversationRepository.get_analytics_by_conversation(conversation_id)
        
        if not analytics:
            return {
                "success": False,
                "message": "Analytics not found. Conversation may not be analyzed yet."
            }
        
        return {
            "success": True,
            "data": analytics
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/hospital/{hospital_user_id}/summary")
async def get_hospital_analytics_summary(
    hospital_user_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    current_user: dict = Depends(get_current_user)
):
    """
    Get aggregated analytics summary for a hospital
    
    **Returns:**
    - Total conversations
    - Average satisfaction score
    - Average engagement metrics
    - Bot effectiveness
    """
    try:
        # Verify user has access to this hospital
        if current_user.get('role') == 'client' and current_user.get('id') != hospital_user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        summary = ConversationRepository.get_analytics_summary(
            hospital_user_id=hospital_user_id,
            days=days
        )
        
        return {
            "success": True,
            "summary": summary,
            "period_days": days
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/hospital/{hospital_user_id}/conversations")
async def get_hospital_conversations(
    hospital_user_id: int,
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    status: Optional[str] = Query(None, pattern="^(active|closed)$"),
    current_user: dict = Depends(get_current_user)
):
    """
    Get conversations for a hospital with pagination
    
    **Query Parameters:**
    - limit: Max results (default: 50, max: 100)
    - offset: Skip results (default: 0)
    - status: Filter by status (active|closed)
    """
    try:
        # Verify access
        if current_user.get('role') == 'client' and current_user.get('id') != hospital_user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        conversations = ConversationRepository.get_conversations_by_hospital(
            hospital_user_id=hospital_user_id,
            limit=limit,
            offset=offset,
            status_filter=status
        )
        
        return {
            "success": True,
            "data": conversations,
            "count": len(conversations),
            "limit": limit,
            "offset": offset
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/hospital/{hospital_user_id}/tokens/summary")
async def get_hospital_token_summary(hospital_user_id: int):
    """Get token usage summary for a hospital"""
    try:
        summary = TokenRepository.get_hospital_summary(hospital_user_id)
        return JSONResponse(content={
            "success": True,
            "data": summary
        })
    except Exception as e:
        logger.error(f"Error getting token summary: {e}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@router.get("/hospital/{hospital_user_id}/tokens/daily")
async def get_hospital_daily_usage(
    hospital_user_id: int,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Get daily token usage for a hospital"""
    try:
        usage = TokenRepository.get_hospital_usage_by_date(
            hospital_user_id, start_date, end_date
        )
        return JSONResponse(content={
            "success": True,
            "data": usage
        })
    except Exception as e:
        logger.error(f"Error getting daily usage: {e}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@router.get("/conversation/{conversation_id}/tokens")
async def get_conversation_tokens(conversation_id: int):
    """Get token usage for a specific conversation"""
    try:
        tokens = TokenRepository.get_conversation_tokens(conversation_id)
        return JSONResponse(content={
            "success": True,
            "data": tokens
        })
    except Exception as e:
        logger.error(f"Error getting conversation tokens: {e}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )