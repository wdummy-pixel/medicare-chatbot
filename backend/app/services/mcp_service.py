"""
MCP Service
Wrapper for FastMCP client operations
"""
import logging
from typing import Any, Dict
from fastmcp import Client
from app.mcp.server import mcp

logger = logging.getLogger(__name__)


class MCPService:
    """Service for interacting with MCP server"""
    
    @staticmethod
    async def call_tool(tool_name: str, arguments: Dict) -> Any:
        """
        Call an MCP tool
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
        
        Returns:
            Tool result
        """
        try:
            async with Client(mcp) as client:
                logger.info(f"🔧 Calling MCP tool: {tool_name}")
                logger.debug(f"   Arguments: {arguments}")
                
                result = await client.call_tool(tool_name, arguments)
                
                logger.info(f"✓ Tool {tool_name} executed successfully")
                return result
        
        except Exception as e:
            logger.error(f"✗ Error calling tool {tool_name}: {e}")
            raise
    
    @staticmethod
    async def list_available_tools() -> list:
        """Get list of available MCP tools"""
        try:
            async with Client(mcp) as client:
                tools = await client.list_tools()
                return [{"name": tool.name, "description": tool.description} for tool in tools]
        except Exception as e:
            logger.error(f"Error listing tools: {e}")
            return []
