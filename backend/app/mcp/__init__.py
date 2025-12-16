"""FastMCP server and tools"""

# Import the server first
from app.mcp.server import mcp

# Import all tool modules to register them
from app.mcp.tools import doctor_tools
from app.mcp.tools import patient_tools
from app.mcp.tools import appointment_tools

# This ensures all @mcp.tool() decorators are executed
__all__ = ['mcp', 'doctor_tools', 'patient_tools', 'appointment_tools']
