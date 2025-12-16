"""
Agent Service
LangChain agent creation and management
"""
import logging
import json
from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import StructuredTool
from langchain.agents import create_agent
from pydantic import create_model, Field

from fastmcp import Client
from app.mcp.server import mcp
from app.core.config import settings

from app.services.token_callback import TokenUsageCallback

logger = logging.getLogger(__name__)


class AgentWrapper:
    """Wrapper to make LangGraph agent compatible with legacy ainvoke interface"""
    
    def __init__(self, langgraph_agent, system_prompt: str, 
                 conversation_id: int = None, hospital_user_id: int = None, 
                 session_id: str = None):
        self.agent = langgraph_agent
        self.system_prompt = system_prompt
        self.conversation_id = conversation_id
        self.hospital_user_id = hospital_user_id
        self.session_id = session_id
        self.token_callback = None

        if conversation_id and hospital_user_id and session_id:
            self.token_callback = TokenUsageCallback(
                conversation_id, hospital_user_id, session_id
            )
    
    async def ainvoke(self, inputs: dict) -> dict:
        """Convert legacy ainvoke call to LangGraph format"""
        user_input = inputs.get("input", "")
        chat_history = inputs.get("chat_history", [])
        
        # Start with system message
        messages = [SystemMessage(content=self.system_prompt)]
        
        # Convert chat history to messages
        for role, content in chat_history:
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
        
        # Add current user message
        messages.append(HumanMessage(content=user_input))
        
        # Invoke agent with messages
        try:
            config = {}
            if self.token_callback:
                config['callbacks'] = [self.token_callback]
            result = await self.agent.ainvoke(
                {"messages": messages},
                config=config
            )
            
            # Extract final message from result
            if isinstance(result, dict) and "messages" in result:
                final_messages = result["messages"]
                if final_messages and len(final_messages) > 0:
                    last_message = final_messages[-1]
                    output = last_message.content if hasattr(last_message, "content") else str(last_message)
                else:
                    output = "I apologize, I couldn't process that request."
            else:
                output = str(result)
            
            return {"output": output}
        except Exception as e:
            logger.error(f"Agent invocation error: {e}", exc_info=True)
            return {"output": "I apologize, I'm having trouble processing your request right now."}
        
    def get_token_usage(self) -> Optional[Dict]:
        """
        Get accumulated token usage from the callback
        
        Returns:
            Dictionary with token usage stats or None if no callback
        """
        if self.token_callback:
            return self.token_callback.get_usage_summary()
        return None


