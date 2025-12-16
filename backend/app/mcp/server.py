"""
FastMCP Server Instance
Main MCP server that exposes healthcare tools
"""
import logging
from fastmcp import FastMCP

logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP(name="healthcare-mcp-server")

logger.info("✓ FastMCP server initialized")
