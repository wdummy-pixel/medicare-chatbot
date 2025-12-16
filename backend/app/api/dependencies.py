"""
FastAPI Dependencies
Reusable dependencies for authentication and authorization
"""
from typing import Optional, Dict
from fastapi import Header, HTTPException, Depends
from app.core.security import extract_token_from_header, get_patient_from_token, AuthenticationError
import logging

logger = logging.getLogger(__name__)


async def get_current_patient(authorization: Optional[str] = Header(None)) -> Optional[Dict]:
    """
    Dependency to extract current patient from JWT token
    Returns None if no valid token (allows optional authentication)
    
    Usage:
        @app.get("/endpoint")
        async def endpoint(patient: Optional[Dict] = Depends(get_current_patient)):
            if patient:
                # User is authenticated
            else:
                # User is guest
    """
    if not authorization:
        return None
    
    token = extract_token_from_header(authorization)
    if not token:
        return None
    
    try:
        patient_info = get_patient_from_token(token)
        return patient_info
    except AuthenticationError as e:
        logger.warning(f"Token verification failed: {e}")
        return None


async def require_authentication(authorization: str = Header(...)) -> Dict:
    """
    Dependency that requires authentication
    Raises 401 if not authenticated
    
    Usage:
        @app.get("/protected")
        async def protected_endpoint(patient: Dict = Depends(require_authentication)):
            # patient is guaranteed to be authenticated
    """
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Authorization header missing or invalid")
    
    try:
        patient_info = get_patient_from_token(token)
        if not patient_info:
            raise HTTPException(status_code=401, detail="Invalid token")
        return patient_info
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
