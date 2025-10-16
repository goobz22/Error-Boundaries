"""
Game State Tool

MCP tool for querying and returning game state information.
"""

from typing import Any, Dict, List, Optional
import logging

from mcp.types import Tool

logger = logging.getLogger(__name__)


def get_game_state_tool() -> Tool:
    """
    Define the get_game_state MCP tool.

    Returns:
        Tool definition
    """
    return Tool(
        name="get_game_state",
        description=(
            "Query the current game state from the ECS world. "
            "Returns information about entities, components, and system state. "
            "Optionally filter by component types or entity IDs."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "filters": {
                    "type": "object",
                    "description": "Optional filters for the query",
                    "properties": {
                        "component_types": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filter entities by component types"
                        },
                        "entity_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filter by specific entity IDs"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of entities to return",
                            "default": 100
                        }
                    }
                }
            }
        }
    )


def query_game_state(
    world: Any,
    filters: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Query the game state from the ECS world.

    Args:
        world: ECS World instance
        filters: Optional filter dictionary

    Returns:
        Game state information
    """
    if not world:
        return {
            "success": False,
            "error": "Game world not initialized"
        }

    try:
        filters = filters or {}
        component_types = filters.get("component_types", [])
        entity_ids = filters.get("entity_ids", [])
        limit = filters.get("limit", 100)

        # Get all entities or filtered subset
        entities_data = []

        if entity_ids:
            # Filter by specific entity IDs
            for entity_id in entity_ids[:limit]:
                entity = world.get_entity(entity_id)
                if entity:
                    entity_data = _serialize_entity(world, entity_id)
                    entities_data.append(entity_data)
        else:
            # Get all entities (or filtered by component)
            all_entity_ids = list(world.entities.keys())[:limit]

            for entity_id in all_entity_ids:
                entity = world.get_entity(entity_id)
                if not entity or not entity.active:
                    continue

                # Check component type filter if specified
                if component_types:
                    has_required = all(
                        _has_component_by_name(world, entity_id, comp_type)
                        for comp_type in component_types
                    )
                    if not has_required:
                        continue

                entity_data = _serialize_entity(world, entity_id)
                entities_data.append(entity_data)

        # Get summary statistics
        summary = {
            "total_entities": len(world.entities),
            "active_entities": world.get_entity_count(),
            "returned_entities": len(entities_data),
            "component_types": _get_component_type_names(world)
        }

        return {
            "success": True,
            "summary": summary,
            "entities": entities_data
        }

    except Exception as e:
        logger.error(f"Error querying game state: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def _serialize_entity(world: Any, entity_id: str) -> Dict[str, Any]:
    """
    Serialize an entity and its components.

    Args:
        world: ECS World
        entity_id: Entity ID

    Returns:
        Serialized entity data
    """
    entity = world.get_entity(entity_id)

    if not entity:
        return {
            "entity_id": entity_id,
            "exists": False
        }

    # Get all components for this entity
    components = world.get_components(entity_id)

    # Serialize components
    components_data = {}
    for component_type, component in components.items():
        component_name = f"{component_type.__module__}.{component_type.__name__}"
        components_data[component_name] = _serialize_component(component)

    return {
        "entity_id": entity_id,
        "active": entity.active,
        "components": components_data
    }


def _serialize_component(component: Any) -> Dict[str, Any]:
    """
    Serialize a component to a dictionary.

    Args:
        component: Component instance

    Returns:
        Serialized component data
    """
    try:
        # Try to use __dict__
        if hasattr(component, "__dict__"):
            return {
                k: _serialize_value(v)
                for k, v in component.__dict__.items()
                if not k.startswith("_")
            }
        else:
            return {"__type__": str(type(component))}
    except Exception as e:
        logger.warning(f"Failed to serialize component: {e}")
        return {"__error__": str(e)}


def _serialize_value(value: Any) -> Any:
    """
    Serialize a value for JSON transmission.

    Args:
        value: Value to serialize

    Returns:
        Serialized value
    """
    # Handle common non-JSON types
    if isinstance(value, (int, float, str, bool, type(None))):
        return value

    if isinstance(value, (list, tuple)):
        return [_serialize_value(v) for v in value]

    if isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items()}

    if isinstance(value, set):
        return list(value)

    # For other types, convert to string
    return str(value)


def _has_component_by_name(world: Any, entity_id: str, component_name: str) -> bool:
    """
    Check if entity has a component by name (string).

    Args:
        world: ECS World
        entity_id: Entity ID
        component_name: Component type name

    Returns:
        True if entity has the component
    """
    components = world.get_components(entity_id)

    for component_type in components.keys():
        type_name = component_type.__name__
        full_name = f"{component_type.__module__}.{component_type.__name__}"

        if component_name in (type_name, full_name):
            return True

    return False


def _get_component_type_names(world: Any) -> List[str]:
    """
    Get list of all component type names in the world.

    Args:
        world: ECS World

    Returns:
        List of component type names
    """
    component_names = []

    for component_type in world.components.keys():
        name = f"{component_type.__module__}.{component_type.__name__}"
        component_names.append(name)

    return sorted(component_names)


def get_entity_count(world: Any) -> int:
    """
    Get the number of active entities.

    Args:
        world: ECS World

    Returns:
        Entity count
    """
    if not world:
        return 0

    return world.get_entity_count()


def get_component_types_summary(world: Any) -> Dict[str, int]:
    """
    Get summary of component types and counts.

    Args:
        world: ECS World

    Returns:
        Dictionary mapping component names to counts
    """
    if not world:
        return {}

    summary = {}

    for component_type in world.components.keys():
        name = component_type.__name__
        count = world.get_component_count(component_type)
        summary[name] = count

    return summary
