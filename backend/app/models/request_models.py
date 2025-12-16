"""
Request Models
Pydantic models for API request validation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date


class ChatRequest(BaseModel):
    """Chat message request"""
    text: str = Field(..., min_length=1, max_length=5000, description="User message")
    sessionId: str = Field(..., min_length=1, max_length=100, description="Session identifier")
    hospitalUserId: Optional[int] = Field(None, description="Hospital user ID from widget config")
    
    @field_validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()


class PatientLoginRequest(BaseModel):
    """Patient login request"""
    email: str = Field(..., description="Patient email address")
    hospitalUserId: int = Field(..., description="Hospital user ID")


class PatientRegisterRequest(BaseModel):
    """Patient registration request"""
    hospitalUserId: int = Field(..., description="Hospital user ID")
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., description="Email address")
    phone: str = Field(..., description="Phone number")
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    gender: str = Field(..., description="Gender: Male, Female, or Other")
    address: Optional[str] = Field(None, description="Address")
    blood_group: Optional[str] = Field(None, description="Blood group")
    medical_history: Optional[str] = Field(None, description="Medical history")


class AppointmentCreateRequest(BaseModel):
    """Create appointment request"""
    hospitalUserId: int = Field(..., description="Hospital user ID")
    patientId: int = Field(..., description="Patient ID")
    doctorId: int = Field(..., description="Doctor ID")
    appointmentDate: str = Field(..., description="Appointment date (YYYY-MM-DD)")
    appointmentTime: str = Field(..., description="Appointment time (HH:MM)")
    consultationType: str = Field(default="In-Person", description="Type: In-Person, Video, Phone")
    reason: Optional[str] = Field(None, description="Reason for appointment")
    notes: Optional[str] = Field(None, description="Additional notes")


class ChatbotConfigRequest(BaseModel):
    """Chatbot configuration request"""
    userId: int = Field(..., description="Hospital user ID")
