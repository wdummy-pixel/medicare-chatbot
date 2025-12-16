"""
Session Models
Data classes for session management
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Any, Dict


@dataclass
class SessionData:
    """Enhanced session data with JWT authentication"""
    session_id: str
    hospital_user_id: int
    agent: Optional[Any] = None
    history: List[Any] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    message_count: int = 0
    patient_id: Optional[int] = None
    patient_data: Optional[Dict] = None
    jwt_token: Optional[str] = None
    conversation_id: Optional[int] = None
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = datetime.now()
        self.message_count += 1
    
    def set_patient(self, patient_id: int, patient_data: Dict, token: str):
        """Associate patient with session"""
        self.patient_id = patient_id
        self.patient_data = patient_data
        self.jwt_token = token
    
    def clear_patient(self):
        """Clear patient association"""
        self.patient_id = None
        self.patient_data = None
        self.jwt_token = None
    
    def is_authenticated(self) -> bool:
        """Check if session is authenticated"""
        return self.patient_id is not None and self.jwt_token is not None
