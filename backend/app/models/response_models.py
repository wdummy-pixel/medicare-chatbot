"""
Response Models
Pydantic models for API response validation
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class BaseResponse(BaseModel):
    """Base response model"""
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class AuthResponse(BaseResponse):
    """Authentication response"""
    token: Optional[str] = None
    patient: Optional[Dict[str, Any]] = None


class ChatResponse(BaseResponse):
    """Chat response"""
    sessionId: str
    authenticated: bool
    message: Any  # Can be string or structured data


class PatientResponse(BaseResponse):
    """Patient response"""
    patient: Optional[Dict[str, Any]] = None


class AppointmentResponse(BaseResponse):
    """Appointment response"""
    appointment: Optional[Dict[str, Any]] = None
    appointments: Optional[List[Dict[str, Any]]] = None


class DoctorResponse(BaseResponse):
    """Doctor response"""
    doctor: Optional[Dict[str, Any]] = None
    doctors: Optional[List[Dict[str, Any]]] = None
    count: Optional[int] = None


class ConversationResponse(BaseResponse):
    """Conversation response"""
    conversation: Optional[Dict[str, Any]] = None
    conversations: Optional[List[Dict[str, Any]]] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str
    database: str
    sessions: Dict[str, int]
