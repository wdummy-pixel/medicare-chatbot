"""
Patient Tools
MCP tools for patient registration and management
"""
import logging
import json
from typing import Optional
from pydantic import Field
from app.mcp.server import mcp
from app.database.repositories import PatientRepository

logger = logging.getLogger(__name__)
patient_repo = PatientRepository()


@mcp.tool()
def create_new_patient(
    hospital_user_id: int = Field(description="Hospital user ID"),
    first_name: str = Field(description="Patient's first name"),
    last_name: str = Field(description="Patient's last name"),
    email: str = Field(description="Patient's email address"),
    phone: str = Field(description="Patient's phone number"),
    date_of_birth: str = Field(description="Date of birth (YYYY-MM-DD)"),
    gender: str = Field(description="Gender: Male, Female, or Other"),
    address: Optional[str] = Field(None, description="Patient's address"),
    blood_group: Optional[str] = Field(None, description="Blood group (e.g., A+, B-, O+)"),
    medical_history: Optional[str] = Field(None, description="Medical history notes")
) -> str:
    """
    Create a new patient record in the system.
    Returns a JSON string with the created patient details including patient ID.
    
    IMPORTANT: Include hospital_user_id to associate patient with correct hospital.
    """
    logger.info(f"📝 create_new_patient: {first_name} {last_name} for hospital={hospital_user_id}")
    
    try:
        patient_data = {
            "hospital_user_id": hospital_user_id,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "date_of_birth": date_of_birth,
            "gender": gender,
            "address": address,
            "blood_group": blood_group,
            "medical_history": medical_history
        }
        
        result = patient_repo.create_patient(patient_data)
        
        if result.get('success'):
            return json.dumps({
                "success": True,
                "message": "Patient created successfully",
                "patient_id": result.get('patient_id'),
                "patient": patient_data
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": "Failed to create patient",
                "error": result.get('error')
            })
    
    except Exception as e:
        logger.error(f"Error creating patient: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_patient_details(
    patient_id: int = Field(description="Patient ID")
) -> str:
    """
    Retrieve detailed information about a specific patient by their ID.
    Returns a JSON string with complete patient details.
    """
    logger.info(f"👤 get_patient_details: patient_id={patient_id}")
    
    try:
        result = patient_repo.get_patient(patient_id=patient_id)
        
        if result.get('success') and result.get('data'):
            patient = result['data']
            return json.dumps({
                "success": True,
                "patient": patient
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": f"Patient with ID {patient_id} not found"
            })
    
    except Exception as e:
        logger.error(f"Error getting patient details: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def update_patient_info(
    patient_id: int = Field(description="Patient ID to update"),
    first_name: Optional[str] = Field(None, description="Patient's first name"),
    last_name: Optional[str] = Field(None, description="Patient's last name"),
    email: Optional[str] = Field(None, description="Patient's email address"),
    phone: Optional[str] = Field(None, description="Patient's phone number"),
    date_of_birth: Optional[str] = Field(None, description="Date of birth (YYYY-MM-DD)"),
    gender: Optional[str] = Field(None, description="Gender: Male, Female, or Other"),
    address: Optional[str] = Field(None, description="Patient's address"),
    blood_group: Optional[str] = Field(None, description="Blood group"),
    medical_history: Optional[str] = Field(None, description="Medical history notes")
) -> str:
    """
    Update an existing patient's information.
    Only provided fields will be updated; others remain unchanged.
    Returns a JSON string with the updated patient details.
    """
    logger.info(f"✏️ update_patient_info: patient_id={patient_id}")
    
    try:
        # Build update data dictionary with only provided fields
        update_data = {}
        if first_name is not None:
            update_data["first_name"] = first_name
        if last_name is not None:
            update_data["last_name"] = last_name
        if email is not None:
            update_data["email"] = email
        if phone is not None:
            update_data["phone"] = phone
        if date_of_birth is not None:
            update_data["date_of_birth"] = date_of_birth
        if gender is not None:
            update_data["gender"] = gender
        if address is not None:
            update_data["address"] = address
        if blood_group is not None:
            update_data["blood_group"] = blood_group
        if medical_history is not None:
            update_data["medical_history"] = medical_history
        
        if not update_data:
            return json.dumps({
                "success": False,
                "message": "No fields provided for update"
            })
        
        result = patient_repo.update_patient(patient_id, update_data)
        
        if result.get('success'):
            return json.dumps({
                "success": True,
                "message": "Patient updated successfully",
                "patient_id": patient_id,
                "updated_fields": list(update_data.keys())
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": "Failed to update patient",
                "error": result.get('error')
            })
    
    except Exception as e:
        logger.error(f"Error updating patient: {e}")
        return json.dumps({"success": False, "error": str(e)})
