"""
MCP Tools for Utility Management

Provides tools for creating, updating, loading, searching, and listing utilities stored in ChromaDB.
"""

from typing import Any, Dict, Optional, List
from mcp.types import Tool
import logging

logger = logging.getLogger(__name__)


def create_utility_tool() -> Tool:
    """Tool definition for creating a new utility."""
    return Tool(
        name="create_utility",
        description=(
            "Create a new reusable utility and store it in ChromaDB. "
            "Utilities are code modules that can be shared across multiple games. "
            "Before creating a utility, search for existing ones to avoid duplication."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "utility_id": {
                    "type": "string",
                    "description": "Unique identifier (e.g., 'pathfinding_bfs', 'geometry_line_of_sight')"
                },
                "code": {
                    "type": "string",
                    "description": "Complete Python source code for the utility"
                },
                "name": {
                    "type": "string",
                    "description": "Display name for the utility"
                },
                "category": {
                    "type": "string",
                    "description": "Category (e.g., 'algorithms', 'geometry', 'grid', 'math', 'rendering')",
                    "default": "general"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of searchable tags (e.g., ['pathfinding', 'BFS', 'grid'])"
                },
                "description": {
                    "type": "string",
                    "description": "Brief description of what the utility does"
                },
                "parameters": {
                    "type": "string",
                    "description": "Description of parameters (e.g., 'start, goal, grid, walkable_check')"
                },
                "returns": {
                    "type": "string",
                    "description": "Description of return value (e.g., 'List of (x,y) coordinates or None')"
                },
                "use_cases": {
                    "type": "string",
                    "description": "Example use cases (e.g., 'Grid-based pathfinding, AI navigation')"
                },
                "version": {
                    "type": "string",
                    "description": "Version string (e.g., '1.0.0')",
                    "default": "1.0.0"
                },
                "author": {
                    "type": "string",
                    "description": "Utility author/creator",
                    "default": "AI"
                }
            },
            "required": ["utility_id", "code", "name", "category", "description"]
        }
    )


def update_utility_tool() -> Tool:
    """Tool definition for updating an existing utility."""
    return Tool(
        name="update_utility",
        description=(
            "Update an existing utility in ChromaDB. "
            "Can update the code, metadata, or both."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "utility_id": {
                    "type": "string",
                    "description": "ID of the utility to update"
                },
                "code": {
                    "type": "string",
                    "description": "Updated Python source code (optional)"
                },
                "name": {
                    "type": "string",
                    "description": "Updated display name (optional)"
                },
                "category": {
                    "type": "string",
                    "description": "Updated category (optional)"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Updated tags (optional)"
                },
                "description": {
                    "type": "string",
                    "description": "Updated description (optional)"
                },
                "parameters": {
                    "type": "string",
                    "description": "Updated parameters description (optional)"
                },
                "returns": {
                    "type": "string",
                    "description": "Updated returns description (optional)"
                },
                "use_cases": {
                    "type": "string",
                    "description": "Updated use cases (optional)"
                },
                "version": {
                    "type": "string",
                    "description": "Updated version (optional)"
                }
            },
            "required": ["utility_id"]
        }
    )


def load_utility_tool() -> Tool:
    """Tool definition for loading a utility."""
    return Tool(
        name="load_utility",
        description=(
            "Load a utility from ChromaDB. "
            "Returns the utility code and metadata."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "utility_id": {
                    "type": "string",
                    "description": "ID of the utility to load"
                }
            },
            "required": ["utility_id"]
        }
    )


def list_utilities_tool() -> Tool:
    """Tool definition for listing all utilities."""
    return Tool(
        name="list_utilities",
        description=(
            "List all utilities stored in ChromaDB. "
            "Returns utility IDs and metadata for all available utilities. "
            "Optionally filter by category."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "Optional category filter (e.g., 'algorithms', 'geometry')"
                }
            },
            "required": []
        }
    )


def delete_utility_tool() -> Tool:
    """Tool definition for deleting a utility."""
    return Tool(
        name="delete_utility",
        description=(
            "Delete a utility from ChromaDB. "
            "This action is permanent."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "utility_id": {
                    "type": "string",
                    "description": "ID of the utility to delete"
                }
            },
            "required": ["utility_id"]
        }
    )


