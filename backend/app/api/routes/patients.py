"""
Patient Routes
Patient management endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict
import logging

from app.database.repositories import PatientRepository
from app.api.dependencies import require_authentication

logger = logging.getLogger(__name__)

router = APIRouter()
patient_repo = PatientRepository()


@router.get("/me")
async def get_current_patient_info(patient: Dict = Depends(require_authentication)):
    """Get current authenticated patient information"""
    try:
        result = patient_repo.get_patient(patient_id=patient['patient_id'])
        
        if result.get('success') and result.get('data'):
            return {
                "success": True,
                "patient": result['data']
            }
        else:
            raise HTTPException(status_code=404, detail="Patient not found")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/me")
async def update_current_patient(
    update_data: dict,
    patient: Dict = Depends(require_authentication)
):
    """Update current authenticated patient information"""
    try:
        result = patient_repo.update_patient(
            patient_id=patient['patient_id'],
            update_data=update_data
        )
        
        if result.get('success'):
            return {
                "success": True,
                "message": "Patient updated successfully"
            }
        else:
            raise HTTPException(status_code=400, detail=result.get('error', 'Update failed'))
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))
