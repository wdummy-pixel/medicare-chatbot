"""
Appointment Repository
Handles all appointment-related database operations
"""
from typing import Dict, List, Optional
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)


class AppointmentRepository:
    """Repository for appointments table"""
    
    def create_appointment(
        self,
        hospital_user_id: int,
        patient_id: int,
        doctor_id: int,
        appointment_date: str,
        appointment_time: str,
        consultation_type: str = 'In-Person',
        reason: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Dict:
        """Create new appointment (via chatbot)"""
        query = """
            INSERT INTO appointments 
            (hospital_user_id, patient_id, doctor_id, appointment_date, 
             appointment_time, consultation_type, reason, notes, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'scheduled')
        """
        
        result = execute_query(query, (
            hospital_user_id, patient_id, doctor_id, appointment_date,
            appointment_time, consultation_type, reason, notes
        ))
        
        if result.get('success'):
            result['appointment_id'] = result.get('last_id')
        return result
    
    def get_appointment_by_id(self, appointment_id: int) -> Optional[Dict]:
        """Get appointment details with doctor and patient info"""
        query = """
            SELECT 
                a.*,
                d.name as doctor_name,
                d.specialization as doctor_specialization,
                d.contact_number as doctor_phone,
                d.email as doctor_email,
                CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                p.email as patient_email,
                p.phone as patient_phone
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN patients p ON a.patient_id = p.id
            WHERE a.id = %s
        """
        
        result = execute_query(query, (appointment_id,))
        if result.get('success') and result.get('data'):
            return result['data'][0]
        return None
    
    def get_patient_appointments(
        self,
        patient_id: int,
        hospital_user_id: int = None,
        status: Optional[str] = None
    ) -> List[Dict]:
        """Get all appointments for a patient"""
        conditions = ["a.patient_id = %s"]
        params = [patient_id]
        
        if hospital_user_id:
            conditions.append("a.hospital_user_id = %s")
            params.append(hospital_user_id)
        
        if status:
            conditions.append("a.status = %s")
            params.append(status)
        
        where_clause = " AND ".join(conditions)
        
        query = f"""
            SELECT 
                a.id,
                a.appointment_date as date,
                a.appointment_time as time,
                a.consultation_type as type,
                a.status,
                a.reason,
                a.notes,
                d.name as doctorName,
                d.specialization,
                d.contact_number as doctor_phone,
                CONCAT(p.first_name, ' ', p.last_name) as patientName
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN patients p ON a.patient_id = p.id
            WHERE {where_clause}
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
        """
        
        result = execute_query(query, tuple(params))
        return result.get('data', [])
    
    def update_appointment(self, appointment_id: int, update_data: dict) -> Dict:
        """Update appointment information"""
        if not update_data:
            return {"success": False, "error": "No data provided for update"}
        
        set_clauses = []
        params = []
        
        for field, value in update_data.items():
            set_clauses.append(f"{field} = %s")
            params.append(value)
        
        params.append(appointment_id)
        
        query = f"""
            UPDATE appointments
            SET {', '.join(set_clauses)}
            WHERE id = %s
        """
        
        return execute_query(query, tuple(params))
    
    def cancel_appointment(self, appointment_id: int) -> Dict:
        """Cancel appointment"""
        query = "UPDATE appointments SET status = 'cancelled' WHERE id = %s"
        return execute_query(query, (appointment_id,))