def search_utilities_tool() -> Tool:
    """Tool definition for searching utilities."""
    return Tool(
        name="search_utilities",
        description=(
            "Search for utilities using semantic search. "
            "ALWAYS search before creating new utilities to avoid duplication. "
            "Useful for finding utilities by description or functionality."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'pathfinding for grid-based games')"
                },
                "category": {
                    "type": "string",
                    "description": "Optional category filter"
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

async def create_utility(
    utility_id: str,
    code: str,
    name: str,
    category: str,
    description: str,
    tags: Optional[List[str]] = None,
    parameters: str = "",
    returns: str = "",
    use_cases: str = "",
    version: str = "1.0.0",
    author: str = "AI",
    utility_storage=None
) -> Dict[str, Any]:
    """
    Create a new utility.

    Args:
        utility_id: Unique utility identifier
        code: Utility source code
        name: Display name
        category: Category
        description: Utility description
        tags: Searchable tags
        parameters: Parameters description
        returns: Returns description
        use_cases: Use cases
        version: Version string
        author: Utility author
        utility_storage: UtilityStorage instance

    Returns:
        Result dictionary with success status
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        success = utility_storage.save_utility(
            utility_id=utility_id,
            code=code,
            name=name,
            category=category,
            tags=tags or [],
            description=description,
            parameters=parameters,
            returns=returns,
            use_cases=use_cases,
            version=version,
            author=author
        )

        if success:
            return {
                "success": True,
                "message": f"Utility '{name}' created successfully",
                "utility_id": utility_id
            }
        else:
            return {
                "success": False,
                "error": "Failed to save utility"
            }

    except Exception as e:
        logger.error(f"Error creating utility: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def update_utility(
    utility_id: str,
    code: Optional[str] = None,
    name: Optional[str] = None,
    category: Optional[str] = None,
    tags: Optional[List[str]] = None,
    description: Optional[str] = None,
    parameters: Optional[str] = None,
    returns: Optional[str] = None,
    use_cases: Optional[str] = None,
    version: Optional[str] = None,
    utility_storage=None
) -> Dict[str, Any]:
    """
    Update an existing utility.

    Args:
        utility_id: Utility to update
        code: Updated code (optional)
        name: Updated name (optional)
        category: Updated category (optional)
        tags: Updated tags (optional)
        description: Updated description (optional)
        parameters: Updated parameters (optional)
        returns: Updated returns (optional)
        use_cases: Updated use cases (optional)
        version: Updated version (optional)
        utility_storage: UtilityStorage instance

    Returns:
        Result dictionary with success status
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        # Load existing utility
        existing = utility_storage.load_utility(utility_id)
        if not existing:
            return {"success": False, "error": f"Utility '{utility_id}' not found"}

        # Merge with existing data
        updated_code = code if code is not None else existing['code']
        updated_metadata = existing['metadata'].copy()

        if name is not None:
            updated_metadata['name'] = name
        if category is not None:
            updated_metadata['category'] = category
        if tags is not None:
            updated_metadata['tags'] = tags
        if description is not None:
            updated_metadata['description'] = description
        if parameters is not None:
            updated_metadata['parameters'] = parameters
        if returns is not None:
            updated_metadata['returns'] = returns
        if use_cases is not None:
            updated_metadata['use_cases'] = use_cases
        if version is not None:
            updated_metadata['version'] = version

        # Save updated utility
        success = utility_storage.save_utility(
            utility_id=utility_id,
            code=updated_code,
            **{k: v for k, v in updated_metadata.items() if k not in ['utility_id', 'type']}
        )

        if success:
            return {
                "success": True,
                "message": f"Utility '{utility_id}' updated successfully"
            }
        else:
            return {
                "success": False,
                "error": "Failed to update utility"
            }

    except Exception as e:
        logger.error(f"Error updating utility: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def load_utility(
    utility_id: str,
    utility_storage=None
) -> Dict[str, Any]:
    """
    Load a utility from storage.

    Args:
        utility_id: Utility to load
        utility_storage: UtilityStorage instance

    Returns:
        Utility data or error
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        utility_data = utility_storage.load_utility(utility_id)

        if utility_data:
            return {
                "success": True,
                "utility": {
                    "id": utility_id,
                    "code": utility_data['code'],
                    "metadata": utility_data['metadata']
                }
            }
        else:
            return {
                "success": False,
                "error": f"Utility '{utility_id}' not found"
            }

    except Exception as e:
        logger.error(f"Error loading utility: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def list_utilities(
    category: Optional[str] = None,
    utility_storage=None
) -> Dict[str, Any]:
    """
    List all available utilities.

    Args:
        category: Optional category filter
        utility_storage: UtilityStorage instance

    Returns:
        List of utilities
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        utilities = utility_storage.list_utilities(category=category)

        return {
            "success": True,
            "count": len(utilities),
            "utilities": utilities,
            "categories": utility_storage.get_categories()
        }

    except Exception as e:
        logger.error(f"Error listing utilities: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def delete_utility(
    utility_id: str,
    utility_storage=None
) -> Dict[str, Any]:
    """
    Delete a utility from storage.

    Args:
        utility_id: Utility to delete
        utility_storage: UtilityStorage instance

    Returns:
        Result dictionary
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        success = utility_storage.delete_utility(utility_id)

        if success:
            return {
                "success": True,
                "message": f"Utility '{utility_id}' deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": f"Failed to delete utility '{utility_id}'"
            }

    except Exception as e:
        logger.error(f"Error deleting utility: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def search_utilities(
    query: str,
    category: Optional[str] = None,
    n_results: int = 5,
    utility_storage=None
) -> Dict[str, Any]:
    """
    Search for utilities using semantic search.

    Args:
        query: Search query
        category: Optional category filter
        n_results: Number of results
        utility_storage: UtilityStorage instance

    Returns:
        Search results
    """
    if not utility_storage:
        return {"success": False, "error": "UtilityStorage not initialized"}

    try:
        results = utility_storage.search_utilities(
            query=query,
            category=category,
            n_results=n_results
        )

        return {
            "success": True,
            "count": len(results),
            "results": results
        }

    except Exception as e:
        logger.error(f"Error searching utilities: {e}", exc_info=True)
        return {"success": False, "error": str(e)}
