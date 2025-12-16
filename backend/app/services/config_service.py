"""
Config Service - With TTL Cache
"""
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta
from app.database.repositories import ChatbotConfigRepository

logger = logging.getLogger(__name__)

class ConfigService:
    """Service for managing chatbot configurations"""
    
    # Cache with timestamps
    _config_cache: Dict[int, Dict] = {}
    _cache_timestamps: Dict[int, datetime] = {}
    _cache_ttl_seconds = 300  # 5 minutes cache

    @classmethod
    def get_chatbot_config(cls, hospital_user_id: int) -> Dict:
        """
        Get chatbot configuration for a hospital
        Returns cached config if fresh, otherwise fetches from DB
        """
        # Check if cache exists and is still fresh
        if hospital_user_id in cls._config_cache:
            cache_time = cls._cache_timestamps.get(hospital_user_id)
            if cache_time and (datetime.now() - cache_time).total_seconds() < cls._cache_ttl_seconds:
                logger.info(f"✓ Retrieved config from cache for hospital {hospital_user_id}")
                return cls._config_cache[hospital_user_id]
            else:
                logger.info(f"⏰ Cache expired for hospital {hospital_user_id}, fetching fresh data")

        try:
            # Get config from database
            repo = ChatbotConfigRepository()
            config = repo.get_config_by_hospital(hospital_user_id)
            
            if config:
                # Cache the config with timestamp
                cls._config_cache[hospital_user_id] = config
                cls._cache_timestamps[hospital_user_id] = datetime.now()
                # logger.info(f"✓ Retrieved and cached config from DB for hospital {hospital_user_id}")
                return config
            
            # Create and return default config if not found
            logger.info(f"⚠️ No config found, creating default for hospital {hospital_user_id}")
            default_config = repo.create_default_config(hospital_user_id)
            
            if default_config:
                cls._config_cache[hospital_user_id] = default_config
                cls._cache_timestamps[hospital_user_id] = datetime.now()
                return default_config
            
            # Fallback default
            fallback_config = {
                'user_id': hospital_user_id,
                'bot_name': 'HealthBot',
                'welcome_message': 'Hello! How can I help you today?',
                'primary_color': '#3B82F6',
                'bot_icon': None
            }
            
            logger.warning(f"⚠️ Using fallback config for hospital {hospital_user_id}")
            return fallback_config
            
        except Exception as e:
            logger.error(f"Error getting chatbot config: {e}")
            return {
                'user_id': hospital_user_id,
                'bot_name': 'HealthBot',
                'welcome_message': 'Hello! How can I help you today?',
                'primary_color': '#3B82F6',
                'bot_icon': None
            }

    @classmethod
    def update_chatbot_config(cls, hospital_user_id: int, config_data: Dict) -> Dict:
        """
        Update chatbot configuration and invalidate cache
        """
        try:
            repo = ChatbotConfigRepository()
            result = repo.update_config(hospital_user_id, config_data)
            
            if result.get('success'):
                # ✅ Invalidate cache after update
                cls.clear_cache(hospital_user_id)
                logger.info(f"✅ Config updated and cache cleared for hospital {hospital_user_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error updating chatbot config: {e}")
            return {"success": False, "error": str(e)}

    @classmethod
    def clear_cache(cls, hospital_user_id: Optional[int] = None):
        """Clear configuration cache"""
        if hospital_user_id:
            cls._config_cache.pop(hospital_user_id, None)
            cls._cache_timestamps.pop(hospital_user_id, None)
            logger.info(f"🗑️ Cleared config cache for hospital {hospital_user_id}")
        else:
            cls._config_cache.clear()
            cls._cache_timestamps.clear()
            logger.info("🗑️ Cleared all config cache")
