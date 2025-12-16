"""
Doctor Repository
Handles all doctor-related database operations
"""
from typing import Dict, List, Optional
from app.database.connection import execute_query
import logging

logger = logging.getLogger(__name__)


class DoctorRepository:
    """Repository for doctors table - with multi-tenancy support"""
    
    def search_doctors(
        self, 
        hospital_user_id: int,
        specialization: Optional[str] = None,
        consultation_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """Search doctors belonging to specific hospital"""
        conditions = ["hospital_user_id = %s"]
        params = [hospital_user_id]
        
        if specialization:
            conditions.append("specialization LIKE %s")
            params.append(f"%{specialization}%")
        
        if consultation_type and consultation_type != 'Both':
            conditions.append("(consultation_type = %s OR consultation_type = 'Both')")
            params.append(consultation_type)
        
        where_clause = " AND ".join(conditions)
        
        query = f"""
            SELECT * FROM doctors 
            WHERE {where_clause}
            ORDER BY name
            LIMIT %s
        """
        params.append(limit)
        
        result = execute_query(query, tuple(params))
        return result.get('data', [])
    
    def get_doctor_by_id(self, doctor_id: int, hospital_user_id: int = None) -> Optional[Dict]:
        """Get doctor details - with optional hospital validation"""
        if hospital_user_id:
            query = "SELECT * FROM doctors WHERE id = %s AND hospital_user_id = %s"
            params = (doctor_id, hospital_user_id)
        else:
            query = "SELECT * FROM doctors WHERE id = %s"
            params = (doctor_id,)
        
        result = execute_query(query, params)
        if result.get('success') and result.get('data'):
            return result['data'][0]
        return None
    
    def get_all_doctors(self, hospital_user_id: int) -> List[Dict]:
        """Get all doctors for a hospital"""
        query = """
            SELECT * FROM doctors 
            WHERE hospital_user_id = %s
            ORDER BY name
        """
        result = execute_query(query, (hospital_user_id,))
        return result.get('data', [])
