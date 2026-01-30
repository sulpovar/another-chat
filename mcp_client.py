"""
MCP (Model Context Protocol) client integration for loading external tool servers.
"""

import json
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from contextlib import asynccontextmanager

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from langchain.tools import StructuredTool
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    ClientSession = None
    StdioServerParameters = None
    StructuredTool = None


class MCPClientManager:
    """Manages MCP server connections and tool conversion."""

    def __init__(self, config_path: str = "mcp_servers.json"):
        self.config_path = Path(config_path)
        self.sessions: List[Any] = []
        self.tools: List[Any] = []

    def load_config(self) -> Dict[str, Any]:
        """Load MCP server configuration from JSON file."""
        if not self.config_path.exists():
            return {"mcpServers": {}}

        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load MCP config: {e}")
            return {"mcpServers": {}}

    async def connect_to_server(self, name: str, config: Dict[str, Any]) -> Optional[Any]:
        """Connect to a single MCP server."""
        if not MCP_AVAILABLE:
            return None

        try:
            command = config.get("command")
            args = config.get("args", [])
            env = config.get("env", {})

            if not command:
                print(f"Warning: MCP server '{name}' has no command specified")
                return None

            # Create server parameters
            server_params = StdioServerParameters(
                command=command,
                args=args,
                env=env
            )

            # Connect to server
            stdio = await stdio_client(server_params)
            session = ClientSession(stdio[0], stdio[1])

            await session.initialize()

            print(f"✓ Connected to MCP server: {name}")
            return session

        except Exception as e:
            print(f"Warning: Could not connect to MCP server '{name}': {e}")
            return None

    def convert_mcp_tool_to_langchain(self, tool_info: Any, session: Any) -> Any:
        """Convert an MCP tool to a LangChain StructuredTool."""

        async def call_mcp_tool(**kwargs) -> str:
            """Call the MCP tool with given arguments."""
            try:
                result = await session.call_tool(tool_info.name, kwargs)
                # Extract text content from result
                if hasattr(result, 'content') and result.content:
                    return '\n'.join([
                        c.text if hasattr(c, 'text') else str(c)
                        for c in result.content
                    ])
                return str(result)
            except Exception as e:
                return f"Error calling tool: {str(e)}"

        def sync_wrapper(**kwargs) -> str:
            """Synchronous wrapper for async tool call."""
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If we're in an async context, create a new task
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(
                        lambda: asyncio.run(call_mcp_tool(**kwargs))
                    )
                    return future.result()
            else:
                return loop.run_until_complete(call_mcp_tool(**kwargs))

        # Build parameter schema from tool's input schema
        args_schema = {}
        if hasattr(tool_info, 'inputSchema') and tool_info.inputSchema:
            schema = tool_info.inputSchema
            if 'properties' in schema:
                args_schema = schema['properties']

        return StructuredTool(
            name=tool_info.name,
            description=tool_info.description or f"MCP tool: {tool_info.name}",
            func=sync_wrapper,
            args_schema=args_schema
        )

    async def load_tools_from_servers(self) -> List[Any]:
        """Load all tools from configured MCP servers."""
        if not MCP_AVAILABLE:
            print("Warning: MCP not available. Install with: pip install mcp")
            return []

        config = self.load_config()
        servers = config.get("mcpServers", {})

        if not servers:
            print("No MCP servers configured in mcp_servers.json")
            return []

        all_tools = []

        for name, server_config in servers.items():
            session = await self.connect_to_server(name, server_config)
            if session:
                self.sessions.append(session)

                # List available tools
                try:
                    tools_list = await session.list_tools()

                    for tool_info in tools_list.tools:
                        langchain_tool = self.convert_mcp_tool_to_langchain(tool_info, session)
                        all_tools.append(langchain_tool)
                        print(f"  ✓ Loaded tool: {tool_info.name}")

                except Exception as e:
                    print(f"Warning: Could not list tools from '{name}': {e}")

        return all_tools

    async def cleanup(self):
        """Close all MCP server connections."""
        for session in self.sessions:
            try:
                await session.__aexit__(None, None, None)
            except Exception as e:
                print(f"Warning: Error closing MCP session: {e}")


def load_mcp_tools() -> List[Any]:
    """
    Synchronous function to load MCP tools.
    Returns a list of LangChain tools from configured MCP servers.
    """
    if not MCP_AVAILABLE:
        return []

    manager = MCPClientManager()

    # Run async function in sync context
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    try:
        tools = loop.run_until_complete(manager.load_tools_from_servers())
        return tools
    except Exception as e:
        print(f"Error loading MCP tools: {e}")
        return []
