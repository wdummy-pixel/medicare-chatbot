"""
Doctor Routes
Doctor search and information endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from app.database.repositories import DoctorRepository

logger = logging.getLogger(__name__)

router = APIRouter()
doctor_repo = DoctorRepository()


@router.get("/search")
async def search_doctors(
    hospital_user_id: int = Query(..., description="Hospital user ID"),
    specialization: Optional[str] = Query(None, description="Specialization"),
    consultation_type: Optional[str] = Query(None, description="Consultation type"),
    limit: int = Query(10, le=50, description="Result limit")
):
    """Search doctors for a specific hospital"""
    try:
        doctors = doctor_repo.search_doctors(
            hospital_user_id=hospital_user_id,
            specialization=specialization,
            consultation_type=consultation_type,
            limit=limit
        )
        
        return {
            "success": True,
            "count": len(doctors),
            "doctors": doctors
        }
    
    except Exception as e:
        logger.error(f"Error searching doctors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{doctor_id}")
async def get_doctor_details(
    doctor_id: int,
    hospital_user_id: int = Query(..., description="Hospital user ID")
):
    """Get specific doctor details"""
    try:
        doctor = doctor_repo.get_doctor_by_id(doctor_id, hospital_user_id)
        
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor not found")
        
        return {
            "success": True,
            "doctor": doctor
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching doctor: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def get_all_doctors(
    hospital_user_id: int = Query(..., description="Hospital user ID")
):
    """Get all doctors for a hospital"""
    try:
        doctors = doctor_repo.get_all_doctors(hospital_user_id)
        
        return {
            "success": True,
            "count": len(doctors),
            "doctors": doctors
        }
    
    except Exception as e:
        logger.error(f"Error fetching doctors: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    