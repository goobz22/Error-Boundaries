"""
MCP Tools Package

Contains all tool implementations for the Error Boundaries MCP server.
"""

from .game_state import get_game_state_tool, query_game_state
from .bot_status import get_bot_status_tool, query_bot_status
from .error_boundaries import (
    get_error_boundaries_tool,
    force_spawn_error_tool,
    get_boundary_health,
    force_spawn_error
)
from .prompt_handler import prompt_game_change_tool, handle_prompt
from .knowledge_query import query_knowledge_base_tool, query_knowledge

__all__ = [
    "get_game_state_tool",
    "query_game_state",
    "get_bot_status_tool",
    "query_bot_status",
    "get_error_boundaries_tool",
    "force_spawn_error_tool",
    "get_boundary_health",
    "force_spawn_error",
    "prompt_game_change_tool",
    "handle_prompt",
    "query_knowledge_base_tool",
    "query_knowledge",
]