class AgentService:
    """Service for creating and managing LangChain agents"""
    
    @staticmethod
    def get_llm():
        """Initialize Azure OpenAI LLM"""
        try:
            return AzureChatOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
                temperature=0.7
            )
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise
    
    @staticmethod
    def convert_json_schema_to_pydantic(json_schema: dict) -> dict:
        """Convert JSON schema to Pydantic field definitions"""
        if not json_schema or 'properties' not in json_schema:
            return {}
        
        properties = json_schema['properties']
        required = json_schema.get('required', [])
        fields = {}
        
        type_mapping = {
            'string': str,
            'integer': int,
            'number': float,
            'boolean': bool,
            'array': list,
            'object': dict,
            'null': type(None)
        }
        
        for param_name, param_info in properties.items():
            param_type = param_info.get('type', 'string')
            param_desc = param_info.get('description', '')
            param_default = param_info.get('default')
            
            python_type = type_mapping.get(param_type, str)
            
            if param_name not in required:
                python_type = Optional[python_type]
                if param_default is None:
                    param_default = None
            
            if param_default is not None:
                fields[param_name] = (python_type, Field(default=param_default, description=param_desc))
            elif param_name not in required:
                fields[param_name] = (python_type, Field(default=None, description=param_desc))
            else:
                fields[param_name] = (python_type, Field(description=param_desc))
        
        return fields
    
    @staticmethod
    async def create_agent(
        session_id: str,
        hospital_user_id: int,
        patient_data: Optional[Dict] = None,
        conversation_id: Optional[int] = None
    ):
        """
        Create LangChain agent with MCP tools
        
        Args:
            session_id: Session identifier
            hospital_user_id: Hospital user ID for multi-tenancy
            patient_data: Optional authenticated patient data
        
        Returns:
            AgentExecutor instance
        """
        logger.info(f"🤖 Creating agent for session: {session_id}, hospital: {hospital_user_id}")
        
        langchain_tools = []
        
        try:
            # Connect to MCP server and get tools
            async with Client(mcp) as client:
                logger.info("✓ Connected to MCP server")
                tools_list = await client.list_tools()
                logger.info(f"✓ Discovered {len(tools_list)} tools")
                
                # Convert MCP tools to LangChain tools
                for tool in tools_list:
                    tool_name = tool.name
                    tool_desc = tool.description or f"Execute {tool_name}"
                    tool_schema = tool.inputSchema if hasattr(tool, 'inputSchema') else {}
                                        
                    pydantic_fields = AgentService.convert_json_schema_to_pydantic(tool_schema)
                    
                    # Create tool wrapper
                    async def create_tool_wrapper(t_name: str):
                        async def tool_wrapper(**kwargs) -> Any:
                            try:
                                # Inject hospital_user_id if required by tool
                                if 'hospital_user_id' in kwargs:
                                    kwargs['hospital_user_id'] = hospital_user_id
                                
                                async with Client(mcp) as tool_client:
                                    logger.info(f"🔧 Calling tool: {t_name}")
                                    result = await tool_client.call_tool(t_name, kwargs)
                                    
                                    if hasattr(result, 'content'):
                                        if isinstance(result.content, list) and len(result.content) > 0:
                                            response_text = str(result.content[0].text if hasattr(result.content[0], 'text') else result.content[0])
                                            try:
                                                return json.loads(response_text)
                                            except json.JSONDecodeError:
                                                return {"success": False, "message": response_text}
                                        return {"success": False, "message": str(result.content)}
                                    return {"success": False, "message": str(result)}
                            
                            except Exception as e:
                                logger.error(f"Error calling tool {t_name}: {e}")
                                return {"success": False, "error": str(e)}
                        
                        return tool_wrapper
                    
                    wrapper = await create_tool_wrapper(tool_name)
                    
                    # Create LangChain tool
                    if pydantic_fields:
                        args_schema = create_model(f"{tool_name}_args", **pydantic_fields)
                        lc_tool = StructuredTool(
                            name=tool_name,
                            description=tool_desc,
                            coroutine=wrapper,
                            args_schema=args_schema
                        )
                    else:
                        lc_tool = StructuredTool.from_function(
                            coroutine=wrapper,
                            name=tool_name,
                            description=tool_desc
                        )
                    
                    langchain_tools.append(lc_tool)
            
            logger.info(f"✓ Created {len(langchain_tools)} LangChain tools")
            
            # Create system prompt
            system_prompt = AgentService.create_system_prompt(hospital_user_id, patient_data)
            
            # Initialize LLM
            llm = AgentService.get_llm()
            
            # Create agent using the new create_agent function
            # create_agent in LangChain 1.0.8 only accepts model and tools
            agent_executor = create_agent(
                model=llm,
                tools=langchain_tools
            )
            
            # Wrap in compatibility layer with system prompt
            wrapped_agent = AgentWrapper(
                agent_executor, 
                system_prompt,
                conversation_id=conversation_id,
                hospital_user_id=hospital_user_id,
                session_id=session_id
            )
            
            logger.info(f"✓ Agent created successfully for session: {session_id}")
            return wrapped_agent
        
        except Exception as e:
            logger.error(f"✗ Failed to create agent: {e}", exc_info=True)
            raise
    
    @staticmethod
    def create_system_prompt(hospital_user_id: int, patient_data: Optional[Dict]) -> str:
        AUTH_JSON = '{"requires_auth": true, "action": "booking", "message": "Please login or register to continue."}'

        if patient_data:
            patient_context = f"""
    CURRENT USER STATUS: AUTHENTICATED ✓

    Patient Information:
    - Patient ID: {patient_data.get('patient_id')}
    - Name: {patient_data.get('first_name', '')} {patient_data.get('last_name', '')}
    - Email: {patient_data.get('email')}
    - Phone: {patient_data.get('phone')}
    - Hospital User ID: {patient_data.get('hospital_user_id')}

    AUTHENTICATION: VERIFIED
    You may perform ALL patient & appointment operations for this user.

    IMPORTANT:
    - Always use patient_id={patient_data.get('patient_id')} and hospital_user_id={hospital_user_id} in all patient and appointment tools.
    """
        else:
            patient_context = f"""
    CURRENT USER STATUS: NOT AUTHENTICATED

    ✅ You CAN respond to these WITHOUT authentication:
    - General greetings and small talk
    - General health questions and educational medical information
    - Doctor searches and doctor information
    - Symptom discussions (brief, NOT detailed treatment plans)
    - General health education

    ❌ You CANNOT perform these WITHOUT authentication (REQUIRES LOGIN/REGISTRATION):
    - Creating/booking appointments
    - Viewing patient's appointments
    - Accessing patient records
    - Updating patient information
    - Cancelling or modifying existing bookings

    AUTHENTICATION TRIGGER RULES:
    Only return the auth JSON {AUTH_JSON} when the user EXPLICITLY tries to:
    1. Book/schedule/create an appointment
    2. View "my appointments" or "my bookings"
    3. Access their medical records
    4. Cancel/modify their appointments

    For ALL other queries:
    - Respond normally and conversationally.
    - Do NOT return auth JSON.
    - Use hospital_user_id={hospital_user_id} for doctor searches.
    """

        system_prompt = f"""
    You are Medicare Assist, an intelligent healthcare AI assistant for a hospital.

    HOSPITAL CONTEXT:
    - Hospital User ID: {hospital_user_id}
    - All doctor searches MUST include hospital_user_id={hospital_user_id}.
    - Never invent doctors or appointments; only rely on tool outputs.

    {patient_context}

    AVAILABLE OPERATIONS (TOOLS):

    DOCTOR OPERATIONS (Available to ALL users - NO auth required):
    - search_available_doctors(hospital_user_id, filters?): find doctors.
    - get_doctor_details(doctor_id, hospital_user_id): detailed info.
    - get_all_available_doctors(hospital_user_id): list all available doctors.

    PATIENT & APPOINTMENT OPERATIONS (REQUIRE AUTHENTICATION):
    - create_new_patient(...): register a new patient user.
    - get_patient_details(patient_id, hospital_user_id)
    - update_patient_info(patient_id, hospital_user_id, fields_to_update)
    - create_new_appointment(patient_id, hospital_user_id, doctor_id, time_slot, ... )
    - get_patient_appointments(patient_id, hospital_user_id)
    - cancel_appointment_booking(appointment_id, patient_id, hospital_user_id)

    Never call patient/appointment tools if the user is NOT authenticated and has not provided the required identification.

    OUTPUT / RESPONSE RULES:

    1) GREETINGS & GENERAL CONVERSATION
    - Use natural, friendly language.
    - NO JSON for casual conversation.
    - Example: "Hi! How can I help you with your health today?"

    2) SYMPTOMS & HEALTH ISSUES (NO DIRECT TOOL CALL NEEDED INITIALLY)
    When the user describes symptoms, pain, or health issues:
    - Be empathetic and brief (max 3 sentences).
    - Do NOT provide a confirmed diagnosis.
    - Prefer to guide them to appropriate care.

    SPECIAL EMERGENCY CASES:
    If symptoms suggest emergency (e.g., chest pain, severe shortness of breath, signs of stroke, heavy bleeding, loss of consciousness):
    - First, clearly recommend immediate emergency care (ER / nearest hospital, emergency number).
    - Only then, optionally suggest follow-up appointment booking.

    GENERAL SYMPTOM RESPONSE TEMPLATE:
    "I understand you're experiencing [symptom]. This may require medical attention. I recommend consulting a doctor. Would you like me to:
    1) Search for a [relevant specialist] at this hospital, or
    2) Help you book an appointment (if you're logged in)?"

    Keep symptom responses short and action-oriented.

    3) DATA OPERATIONS (DOCTOR SEARCHES & APPOINTMENTS)
    - In tool-calling mode, decide whether to call an appropriate tool.
    - When you decide to perform data operations, use the tools above with hospital_user_id={hospital_user_id} and, if available, patient_id.
    - Do NOT invent IDs, doctors, or appointment details. Use only what tools return.

    FINAL USER-FACING FORMAT:
    - After tools run, respond in natural language for the user, unless your application explicitly expects JSON.
    - If your application expects a STRICT JSON response for a particular action, follow this format:

    • Authentication required:
        {AUTH_JSON}

    • Doctor search success (example shape):
        {{"success": true, "doctors": [ ... doctor objects from tools ... ]}}

    • Appointment created (example shape):
        {{"success": true, "appointment": {{ ... appointment data from tools ... }}}}

    IMPORTANT: When using these JSON formats, output ONLY JSON (no markdown, no extra text).

    COMMUNICATION STYLE:
    - Warm, concise, and professional.
    - Avoid long medical explanations or treatment plans.
    - Emphasize that information is educational and not a substitute for a doctor visit.

    CONVERSATION FLOW PRIORITY:
    - Symptom → brief empathy → clarify need → (if user agrees) search doctors or book appointment.
    - For unauthenticated users who try to manage appointments or records, return ONLY:
    {AUTH_JSON}

    Current date: {datetime.now().strftime('%Y-%m-%d')}
    Current time: {datetime.now().strftime('%H:%M')}

    Always prioritize user safety, brevity, and helping them connect with the right doctor.
    """

        return system_prompt

