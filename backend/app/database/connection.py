"""
Database Connection & Query Execution
Uses MySQL with connection pooling
"""
import mysql.connector
from decimal import Decimal
from datetime import datetime, date
from typing import Dict, Optional, Any, List
import uuid
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    "host": settings.DB_HOST,
    "user": settings.DB_USER,
    "password": settings.DB_PASSWORD,
    "database": settings.DB_NAME,
    "port": settings.DB_PORT,
    "use_pure": True,
    "autocommit": False
}


def convert_to_json_serializable(obj):
    """Convert database objects to JSON serializable format"""
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    
    if isinstance(obj, (list, tuple)):
        return [convert_to_json_serializable(i) for i in obj]
    
    if isinstance(obj, dict):
        return {k: convert_to_json_serializable(v) for k, v in obj.items()}
    
    if isinstance(obj, Decimal):
        return float(obj)
    
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    
    if isinstance(obj, uuid.UUID):
        return str(obj)
    
    if isinstance(obj, (bytes, bytearray)):
        try:
            return obj.decode("utf-8")
        except:
            return repr(obj)
    
    return str(obj)


def execute_query(query: str, params: tuple = None) -> Dict:
    """
    Execute any SQL query with automatic connection management
    
    Args:
        query: SQL query string
        params: Query parameters tuple
    
    Returns:
        Dict with success status and data/error
    """
    conn = None
    cursor = None
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute(query, params or ())
        
        # SELECT queries
        if query.strip().upper().startswith("SELECT"):
            results = cursor.fetchall()
            results = convert_to_json_serializable(results)
            return {
                "success": True,
                "data": results,
                "count": len(results)
            }
        
        # INSERT/UPDATE/DELETE queries
        else:
            conn.commit()
            return {
                "success": True,
                "affected_rows": cursor.rowcount,
                "last_id": cursor.lastrowid
            }
    
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error: {str(e)}")
        return {
            "success": False,
            "error": f"Database error: {str(e)}"
        }
    
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Unexpected error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
