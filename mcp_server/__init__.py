"""
Error Boundaries MCP Server Package

MCP (Model Context Protocol) server for integrating the Error Boundaries
game engine with Claude Code and other MCP clients.
"""

from .server import ErrorBoundariesMCP
from .protocol import (
    format_response,
    validate_arguments,
    serialize_for_mcp,
    format_error
)
from .streaming import StreamingManager, EventStream

__version__ = "0.1.0"

__all__ = [
    "ErrorBoundariesMCP",
    "format_response",
    "validate_arguments",
    "serialize_for_mcp",
    "format_error",
    "StreamingManager",
    "EventStream",
]
