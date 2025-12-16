"""
Token Usage Callback Handler
Captures token usage from LangChain agent invocations
"""

from typing import Any, Dict, List, Optional
from langchain_core.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class TokenUsageCallback(BaseCallbackHandler):
    """Callback to track token usage during LangChain execution"""
    
    def __init__(self, conversation_id: int, hospital_user_id: int, session_id: str):
        super().__init__()
        self.conversation_id = conversation_id
        self.hospital_user_id = hospital_user_id
        self.session_id = session_id
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.total_tokens = 0
        self.model_name = None
        self.invocation_count = 0
    
    def on_llm_start(
        self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any
    ) -> None:
        """Called when LLM starts running"""
        self.invocation_count += 1
        logger.debug(f"LLM invocation #{self.invocation_count} started")
    
    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        """Called when LLM ends running - capture token usage"""
        try:
            # Extract token usage from LLM response
            if response.llm_output and 'token_usage' in response.llm_output:
                usage = response.llm_output['token_usage']
                self.prompt_tokens += usage.get('prompt_tokens', 0)
                self.completion_tokens += usage.get('completion_tokens', 0)
                self.total_tokens += usage.get('total_tokens', 0)
                
                # Extract model name if available
                if not self.model_name and 'model_name' in response.llm_output:
                    self.model_name = response.llm_output['model_name']
                
                logger.info(
                    f"Token usage captured: "
                    f"prompt={self.prompt_tokens}, "
                    f"completion={self.completion_tokens}, "
                    f"total={self.total_tokens}"
                )
        
        except Exception as e:
            logger.error(f"Error extracting token usage: {e}")
    
    def get_usage_summary(self) -> Dict[str, Any]:
        """Get the accumulated token usage with cost calculation"""
        
        # ✅ Use configured pricing from environment variables
        # Prices are per 1K tokens
        cost_per_1k_prompt = settings.AZURE_OPENAI_PROMPT_TOKEN_PRICE
        cost_per_1k_completion = settings.AZURE_OPENAI_COMPLETION_TOKEN_PRICE
        
        # Calculate total cost
        estimated_cost = (
            (self.prompt_tokens / 1000 * cost_per_1k_prompt) +
            (self.completion_tokens / 1000 * cost_per_1k_completion)
        )
        
        # Use model name from config if not detected from API
        model_name = self.model_name or settings.AZURE_OPENAI_MODEL_NAME
        
        logger.debug(
            f"💰 Cost calculation: "
            f"{self.prompt_tokens} prompt tokens @ ${cost_per_1k_prompt}/1K + "
            f"{self.completion_tokens} completion tokens @ ${cost_per_1k_completion}/1K = "
            f"${estimated_cost:.6f}"
        )
        
        return {
            'conversation_id': self.conversation_id,
            'hospital_user_id': self.hospital_user_id,
            'session_id': self.session_id,
            'prompt_tokens': self.prompt_tokens,
            'completion_tokens': self.completion_tokens,
            'total_tokens': self.total_tokens,
            'model_name': model_name,
            'cost_usd': round(estimated_cost, 6),
            'invocation_count': self.invocation_count
        }
