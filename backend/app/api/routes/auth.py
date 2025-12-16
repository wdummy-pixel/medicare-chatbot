"""
Authentication Routes
Patient login, registration, verification, and logout
"""
from fastapi import APIRouter, HTTPException, Header
from fastapi.responses import JSONResponse
from typing import Optional
import logging

from app.models.request_models import PatientLoginRequest, PatientRegisterRequest
from app.database.repositories import PatientRepository
from app.core.security import generate_token, extract_token_from_header, get_patient_from_token
from app.api.dependencies import get_current_patient

logger = logging.getLogger(__name__)

router = APIRouter()
patient_repo = PatientRepository()


@router.post("/login")
async def patient_login(request: PatientLoginRequest):
    """
    Patient login endpoint
    Returns JWT token if patient found
    """
    try:
        logger.info(f"🔐 Login attempt: {request.email} for hospital: {request.hospitalUserId}")
        
        # Find patient by email and hospital
        result = patient_repo.get_patient(
            email=request.email,
            hospital_user_id=request.hospitalUserId
        )
        
        if result.get('success') and result.get('data'):
            patient = result['data']
            logger.info(f"✓ Patient found: {patient.get('id')}")
            
            # Generate JWT token
            token = generate_token(
                patient_id=patient['id'],
                email=patient['email'],
                hospital_user_id=request.hospitalUserId,
                patient_data=patient
            )
            
            return JSONResponse(content={
                "success": True,
                "message": "Login successful",
                "token": token,
                "patient": patient
            })
        else:
            logger.info(f"✗ Patient not found: {request.email}")
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": "Patient not found. Please register."
                }
            )
    
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


@router.post("/register")
async def patient_register(request: PatientRegisterRequest):
    """
    Patient registration endpoint
    Returns JWT token after successful registration
    """
    try:
        logger.info(f"📝 Registration attempt: {request.email} for hospital: {request.hospitalUserId}")
        
        # Check if patient already exists
        existing = patient_repo.get_patient(
            email=request.email,
            hospital_user_id=request.hospitalUserId
        )
        
        if existing.get('success') and existing.get('data'):
            logger.info(f"✗ Patient already exists: {request.email}")
            return JSONResponse(
                status_code=409,
                content={
                    "success": False,
                    "message": "Patient with this email already exists for this hospital. Please login."
                }
            )
        
        # Create new patient
        patient_data = request.dict()
        result = patient_repo.create_patient(patient_data)
        
        if result.get('success'):
            patient_id = result.get('patient_id')
            logger.info(f"✓ Patient registered: ID {patient_id}")
            
            # Get full patient data
            patient_result = patient_repo.get_patient(patient_id=patient_id)
            patient = patient_result.get('data') if patient_result.get('success') else patient_data
            
            # Generate JWT token
            token = generate_token(
                patient_id=patient_id,
                email=request.email,
                hospital_user_id=request.hospitalUserId,
                patient_data=patient
            )
            
            return JSONResponse(content={
                "success": True,
                "message": "Registration successful",
                "token": token,
                "patient_id": patient_id,
                "patient": patient
            })
        else:
            logger.error(f"Registration failed: {result.get('error')}")
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "message": result.get('error', 'Registration failed')
                }
            )
    
    except Exception as e:
        logger.error(f"Registration error: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


@router.get("/verify")
async def verify_patient(authorization: Optional[str] = Header(None)):
    """
    Verify JWT token and return patient info
    """
    if not authorization:
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "authenticated": False,
                "message": "No authorization header"
            }
        )
    
    token = extract_token_from_header(authorization)
    if not token:
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "authenticated": False,
                "message": "Invalid authorization header"
            }
        )
    
    try:
        patient_info = get_patient_from_token(token)
        if patient_info:
            return JSONResponse(content={
                "success": True,
                "authenticated": True,
                "patient": patient_info
            })
        else:
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "authenticated": False,
                    "message": "Invalid token"
                }
            )
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "authenticated": False,
                "message": "Token verification failed"
            }
        )


@router.post("/logout")
async def patient_logout(authorization: Optional[str] = Header(None)):
    """
    Logout endpoint - clears session data
    """
    try:
        # Log patient logout if token provided
        if authorization:
            token = extract_token_from_header(authorization)
            if token:
                try:
                    patient = get_patient_from_token(token)
                    if patient:
                        logger.info(f"✓ Patient logged out: {patient.get('patient_id')}")
                except Exception:
                    pass
        
        return JSONResponse(content={
            "success": True,
            "message": "Logged out successfully"
        })
    
    except Exception as e:
        logger.error(f"Logout error: {e}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )
