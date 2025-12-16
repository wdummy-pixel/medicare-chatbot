"""
Appointment Tools
MCP tools for appointment booking and management
"""
import logging
import json
from typing import Optional
from pydantic import Field
from app.mcp.server import mcp
from app.database.repositories import AppointmentRepository

logger = logging.getLogger(__name__)
appointment_repo = AppointmentRepository()


@mcp.tool()
def create_new_appointment(
    hospital_user_id: int = Field(description="Hospital user ID"),
    patient_id: int = Field(description="Patient ID"),
    doctor_id: int = Field(description="Doctor ID"),
    appointment_date: str = Field(description="Appointment date (YYYY-MM-DD)"),
    appointment_time: str = Field(description="Appointment time (HH:MM or HH:MM AM/PM)"),
    consultation_type: str = Field(description="Consultation type: In-Person, Video, or Phone"),
    reason: Optional[str] = Field(None, description="Reason for the appointment"),
    notes: Optional[str] = Field(None, description="Additional notes")
) -> str:
    """
    Create a new appointment for a patient with a doctor.
    Returns a JSON string with the created appointment details.
    
    IMPORTANT: Include hospital_user_id to ensure multi-tenancy.
    """
    logger.info(f"📅 create_new_appointment: patient={patient_id}, doctor={doctor_id}, date={appointment_date}, hospital={hospital_user_id}")
    
    try:
        result = appointment_repo.create_appointment(
            hospital_user_id=hospital_user_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            consultation_type=consultation_type,
            reason=reason,
            notes=notes
        )
        
        if result.get('success'):
            return json.dumps({
                "success": True,
                "message": "Appointment created successfully",
                "appointment_id": result.get('appointment_id'),
                "appointment": {
                    "appointment_id": result.get('appointment_id'),
                    "patient_id": patient_id,
                    "doctor_id": doctor_id,
                    "date": appointment_date,
                    "time": appointment_time,
                    "type": consultation_type,
                    "status": "scheduled",
                    "reason": reason
                }
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": "Failed to create appointment",
                "error": result.get('error')
            })
    
    except Exception as e:
        logger.error(f"Error creating appointment: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_appointment_details(
    appointment_id: int = Field(description="Appointment ID")
) -> str:
    """
    Retrieve detailed information about a specific appointment.
    Returns a JSON string with complete appointment details including doctor and patient info.
    """
    logger.info(f"📋 get_appointment_details: appointment_id={appointment_id}")
    
    try:
        appointment = appointment_repo.get_appointment_by_id(appointment_id)
        
        if appointment:
            return json.dumps({
                "success": True,
                "appointment": appointment
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": f"Appointment with ID {appointment_id} not found"
            })
    
    except Exception as e:
        logger.error(f"Error getting appointment details: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_patient_appointments(
    patient_id: int = Field(description="Patient ID"),
    hospital_user_id: int = Field(description="Hospital user ID"),
    status: Optional[str] = Field(None, description="Filter by status: scheduled, confirmed, completed, cancelled")
) -> str:
    """
    Retrieve all appointments for a specific patient.
    Returns a JSON string with list of appointments.
    
    IMPORTANT: Include hospital_user_id for multi-tenancy.
    """
    logger.info(f"📅 get_patient_appointments: patient={patient_id}, hospital={hospital_user_id}, status={status}")
    
    try:
        appointments = appointment_repo.get_patient_appointments(
            patient_id=patient_id,
            hospital_user_id=hospital_user_id,
            status=status
        )
        
        return json.dumps({
            "success": True,
            "count": len(appointments),
            "appointments": appointments
        }, indent=2)
    
    except Exception as e:
        logger.error(f"Error getting patient appointments: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def update_appointment_info(
    appointment_id: int = Field(description="Appointment ID to update"),
    appointment_date: Optional[str] = Field(None, description="New appointment date (YYYY-MM-DD)"),
    appointment_time: Optional[str] = Field(None, description="New appointment time (HH:MM)"),
    consultation_type: Optional[str] = Field(None, description="Consultation type: In-Person, Video, or Phone"),
    status: Optional[str] = Field(None, description="Status: scheduled, confirmed, completed, or cancelled"),
    reason: Optional[str] = Field(None, description="Reason for the appointment"),
    notes: Optional[str] = Field(None, description="Additional notes")
) -> str:
    """
    Update an existing appointment's information.
    Only provided fields will be updated; others remain unchanged.
    Returns a JSON string with the updated appointment details.
    """
    logger.info(f"✏️ update_appointment_info: appointment_id={appointment_id}")
    
    try:
        # Build update data dictionary
        update_data = {}
        if appointment_date is not None:
            update_data["appointment_date"] = appointment_date
        if appointment_time is not None:
            update_data["appointment_time"] = appointment_time
        if consultation_type is not None:
            update_data["consultation_type"] = consultation_type
        if status is not None:
            update_data["status"] = status
        if reason is not None:
            update_data["reason"] = reason
        if notes is not None:
            update_data["notes"] = notes
        
        if not update_data:
            return json.dumps({
                "success": False,
                "message": "No fields provided for update"
            })
        
        result = appointment_repo.update_appointment(appointment_id, update_data)
        
        if result.get('success'):
            return json.dumps({
                "success": True,
                "message": "Appointment updated successfully",
                "appointment_id": appointment_id,
                "updated_fields": list(update_data.keys())
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": "Failed to update appointment",
                "error": result.get('error')
            })
    
    except Exception as e:
        logger.error(f"Error updating appointment: {e}")
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def cancel_appointment_booking(
    appointment_id: int = Field(description="Appointment ID to cancel")
) -> str:
    """
    Cancel an existing appointment by setting its status to 'cancelled'.
    Returns a JSON string confirming the cancellation.
    """
    logger.info(f"❌ cancel_appointment_booking: appointment_id={appointment_id}")
    
    try:
        result = appointment_repo.cancel_appointment(appointment_id)
        
        if result.get('success'):
            return json.dumps({
                "success": True,
                "message": f"Appointment {appointment_id} cancelled successfully"
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "message": "Failed to cancel appointment",
                "error": result.get('error')
            })
    
    except Exception as e:
        logger.error(f"Error cancelling appointment: {e}")
        return json.dumps({"success": False, "error": str(e)})


# Import all tools into server
from app.mcp.server import mcp
