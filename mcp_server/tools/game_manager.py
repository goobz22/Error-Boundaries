"""
MCP Tools for Game Management

Provides tools for creating, updating, loading, and listing games stored in ChromaDB.
"""

from typing import Any, Dict, Optional
from mcp.types import Tool
import logging

logger = logging.getLogger(__name__)


def create_game_tool() -> Tool:
    """Tool definition for creating a new game."""
    return Tool(
        name="create_game",
        description=(
            "Create a new game and store it in ChromaDB. "
            "The game code should be a complete Python class that implements the game logic. "
            "Games are stored persistently and can be loaded dynamically."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "Unique identifier for the game (e.g., 'snake', 'tetris', 'breakout')"
                },
                "code": {
                    "type": "string",
                    "description": "Complete Python source code for the game class"
                },
                "name": {
                    "type": "string",
                    "description": "Display name for the game"
                },
                "description": {
                    "type": "string",
                    "description": "Brief description of the game"
                },
                "version": {
                    "type": "string",
                    "description": "Version string (e.g., '1.0.0')",
                    "default": "1.0.0"
                },
                "author": {
                    "type": "string",
                    "description": "Game author/creator",
                    "default": "AI"
                }
            },
            "required": ["game_id", "code", "name"]
        }
    )


def update_game_tool() -> Tool:
    """Tool definition for updating an existing game."""
    return Tool(
        name="update_game",
        description=(
            "Update an existing game in ChromaDB. "
            "Can update the code, metadata, or both."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "ID of the game to update"
                },
                "code": {
                    "type": "string",
                    "description": "Updated Python source code (optional)"
                },
                "name": {
                    "type": "string",
                    "description": "Updated display name (optional)"
                },
                "description": {
                    "type": "string",
                    "description": "Updated description (optional)"
                },
                "version": {
                    "type": "string",
                    "description": "Updated version (optional)"
                }
            },
            "required": ["game_id"]
        }
    )


def load_game_tool() -> Tool:
    """Tool definition for loading a game."""
    return Tool(
        name="load_game",
        description=(
            "Load a game from ChromaDB. "
            "Returns the game code and metadata."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "ID of the game to load"
                }
            },
            "required": ["game_id"]
        }
    )


def list_games_tool() -> Tool:
    """Tool definition for listing all games."""
    return Tool(
        name="list_games",
        description=(
            "List all games stored in ChromaDB. "
            "Returns game IDs and metadata for all available games."
        ),
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    )


def delete_game_tool() -> Tool:
    """Tool definition for deleting a game."""
    return Tool(
        name="delete_game",
        description=(
            "Delete a game from ChromaDB. "
            "This action is permanent."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "ID of the game to delete"
                }
            },
            "required": ["game_id"]
        }
    )


def search_games_tool() -> Tool:
    """Tool definition for searching games."""
    return Tool(
        name="search_games",
        description=(
            "Search for games using semantic search. "
            "Useful for finding games by description or functionality."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'puzzle game with falling blocks')"
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    )


# Handler functions

async def create_game(
    game_id: str,
    code: str,
    name: str,
    description: str = "",
    version: str = "1.0.0",
    author: str = "AI",
    game_storage=None
) -> Dict[str, Any]:
    """
    Create a new game.

    Args:
        game_id: Unique game identifier
        code: Game source code
        name: Display name
        description: Game description
        version: Version string
        author: Game author
        game_storage: GameStorage instance

    Returns:
        Result dictionary with success status
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        metadata = {
            "name": name,
            "description": description,
            "version": version,
            "author": author
        }

        success = game_storage.save_game(
            game_id=game_id,
            code=code,
            metadata=metadata
        )

        if success:
            return {
                "success": True,
                "message": f"Game '{name}' created successfully",
                "game_id": game_id
            }
        else:
            return {
                "success": False,
                "error": "Failed to save game"
            }

    except Exception as e:
        logger.error(f"Error creating game: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def update_game(
    game_id: str,
    code: Optional[str] = None,
    name: Optional[str] = None,
    description: Optional[str] = None,
    version: Optional[str] = None,
    game_storage=None
) -> Dict[str, Any]:
    """
    Update an existing game.

    Args:
        game_id: Game to update
        code: Updated code (optional)
        name: Updated name (optional)
        description: Updated description (optional)
        version: Updated version (optional)
        game_storage: GameStorage instance

    Returns:
        Result dictionary with success status
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        # Load existing game
        existing = game_storage.load_game(game_id)
        if not existing:
            return {"success": False, "error": f"Game '{game_id}' not found"}

        # Update code if provided
        updated_code = code if code is not None else existing['code']

        # Update metadata
        updated_metadata = existing['metadata'].copy()
        if name is not None:
            updated_metadata['name'] = name
        if description is not None:
            updated_metadata['description'] = description
        if version is not None:
            updated_metadata['version'] = version

        # Save updated game
        success = game_storage.save_game(
            game_id=game_id,
            code=updated_code,
            metadata=updated_metadata,
            assets=existing.get('assets')
        )

        if success:
            return {
                "success": True,
                "message": f"Game '{game_id}' updated successfully"
            }
        else:
            return {
                "success": False,
                "error": "Failed to update game"
            }

    except Exception as e:
        logger.error(f"Error updating game: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def load_game(
    game_id: str,
    game_storage=None
) -> Dict[str, Any]:
    """
    Load a game from storage.

    Args:
        game_id: Game to load
        game_storage: GameStorage instance

    Returns:
        Game data or error
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        game_data = game_storage.load_game(game_id)

        if game_data:
            return {
                "success": True,
                "game": {
                    "id": game_id,
                    "code": game_data['code'],
                    "metadata": game_data['metadata'],
                    "assets": game_data.get('assets')
                }
            }
        else:
            return {
                "success": False,
                "error": f"Game '{game_id}' not found"
            }

    except Exception as e:
        logger.error(f"Error loading game: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def list_games(game_storage=None) -> Dict[str, Any]:
    """
    List all available games.

    Args:
        game_storage: GameStorage instance

    Returns:
        List of games
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        games = game_storage.list_games()

        return {
            "success": True,
            "count": len(games),
            "games": games
        }

    except Exception as e:
        logger.error(f"Error listing games: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def delete_game(
    game_id: str,
    game_storage=None
) -> Dict[str, Any]:
    """
    Delete a game from storage.

    Args:
        game_id: Game to delete
        game_storage: GameStorage instance

    Returns:
        Result dictionary
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        success = game_storage.delete_game(game_id)

        if success:
            return {
                "success": True,
                "message": f"Game '{game_id}' deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": f"Failed to delete game '{game_id}'"
            }

    except Exception as e:
        logger.error(f"Error deleting game: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def search_games(
    query: str,
    n_results: int = 5,
    game_storage=None
) -> Dict[str, Any]:
    """
    Search for games using semantic search.

    Args:
        query: Search query
        n_results: Number of results
        game_storage: GameStorage instance

    Returns:
        Search results
    """
    if not game_storage:
        return {"success": False, "error": "GameStorage not initialized"}

    try:
        results = game_storage.search_games(query, n_results)

        return {
            "success": True,
            "count": len(results),
            "results": results
        }

    except Exception as e:
        logger.error(f"Error searching games: {e}", exc_info=True)
        return {"success": False, "error": str(e)}
