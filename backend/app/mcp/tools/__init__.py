"""MCP Tools for healthcare operations"""

# Import all tool modules to ensure they're registered
from . import doctor_tools
from . import patient_tools
from . import appointment_tools

__all__ = ['doctor_tools', 'patient_tools', 'appointment_tools']
