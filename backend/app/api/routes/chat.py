"""
Chat Routes
Main chatbot conversation endpoint with file upload support
"""

from fastapi import APIRouter, BackgroundTasks, Request, Header, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import json
import logging

from app.services.session_service import SessionService
from app.services.message_service import MessageService
from app.services.agent_service import AgentService
from app.services.pdf_service import PDFService
from app.core.security import extract_token_from_header, get_patient_from_token
from app.services.analytics_service import ConversationAnalyticsService
from app.database.repositories.conversation_repository import ConversationRepository
from app.database.repositories.token_repository import TokenRepository

logger = logging.getLogger(__name__)
router = APIRouter()

session_service = SessionService()
message_service = MessageService()
pdf_service = PDFService()

def parse_json_response(response_text: str) -> any:
    """Try to parse JSON from response text"""
    if not response_text:
        return None
    
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks
        import re
        json_match = re.search(r'``````', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except:
                pass
        return None

@router.post("/chat")
async def chat_endpoint(
    request: Request,
    authorization: Optional[str] = Header(None)
):
    """
    Main chat endpoint with file upload support
    Saves all messages to database and processes with AI agent
    """
    try:
        # Parse request (support both JSON and multipart/form-data)
        content_type = (request.headers.get("content-type") or "").lower()
        user_text = ""
        session_id = None
        hospital_user_id = None
        uploaded_file = None
        force_new_conversation = False  # ✅ NEW FLAG

        if "multipart/form-data" in content_type:
            form = await request.form()
            user_text = form.get("text", "")
            session_id = form.get("sessionId") or form.get("session_id")
            hospital_user_id = form.get("hospitalUserId")
            uploaded_file = form.get("file")
            force_new_conversation = form.get("forceNewConversation") == "true"  # ✅ Parse flag
        else:
            body = await request.json()
            user_text = body.get("text", "")
            session_id = body.get("sessionId") or body.get("session_id")
            hospital_user_id = body.get("hospitalUserId")
            force_new_conversation = body.get("forceNewConversation", False)  # ✅ Parse flag

        # Validate required fields
        if not session_id:
            raise HTTPException(status_code=400, detail="Missing sessionId")
        if not hospital_user_id:
            raise HTTPException(status_code=400, detail="Missing hospitalUserId")

        hospital_user_id = int(hospital_user_id)
        
        user_agent = request.headers.get("user-agent", None)
        client_host = request.client.host if request.client else None
        logger.info(f"💬 Chat request - Session: {session_id}, Hospital: {hospital_user_id}, ForceNew: {force_new_conversation}")

        # Get patient from token if authenticated
        current_patient = None
        patient_email = None
        if authorization:
            token = extract_token_from_header(authorization)
            if token:
                try:
                    current_patient = get_patient_from_token(token)
                    patient_email = current_patient.get('email')
                    logger.info(f"✓ Authenticated as patient: {current_patient.get('patient_id')} ({patient_email})")
                except Exception as e:
                    logger.warning(f"Token verification failed: {e}")

        # Handle file upload (PDF)
        extracted_report_text = None
        if uploaded_file:
            try:
                filename = getattr(uploaded_file, "filename", "uploaded_file")
                file_content_type = getattr(uploaded_file, "content_type", "").lower()
                logger.info(f"📎 File upload: {filename} ({file_content_type})")

                if "pdf" in file_content_type or filename.lower().endswith(".pdf"):
                    file_bytes = await uploaded_file.read()
                    extracted_report_text = await pdf_service.extract_text_from_pdf(file_bytes)
                else:
                    file_bytes = await uploaded_file.read()
                    try:
                        extracted_report_text = file_bytes.decode("utf-8", errors="ignore")[:8000]
                    except:
                        extracted_report_text = "[Unable to read file as text]"
            except Exception as e:
                logger.error(f"File processing error: {e}")
                extracted_report_text = "[Error processing uploaded file]"

        # Build final user message
        user_message = user_text.strip()
        if extracted_report_text:
            report_header = f"[User uploaded medical report: {getattr(uploaded_file, 'filename', 'report')}]\n"
            report_header += "Please analyze the report and provide clinical insights in markdown.\n\n"
            user_message = f"{report_header}{extracted_report_text}\n\nUser question: {user_message or 'Please analyze the report.'}"

        if not user_message:
            raise HTTPException(status_code=400, detail="No text or file provided")

        # Get or create session (in-memory)
        session = session_service.get_or_create_session(session_id, hospital_user_id)

        # Update session with patient data if authenticated
        if current_patient:
            session.set_patient(
                patient_id=current_patient['patient_id'],
                patient_data=current_patient,
                token=extract_token_from_header(authorization)
            )
        else:
            if session.is_authenticated():
                logger.info("⚠️ Auth removed - clearing session patient data")
                session.clear_patient()
                session.agent = None
            
            # Format user_identifier
            if current_patient:
                user_identifier = patient_email if patient_email else f"patient:{current_patient['patient_id']}"
            else:
                user_identifier = f"guest:{session_id}"
            

        # Get or create conversation in database
        conversation = await message_service.get_or_create_conversation(
            session_id=session_id,
            hospital_user_id=hospital_user_id,
            patient_id=current_patient.get('patient_id') if current_patient else None,
            patient_email=patient_email,
            user_agent=user_agent,
            ip_address=client_host,
            force_new=force_new_conversation  # ✅ Pass flag here
        )

        # Store conversation_id in session
        session.conversation_id = conversation['id']

        # Save user message to database
        await message_service.save_user_message(
            conversation_id=conversation['id'],
            message_text=user_message
        )

        # Create or get agent
        if not session.agent:
            logger.info(f"🤖 Creating agent for session: {session_id}")
            session.agent = await AgentService.create_agent(
                session_id=session_id,
                hospital_user_id=hospital_user_id,
                patient_data=current_patient,
                conversation_id=conversation['id']
            )

        # Invoke agent
        logger.info(f"🧠 Invoking agent...")
        try:
            response = await session.agent.ainvoke({
                "input": user_message,
                "chat_history": session.history[-10:]
            })

            final_response = response.get("output", "I apologize, I couldn't process that request.")

            # Update session history
            session.history.append(("user", user_message))
            session.history.append(("assistant", final_response))
            session.update_activity()

            logger.info(f"✓ Agent response generated")

        except Exception as e:
            logger.error(f"Agent invocation error: {e}", exc_info=True)
            final_response = "I apologize, I'm having trouble processing your request right now."

        # Try to parse JSON response
        parsed_json = parse_json_response(str(final_response))

        # Check if authentication is required
        if isinstance(parsed_json, dict) and parsed_json.get("requires_auth"):
            if not session.is_authenticated():
                logger.info("⚠️ Authentication required for this operation")

                await message_service.save_bot_message(
                    conversation_id=conversation['id'],
                    message_text=json.dumps(parsed_json)
                )

                return JSONResponse(content={
                    "message": parsed_json,
                    "sessionId": session_id,
                    "authenticated": False
                })

        # Save bot response to database
        await message_service.save_bot_message(
            conversation_id=conversation['id'],
            message_text=str(final_response)
        )

        return JSONResponse(content={
            "message": parsed_json if parsed_json else final_response,
            "sessionId": session_id,
            "authenticated": session.is_authenticated()
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": f"Error: {str(e)}"}
        )

@router.post("/close-session")
async def close_session_endpoint(
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(None)
):
    """
    Close current session immediately and trigger AI analytics in background
    Called when user clicks "New Chat"
    """
    try:
        body = await request.json()
        session_id = body.get("sessionId")
        hospital_user_id = body.get("hospitalUserId")
        
        if not session_id or not hospital_user_id:
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        hospital_user_id = int(hospital_user_id)
        
        # Get patient from token if authenticated
        current_patient = None
        if authorization:
            token = extract_token_from_header(authorization)
            if token:
                try:
                    current_patient = get_patient_from_token(token)
                except Exception as e:
                    logger.warning(f"Token verification failed: {e}")
        
        # Build user identifier
        if current_patient:
            user_identifier = current_patient.get('email') or f"patient:{current_patient['patient_id']}"
            patient_id = current_patient['patient_id']
        else:
            user_identifier = f"guest:{session_id}"
            patient_id = None
        
        # ✅ Get session to extract token usage
        session = session_service.get_session(session_id)
        
        if session and session.agent:
            # ✅ Get token usage from agent (now works!)
            token_usage = session.agent.get_token_usage()
            
            if token_usage and session.conversation_id:
                # ✅ Save token usage to database
                success = TokenRepository.save_token_usage(
                    conversation_id=session.conversation_id,
                    hospital_user_id=hospital_user_id,
                    session_id=session_id,
                    prompt_tokens=token_usage['prompt_tokens'],
                    completion_tokens=token_usage['completion_tokens'],
                    total_tokens=token_usage['total_tokens'],
                    model_name=token_usage['model_name'],
                    cost_usd=token_usage['cost_usd']
                )
                
                if success:
                    logger.info(
                        f"✅ Saved token usage for session {session_id}: "
                        f"{token_usage['total_tokens']} tokens, "
                        f"${token_usage['cost_usd']:.6f}"
                    )
                else:
                    logger.error(f"❌ Failed to save token usage for session {session_id}")
            else:
                if not token_usage:
                    logger.warning(f"⚠️ No token usage data available for session {session_id}")
                if not session.conversation_id:
                    logger.warning(f"⚠️ No conversation_id found for session {session_id}")
        else:
            logger.warning(f"⚠️ No session or agent found for session_id {session_id}")
        
        # Close previous sessions (WITHOUT triggering analytics inline)
        closed_count = ConversationRepository.close_previous_sessions(
            hospital_user_id=hospital_user_id,
            user_identifier=user_identifier,
            patient_id=patient_id,
            trigger_analytics=False
        )
        
        logger.info(f"✅ Closed {closed_count} session(s) for {user_identifier}")
        
        # Get the conversation IDs that were just closed
        if closed_count > 0:
            get_closed_query = """
                SELECT id FROM bot_conversations
                WHERE hospital_user_id = %s
                AND status = 'closed'
                AND ended_at >= DATE_SUB(NOW(), INTERVAL 1 MINUTE)
            """
            
            from app.database.connection import execute_query
            closed_result = execute_query(get_closed_query, (hospital_user_id,))
            
            if closed_result.get('success') and closed_result.get('data'):
                for conv in closed_result['data']:
                    conv_id = conv['id']
                    # Schedule analytics as background task
                    background_tasks.add_task(
                        ConversationAnalyticsService.analyze_conversation,
                        conv_id
                    )
                    logger.info(f"🤖 Scheduled AI analysis for conversation {conv_id}")
        
        # Clear in-memory session
        session_service.clear_session(session_id)
        
        return JSONResponse(content={
            "success": True,
            "message": f"Closed {closed_count} session(s) and scheduled AI analysis",
            "closedCount": closed_count
        })
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error closing session: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )
