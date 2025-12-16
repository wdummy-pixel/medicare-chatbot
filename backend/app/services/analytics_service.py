"""
AI-Powered Conversation Analytics Service
Analyzes conversations and extracts insights using LLM
"""

import logging
import json
from typing import Dict, Optional, List
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.core.config import settings
from app.database.repositories.conversation_repository import ConversationRepository
from app.database.repositories.message_repository import MessageRepository
from app.database.connection import execute_query

logger = logging.getLogger(__name__)


class ConversationAnalyticsService:
    """Service for AI-powered conversation analysis"""
    
    @staticmethod
    def get_analytics_llm() -> AzureChatOpenAI:
        """Get LLM specifically for analytics (lower temperature for consistency)"""
        return AzureChatOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            temperature=0.2  # Low temperature for consistent analysis
        )
    
    @staticmethod
    async def analyze_conversation(conversation_id: int) -> Optional[Dict]:
        """
        Analyze a conversation using AI and extract comprehensive insights
        
        Args:
            conversation_id: ID of the conversation to analyze
            
        Returns:
            Dictionary containing all analytics fields
        """
        try:
            logger.info(f"🔍 Analyzing conversation {conversation_id} with AI...")
            
            # Get conversation details
            query = "SELECT * FROM bot_conversations WHERE id = %s"
            result = execute_query(query, (conversation_id,))
            
            if not result.get('success') or not result.get('data'):
                logger.error(f"Conversation {conversation_id} not found")
                return None
            
            conversation = result['data'][0]
            
            # Get all messages in the conversation
            message_repo = MessageRepository()
            messages = message_repo.get_conversation_messages(conversation_id, limit=1000)
            
            if not messages:
                logger.warning(f"No messages found for conversation {conversation_id}")
                return None
            
            # Build conversation transcript
            transcript = ConversationAnalyticsService._build_transcript(messages)
            
            # Analyze with AI
            analytics = await ConversationAnalyticsService._ai_analyze(
                conversation_id=conversation_id,
                transcript=transcript,
                conversation_metadata=conversation
            )
            
            # Save analytics to database
            if analytics:
                success = await ConversationAnalyticsService._save_analytics(
                    conversation_id=conversation_id,
                    analytics=analytics,
                    conversation=conversation,
                    message_count=len(messages)
                )
                
                if success:
                    logger.info(f"✅ Successfully analyzed conversation {conversation_id}")
                    return analytics
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing conversation {conversation_id}: {e}", exc_info=True)
            return None
    
    @staticmethod
    def _build_transcript(messages: List[Dict]) -> str:
        """Build a readable transcript from messages"""
        transcript_lines = []
        
        for msg in messages:
            sender = msg.get('sender', 'unknown').upper()
            content = msg.get('content', '')
            timestamp = msg.get('timestamp', '')
            
            transcript_lines.append(f"[{timestamp}] {sender}: {content}")
        
        return "\n".join(transcript_lines)
    
    @staticmethod
    async def _ai_analyze(
        conversation_id: int,
        transcript: str,
        conversation_metadata: Dict
    ) -> Optional[Dict]:
        """Use AI to analyze the conversation and extract insights"""
        
        system_prompt = """You are a healthcare conversation analyst. Analyze the following medical chatbot conversation and extract structured insights.

Your task is to analyze the conversation and provide a JSON response with the following fields:

1. summary: A concise 2-3 sentence summary of the conversation (max 200 chars)
2. sentiment: Overall sentiment (Positive, Neutral, Negative, Frustrated, Satisfied)
3. intent_category: Primary intent (Information_Seeking, Appointment_Booking, Doctor_Search, Symptom_Discussion, General_Inquiry, Complaint)
4. detected_symptoms: Comma-separated list of symptoms mentioned by user (or "None")
5. topics_discussed: Comma-separated list of main topics (e.g., "headache, appointments, doctor availability")
6. urgency_level: Urgency assessment (Low, Medium, High, Emergency)
7. patient_satisfaction_score: Score from 0.0 to 5.0 based on user responses
8. action_items: What actions were taken or need to be taken (e.g., "Appointment booked", "Doctor search completed")
9. medical_specialties_mentioned: Specialties discussed (e.g., "Cardiology, Pediatrics" or "None")
10. outcome: Conversation outcome (Resolved, Partially_Resolved, Unresolved, Abandoned, Requires_Followup)
11. user_engagement_score: Score from 0.0 to 5.0 (how engaged was the user)
12. bot_effectiveness_score: Score from 0.0 to 5.0 (how well did the bot handle the query)
13. conversation_quality: Overall quality (Excellent, Good, Fair, Poor)

Return ONLY valid JSON with these exact field names. Do not include any markdown formatting or code blocks."""

        user_prompt = f"""Analyze this healthcare chatbot conversation:

CONVERSATION METADATA:
- Conversation ID: {conversation_id}
- User Type: {"Authenticated Patient" if conversation_metadata.get('patient_id') else "Guest"}
- Duration: {conversation_metadata.get('duration', 'N/A')} minutes

FULL TRANSCRIPT:
{transcript}

Provide your analysis as a JSON object with all required fields."""

        try:
            llm = ConversationAnalyticsService.get_analytics_llm()
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = await llm.ainvoke(messages)
             # Parse AI response
            analysis_text = response.content.strip()

            # Extract JSON from response (handle markdown code blocks)
            if "```json" in analysis_text:
                # Extract content between ```json and the next ```
                analysis_text = analysis_text.split("```json", 1)[1]
                analysis_text = analysis_text.split("```", 1)[0].strip()
            elif "```" in analysis_text:
                # Fallback: extract content between the first pair of ```
                analysis_text = analysis_text.split("```", 1)[1]
                analysis_text = analysis_text.split("```", 1)[0].strip()

            # Parse JSON
            analytics = json.loads(analysis_text)
            

            
            logger.info(f"✅ AI analysis completed for conversation {conversation_id}")
            return analytics
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"Raw response: {analysis_text}")
            return None
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}", exc_info=True)
            return None
    
    @staticmethod
    async def _save_analytics(
        conversation_id: int,
        analytics: Dict,
        conversation: Dict,
        message_count: int
    ) -> bool:
        """Save analytics to conversation_analytics table"""
        try:
            # Calculate message counts
            user_msg_query = """
                SELECT COUNT(*) as count
                FROM bot_messages
                WHERE conversation_id = %s AND sender = 'user'
            """
            bot_msg_query = """
                SELECT COUNT(*) as count
                FROM bot_messages
                WHERE conversation_id = %s AND sender = 'bot'
            """
            
            user_result = execute_query(user_msg_query, (conversation_id,))
            bot_result = execute_query(bot_msg_query, (conversation_id,))
            
            user_messages = user_result['data'][0]['count'] if user_result.get('success') and user_result.get('data') else 0
            bot_messages = bot_result['data'][0]['count'] if bot_result.get('success') and bot_result.get('data') else 0
            
            # Get average response time
            message_repo = MessageRepository()
            avg_response_time_ms = message_repo.get_average_response_time(conversation_id)
            logger.info(f"🕐 Calculated avg_response_time_ms: {avg_response_time_ms}ms")
            
            # Calculate duration
            from datetime import datetime
            started_at = conversation.get('started_at')
            ended_at = conversation.get('ended_at') or conversation.get('last_activity')
            
            duration_minutes = 0
            if started_at and ended_at:
                if isinstance(started_at, str):
                    started_at = datetime.fromisoformat(started_at.replace('Z', '+00:00'))
                if isinstance(ended_at, str):
                    ended_at = datetime.fromisoformat(ended_at.replace('Z', '+00:00'))
                duration_minutes = int((ended_at - started_at).total_seconds() / 60)
            
            # Get current timestamp for analyzed_at
            analyzed_at = datetime.now()
            
            # Helper function to convert to JSON array
            def to_json_array(value, field_name="unknown"):
                """Convert comma-separated string or list to JSON string"""
                try:
                    if value is None or value == "":
                        return json.dumps([])
                    
                    if isinstance(value, str):
                        value_lower = value.lower().strip()
                        if value_lower in ['none', 'n/a', 'null', 'not applicable']:
                            return json.dumps([])
                        
                        try:
                            parsed = json.loads(value)
                            if isinstance(parsed, list):
                                return json.dumps(parsed)
                            else:
                                return json.dumps([parsed])
                        except json.JSONDecodeError:
                            items = [item.strip() for item in value.split(',') if item.strip()]
                            return json.dumps(items)
                    
                    if isinstance(value, list):
                        return json.dumps(value)
                    
                    if isinstance(value, (dict, int, float, bool)):
                        return json.dumps([value])
                    
                    return json.dumps([str(value)])
                
                except Exception as e:
                    logger.error(f"Error converting {field_name} to JSON: {e}, value: {value}")
                    return json.dumps([])
            
            # ✅ NEW: Normalize urgency level to match database enum
            def normalize_urgency_level(value):
                """
                Normalize urgency level to match database enum: ('low','medium','high','critical')
                """
                if not value:
                    return 'low'  # Default
                
                value_lower = str(value).lower().strip()
                
                # Map variations to database values
                urgency_map = {
                    'low': 'low',
                    'medium': 'medium',
                    'moderate': 'medium',
                    'high': 'high',
                    'critical': 'critical',
                    'emergency': 'critical',  # Map emergency to critical
                    'urgent': 'high'
                }
                
                return urgency_map.get(value_lower, 'low')  # Default to 'low' if unknown
            
            # ✅ NEW: Normalize conversation quality to match database enum
            def normalize_quality(value):
                """
                Normalize quality to match database enum: ('excellent','good','average','poor')
                """
                if not value:
                    return 'average'
                
                value_lower = str(value).lower().strip()
                
                quality_map = {
                    'excellent': 'excellent',
                    'good': 'good',
                    'average': 'average',
                    'fair': 'average',  # Map fair to average
                    'poor': 'poor',
                    'bad': 'poor'
                }
                
                return quality_map.get(value_lower, 'average')
            
            # Convert JSON fields
            detected_symptoms_json = to_json_array(analytics.get('detected_symptoms'), 'detected_symptoms')
            topics_discussed_json = to_json_array(analytics.get('topics_discussed'), 'topics_discussed')
            action_items_json = to_json_array(analytics.get('action_items'), 'action_items')
            medical_specialties_json = to_json_array(analytics.get('medical_specialties_mentioned'), 'medical_specialties_mentioned')
            
            # Get user_identifier from conversation
            user_identifier = conversation.get('user_identifier') or f"guest_{conversation_id}"
            
            # ✅ Normalize enum values
            urgency_level = normalize_urgency_level(analytics.get('urgency_level'))
            conversation_quality = normalize_quality(analytics.get('conversation_quality'))
            
            # Log analytics data
            logger.info(f"📊 Analytics data for conversation {conversation_id}:")
            logger.info(f"  - user_identifier: {user_identifier}")
            logger.info(f"  - avg_response_time_ms: {avg_response_time_ms}")
            logger.info(f"  - urgency_level: {urgency_level} (normalized from: {analytics.get('urgency_level')})")
            logger.info(f"  - conversation_quality: {conversation_quality} (normalized from: {analytics.get('conversation_quality')})")
            logger.info(f"  - analyzed_at: {analyzed_at}")
            
            # Insert or update analytics
            query = """
                INSERT INTO conversation_analytics (
                    conversation_id,
                    hospital_user_id,
                    user_identifier,
                    patient_id,
                    started_at,
                    ended_at,
                    status,
                    duration_minutes,
                    message_count,
                    user_messages,
                    bot_messages,
                    avg_response_time_ms,
                    summary,
                    sentiment,
                    intent_category,
                    detected_symptoms,
                    topics_discussed,
                    urgency_level,
                    patient_satisfaction_score,
                    action_items,
                    medical_specialties_mentioned,
                    outcome,
                    user_engagement_score,
                    bot_effectiveness_score,
                    conversation_quality,
                    analyzed_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
                ON DUPLICATE KEY UPDATE
                    user_identifier = VALUES(user_identifier),
                    summary = VALUES(summary),
                    sentiment = VALUES(sentiment),
                    intent_category = VALUES(intent_category),
                    detected_symptoms = VALUES(detected_symptoms),
                    topics_discussed = VALUES(topics_discussed),
                    urgency_level = VALUES(urgency_level),
                    patient_satisfaction_score = VALUES(patient_satisfaction_score),
                    action_items = VALUES(action_items),
                    medical_specialties_mentioned = VALUES(medical_specialties_mentioned),
                    outcome = VALUES(outcome),
                    user_engagement_score = VALUES(user_engagement_score),
                    bot_effectiveness_score = VALUES(bot_effectiveness_score),
                    conversation_quality = VALUES(conversation_quality),
                    message_count = VALUES(message_count),
                    user_messages = VALUES(user_messages),
                    bot_messages = VALUES(bot_messages),
                    avg_response_time_ms = VALUES(avg_response_time_ms),
                    duration_minutes = VALUES(duration_minutes),
                    analyzed_at = VALUES(analyzed_at),
                    updated_at = NOW()
            """
            
            params = (
                conversation_id,
                conversation.get('hospital_user_id'),
                user_identifier,
                conversation.get('patient_id'),
                conversation.get('started_at'),
                conversation.get('ended_at'),
                conversation.get('status'),
                duration_minutes,
                message_count,
                user_messages,
                bot_messages,
                avg_response_time_ms,
                analytics.get('summary', '')[:500],
                analytics.get('sentiment', 'Neutral'),
                analytics.get('intent_category'),
                detected_symptoms_json,
                topics_discussed_json,
                urgency_level,  # ✅ Now normalized
                analytics.get('patient_satisfaction_score', 0.0),
                action_items_json,
                medical_specialties_json,
                analytics.get('outcome', 'Resolved'),
                analytics.get('user_engagement_score', 0.0),
                analytics.get('bot_effectiveness_score', 0.0),
                conversation_quality,  # Now normalized
                analyzed_at
            )
            
            result = execute_query(query, params)
            
            if result.get('success'):
                logger.info(f"Analytics saved for conversation {conversation_id}")
                return True
            else:
                logger.error(f"Failed to save analytics: {result.get('error', 'Unknown error')}")
                return False
        
        except Exception as e:
            logger.error(f"Error saving analytics: {e}", exc_info=True)
            return False
