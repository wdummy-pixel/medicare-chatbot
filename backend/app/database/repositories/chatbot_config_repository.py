"""
Chatbot Config Repository
Handles chatbot_configs table operations
"""
from typing import Dict, Optional
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)

class ChatbotConfigRepository:
    """Repository for chatbot_configs table"""

    def get_config(self, user_id: int) -> Optional[Dict]:
        """Get chatbot configuration for a hospital user"""
        query = "SELECT * FROM chatbot_configs WHERE user_id = %s"
        result = execute_query(query, (user_id,))
        
        if result.get('success') and result.get('data'):
            return result['data'][0]
        return None

    # ✅ ADD: Method that config_service expects
    def get_config_by_hospital(self, hospital_user_id: int) -> Optional[Dict]:
        """Get chatbot configuration by hospital_user_id (alias)"""
        return self.get_config(hospital_user_id)

    def get_config_or_default(self, user_id: int) -> Dict:
        """Get config or return default values"""
        config = self.get_config(user_id)
        
        if config:
            return config
        
        # Return default config
        return {
            'bot_name': 'HealthBot',
            'welcome_message': 'Hello! How can I help you today?',
            'primary_color': '#3B82F6',
            'bot_icon': None
        }

    def create_default_config(self, user_id: int) -> Optional[Dict]:
        """Create default chatbot configuration and return it"""
        try:
            # Check if config already exists
            existing = self.get_config(user_id)
            if existing:
                return existing

            # Insert default config
            query = """
                INSERT INTO chatbot_configs 
                (user_id, bot_name, welcome_message, primary_color)
                VALUES (%s, %s, %s, %s)
            """
            params = (
                user_id,
                'HealthBot',
                'Hello! How can I help you today?',
                '#3B82F6'
            )
            
            result = execute_query(query, params)
            
            if result.get('success'):
                # Fetch and return the created config
                return self.get_config(user_id)
            
            return None
            
        except Exception as e:
            logger.error(f"Error creating default config: {e}")
            return None

    def update_config(self, user_id: int, config_data: Dict) -> Dict:
        """Update chatbot configuration"""
        set_clauses = []
        params = []
        
        for field, value in config_data.items():
            if field in ['bot_name', 'welcome_message', 'primary_color', 'bot_icon']:
                set_clauses.append(f"{field} = %s")
                params.append(value)
        
        if not set_clauses:
            return {"success": False, "error": "No valid fields to update"}
        
        params.append(user_id)
        
        query = f"""
            UPDATE chatbot_configs
            SET {', '.join(set_clauses)}
            WHERE user_id = %s
        """
        
        return execute_query(query, tuple(params))
