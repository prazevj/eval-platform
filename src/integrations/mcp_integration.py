"""
MCP (Model Context Protocol) integration framework.
Provides basic infrastructure for connecting to MCP servers.
"""

import httpx
import logging
from typing import List, Dict, Any, Optional
import json

from ..config.settings import get_settings

logger = logging.getLogger(__name__)


class MCPIntegration:
    """
    Basic MCP integration framework.
    
    MCP is an emerging protocol for connecting LLMs to external tools and data.
    This provides a flexible framework for integrating with MCP servers.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.servers = self.settings.mcp_servers
        self.timeout = self.settings.mcp_timeout
    
    async def discover_tools(self, server_url: str) -> List[Dict[str, Any]]:
        """
        Discover available tools from an MCP server.
        
        Args:
            server_url: MCP server URL
        
        Returns:
            List of tool definitions
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{server_url}/tools")
                response.raise_for_status()
                return response.json().get('tools', [])
        except Exception as e:
            logger.error(f"Error discovering tools from {server_url}: {e}")
            return []
    
    async def call_tool(
        self,
        server_url: str,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Call a tool on an MCP server.
        
        Args:
            server_url: MCP server URL
            tool_name: Name of the tool to call
            parameters: Tool parameters
        
        Returns:
            Tool execution result
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{server_url}/tools/{tool_name}",
                    json=parameters
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error calling tool {tool_name} on {server_url}: {e}")
            return None
    
    async def get_server_info(self, server_url: str) -> Optional[Dict[str, Any]]:
        """
        Get information about an MCP server.
        
        Args:
            server_url: MCP server URL
        
        Returns:
            Server information
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{server_url}/info")
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error getting info from {server_url}: {e}")
            return None
    
    def get_configured_servers(self) -> List[str]:
        """Get list of configured MCP server URLs."""
        return self.servers


# Global instance
_mcp_integration: Optional[MCPIntegration] = None


def get_mcp_integration() -> MCPIntegration:
    """Get the global MCP integration instance."""
    global _mcp_integration
    if _mcp_integration is None:
        _mcp_integration = MCPIntegration()
    return _mcp_integration
