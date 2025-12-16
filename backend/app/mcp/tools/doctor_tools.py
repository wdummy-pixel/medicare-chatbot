"""
Doctor Tools
MCP tools for doctor search and information retrieval
"""
import logging
import json
from typing import Optional
from pydantic import Field
from app.mcp.server import mcp
from app.database.repositories import DoctorRepository

logger = logging.getLogger(__name__)
doctor_repo = DoctorRepository()


@mcp.tool()
def search_available_doctors(
    hospital_user_id: int = Field(description="Hospital user ID for multi-tenancy"),
    specialization: Optional[str] = Field(None, description="Doctor specialization (e.g., Cardiologist, Orthopedic)"),
    consultation_type: Optional[str] = Field(None, description="Type: In-Person, Online, or Both")
) -> str:
    """
    Search for available doctors based on criteria.
    Returns a JSON string with list of doctors.
    
    IMPORTANT: Always include hospital_user_id to filter doctors for the correct hospital.
    """
    logger.info(f"🔍 search_available_doctors: hospital={hospital_user_id}, specialization={specialization}, type={consultation_type}")
    
    try:
        # Use the repository to fetch actual doctor data from database
        doctors = doctor_repo.search_doctors(
            hospital_user_id=hospital_user_id,
            specialization=specialization,
            consultation_type=consultation_type,
            limit=10
        )
        
        if doctors:
            logger.info(f"✓ Found {len(doctors)} doctors")
            
            # Return doctors with ALL fields from database
            return json.dumps({
                "success": True,
                "count": len(doctors),
                "doctors": doctors,
                "message": f"Found {len(doctors)} doctor(s)"
            }, indent=2, default=str)  # default=str handles datetime serialization
        else:
            logger.info("✗ No doctors found")
            return json.dumps({
                "success": False,
                "message": "No doctors found matching your criteria"
            })
    
    except Exception as e:
        logger.error(f"Error searching doctors: {e}", exc_info=True)
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_doctor_details(
    doctor_id: int = Field(description="Doctor ID"),
    hospital_user_id: int = Field(description="Hospital user ID for validation")
) -> str:
    """
    Get detailed information about a specific doctor.
    Returns a JSON string with doctor details.
    
    IMPORTANT: Include hospital_user_id to ensure doctor belongs to correct hospital.
    """
    logger.info(f"👨‍⚕️ get_doctor_details: doctor_id={doctor_id}, hospital={hospital_user_id}")
    
    try:
        # Use the repository to fetch doctor from database
        doctor = doctor_repo.get_doctor_by_id(doctor_id, hospital_user_id)
        
        if doctor:
            logger.info(f"✓ Found doctor: {doctor.get('name')}")
            
            # Return doctor with ALL fields from database
            return json.dumps({
                "success": True,
                "doctor": doctor
            }, indent=2, default=str)
        else:
            logger.info(f"✗ Doctor not found: ID {doctor_id}")
            return json.dumps({
                "success": False,
                "message": f"Doctor with ID {doctor_id} not found"
            })
    
    except Exception as e:
        logger.error(f"Error getting doctor details: {e}", exc_info=True)
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_all_available_doctors(
    hospital_user_id: int = Field(description="Hospital user ID")
) -> str:
    """
    Get list of all available doctors for a hospital.
    Returns a JSON string with all doctors.
    
    IMPORTANT: Always include hospital_user_id to get correct hospital's doctors.
    """
    logger.info(f"📋 get_all_available_doctors: hospital={hospital_user_id}")
    
    try:
        # Use the repository to fetch all doctors from database
        doctors = doctor_repo.get_all_doctors(hospital_user_id)
        
        if doctors:
            logger.info(f"✓ Found {len(doctors)} doctors")
            
            # Return doctors with ALL fields from database
            return json.dumps({
                "success": True,
                "count": len(doctors),
                "doctors": doctors
            }, indent=2, default=str)
        else:
            logger.info("✗ No doctors available")
            return json.dumps({
                "success": False,
                "message": "No doctors available for this hospital"
            })
    
    except Exception as e:
        logger.error(f"Error getting all doctors: {e}", exc_info=True)
        return json.dumps({"success": False, "error": str(e)})
