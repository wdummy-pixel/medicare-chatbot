"""
Appointment Routes
Appointment management endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, Optional
import logging

from app.database.repositories import AppointmentRepository
from app.api.dependencies import require_authentication

logger = logging.getLogger(__name__)

router = APIRouter()
appointment_repo = AppointmentRepository()


@router.get("/my-appointments")
async def get_my_appointments(
    status: Optional[str] = Query(None, description="Filter by status"),
    patient: Dict = Depends(require_authentication)
):
    """Get all appointments for authenticated patient"""
    try:
        appointments = appointment_repo.get_patient_appointments(
            patient_id=patient['patient_id'],
            hospital_user_id=patient['hospital_user_id'],
            status=status
        )
        
        return {
            "success": True,
            "count": len(appointments),
            "appointments": appointments
        }
    
    except Exception as e:
        logger.error(f"Error fetching appointments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{appointment_id}")
async def get_appointment_details(
    appointment_id: int,
    patient: Dict = Depends(require_authentication)
):
    """Get specific appointment details"""
    try:
        appointment = appointment_repo.get_appointment_by_id(appointment_id)
        
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        # Verify patient owns this appointment
        if appointment['patient_id'] != patient['patient_id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        return {
            "success": True,
            "appointment": appointment
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching appointment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{appointment_id}/cancel")
async def cancel_appointment(
    appointment_id: int,
    patient: Dict = Depends(require_authentication)
):
    """Cancel an appointment"""
    try:
        # Verify appointment belongs to patient
        appointment = appointment_repo.get_appointment_by_id(appointment_id)
        
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        if appointment['patient_id'] != patient['patient_id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Cancel appointment
        result = appointment_repo.cancel_appointment(appointment_id)
        
        if result.get('success'):
            return {
                "success": True,
                "message": "Appointment cancelled successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to cancel appointment")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling appointment: {e}")
        raise HTTPException(status_code=500, detail=str(e))
