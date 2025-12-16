"""
Patient Repository
Handles all patient-related database operations
"""
from typing import Dict, Optional
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)


class PatientRepository:
    """Repository for patients table"""
    
    def create_patient(self, patient_data: dict) -> Dict:
        """Create new patient record"""
        query = """
            INSERT INTO patients 
            (hospital_user_id, first_name, last_name, email, phone, 
             date_of_birth, gender, address, blood_group, medical_history)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        params = (
            patient_data.get('hospital_user_id'),
            patient_data.get('first_name'),
            patient_data.get('last_name'),
            patient_data.get('email'),
            patient_data.get('phone'),
            patient_data.get('date_of_birth'),
            patient_data.get('gender'),
            patient_data.get('address', ''),
            patient_data.get('blood_group', ''),
            patient_data.get('medical_history', '')
        )
        
        result = execute_query(query, params)
        if result.get('success'):
            result['patient_id'] = result.get('last_id')
        return result
    
    def get_patient(self, patient_id: int = None, email: str = None, 
                   hospital_user_id: int = None) -> Dict:
        """Get patient by ID or email"""
        if patient_id:
            query = "SELECT * FROM patients WHERE id = %s"
            params = (patient_id,)
        elif email:
            if hospital_user_id:
                query = "SELECT * FROM patients WHERE email = %s AND hospital_user_id = %s"
                params = (email, hospital_user_id)
            else:
                query = "SELECT * FROM patients WHERE email = %s"
                params = (email,)
        else:
            return {"success": False, "error": "Either patient_id or email required"}
        
        result = execute_query(query, params)
        if result.get('success') and result.get('data'):
            result['data'] = result['data'][0] if result['data'] else None
        return result
    
    def update_patient(self, patient_id: int, update_data: dict) -> Dict:
        """Update patient information"""
        if not update_data:
            return {"success": False, "error": "No data provided for update"}
        
        set_clauses = []
        params = []
        
        for field, value in update_data.items():
            set_clauses.append(f"{field} = %s")
            params.append(value)
        
        params.append(patient_id)
        
        query = f"""
            UPDATE patients
            SET {', '.join(set_clauses)}
            WHERE id = %s
        """
        
        return execute_query(query, tuple(params))
    
    def get_patients_by_hospital(self, hospital_user_id: int, limit: int = 100) -> Dict:
        """Get all patients for a hospital"""
        query = """
            SELECT * FROM patients 
            WHERE hospital_user_id = %s
            ORDER BY created_at DESC
            LIMIT %s
        """
        return execute_query(query, (hospital_user_id, limit))
