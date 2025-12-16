"""
JWT Authentication & Security Utilities
"""

import os
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings

# Security scheme for Bearer token
security = HTTPBearer()


class AuthenticationError(Exception):
    """Custom exception for authentication errors"""
    pass


def generate_token(patient_id: int, email: str, hospital_user_id: int, patient_data: Dict) -> str:
    """
    Generate JWT token for authenticated patient
    
    Args:
        patient_id: Patient's database ID
        email: Patient's email
        hospital_user_id: Hospital this patient belongs to
        patient_data: Additional patient information
        
    Returns:
        JWT token string
    """
    payload = {
        "patient_id": patient_id,
        "email": email,
        "hospital_user_id": hospital_user_id,
        "first_name": patient_data.get("first_name", ""),
        "last_name": patient_data.get("last_name", ""),
        "phone": patient_data.get("phone", ""),
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    }
    
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def verify_token(token: str) -> Dict:
    """
    Verify and decode JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload
        
    Raises:
        AuthenticationError: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.InvalidTokenError:
        raise AuthenticationError("Invalid token")


def extract_token_from_header(authorization: str) -> Optional[str]:
    """
    Extract JWT token from Authorization header
    
    Args:
        authorization: Authorization header value (e.g., "Bearer <token>")
        
    Returns:
        Token string or None
    """
    if not authorization:
        return None
    
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    
    return parts[1]


def get_patient_from_token(token: str) -> Optional[Dict]:
    """
    Extract patient information from token
    
    Args:
        token: JWT token string
        
    Returns:
        Dictionary with patient information
    """
    try:
        payload = verify_token(token)
        return {
            "patient_id": payload.get("patient_id"),
            "email": payload.get("email"),
            "hospital_user_id": payload.get("hospital_user_id"),
            "first_name": payload.get("first_name", ""),
            "last_name": payload.get("last_name", ""),
            "phone": payload.get("phone", ""),
        }
    except AuthenticationError:
        return None


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    FastAPI dependency to get current authenticated user from JWT token
    
    Args:
        credentials: HTTP Bearer credentials from request header
        
    Returns:
        Dictionary with user information
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        token = credentials.credentials
        
        # Verify and decode token
        payload = verify_token(token)
        
        # Return user info from token
        return {
            "id": payload.get("patient_id") or payload.get("id"),
            "patient_id": payload.get("patient_id"),
            "email": payload.get("email"),
            "hospital_user_id": payload.get("hospital_user_id"),
            "first_name": payload.get("first_name", ""),
            "last_name": payload.get("last_name", ""),
            "phone": payload.get("phone", ""),
            "role": payload.get("role", "patient")  # Default role
        }
        
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_optional_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[Dict]:
    """
    FastAPI dependency to optionally get current user (doesn't require authentication)
    
    Args:
        credentials: Optional HTTP Bearer credentials
        
    Returns:
        Dictionary with user information or None
    """
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None
