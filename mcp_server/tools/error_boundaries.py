"""
Error Boundaries Tool

MCP tool for inspecting error boundaries and their health.
"""

from typing import Any, Dict, List, Optional
import logging

from mcp.types import Tool

logger = logging.getLogger(__name__)


def get_error_boundaries_tool() -> Tool:
    """
    Define the get_error_boundaries MCP tool.

    Returns:
        Tool definition
    """
    return Tool(
        name="get_error_boundaries",
        description=(
            "Get the current status of all error boundaries in the game engine. "
            "Returns health metrics, dependency information, and error logs. "
            "This is essential for monitoring system stability and identifying issues."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "boundary_name": {
                    "type": "string",
                    "description": "Optional: Get status for specific boundary"
                },
                "include_dependencies": {
                    "type": "boolean",
                    "description": "Include dependency graph information",
                    "default": True
                },
                "health_threshold": {
                    "type": "number",
                    "description": "Only return boundaries below this health threshold",
                    "minimum": 0.0,
                    "maximum": 1.0
                }
            }
        }
    )


def force_spawn_error_tool() -> Tool:
    """
    Define the force_spawn_error MCP tool for testing.

    Returns:
        Tool definition
    """
    return Tool(
        name="force_spawn_error",
        description=(
            "Force spawn an error in a specific boundary for testing purposes. "
            "This simulates a boundary violation and allows testing the error "
            "recovery and player debugging systems. Use carefully!"
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "boundary": {
                    "type": "string",
                    "description": "Name of the boundary to corrupt (e.g., 'rendering', 'mechanics')"
                },
                "error_type": {
                    "type": "string",
                    "description": "Type of error to spawn",
                    "enum": ["validation", "corruption", "dependency", "critical"],
                    "default": "validation"
                },
                "severity": {
                    "type": "string",
                    "description": "Severity of the error",
                    "enum": ["low", "medium", "high", "critical"],
                    "default": "medium"
                }
            },
            "required": ["boundary"]
        }
    )


def get_boundary_health(
    boundary_registry: Any,
    boundary_name: Optional[str] = None,
    include_dependencies: bool = True,
    health_threshold: Optional[float] = None
) -> Dict[str, Any]:
    """
    Get error boundary health and status.

    Args:
        boundary_registry: BoundaryRegistry instance
        boundary_name: Optional specific boundary to query
        include_dependencies: Include dependency information
        health_threshold: Only return boundaries below this threshold

    Returns:
        Boundary health information
    """
    if not boundary_registry:
        return {
            "success": False,
            "error": "Boundary registry not initialized"
        }

    try:
        # Get specific boundary or all boundaries
        if boundary_name:
            boundary = boundary_registry.get_boundary(boundary_name)
            if not boundary:
                return {
                    "success": False,
                    "error": f"Boundary '{boundary_name}' not found"
                }

            boundaries_data = [_serialize_boundary(
                boundary,
                boundary_registry,
                include_dependencies
            )]
        else:
            boundaries = boundary_registry.get_all_boundaries()
            boundaries_data = [
                _serialize_boundary(b, boundary_registry, include_dependencies)
                for b in boundaries
            ]

            # Apply health threshold filter if specified
            if health_threshold is not None:
                boundaries_data = [
                    b for b in boundaries_data
                    if b["health"] < health_threshold
                ]

        # Get system-wide statistics
        stats = boundary_registry.get_statistics()

        return {
            "success": True,
            "system_health": stats["system_health"],
            "statistics": stats,
            "boundaries": boundaries_data,
            "unhealthy_boundaries": [
                b["name"] for b in boundaries_data
                if b["health"] < 0.5
            ],
            "critical_boundaries": [
                b["name"] for b in boundaries_data
                if b["health"] < 0.1
            ]
        }

    except Exception as e:
        logger.error(f"Error getting boundary health: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def _serialize_boundary(
    boundary: Any,
    registry: Any,
    include_dependencies: bool
) -> Dict[str, Any]:
    """
    Serialize a boundary for transmission.

    Args:
        boundary: ErrorBoundary instance
        registry: BoundaryRegistry instance
        include_dependencies: Include dependency info

    Returns:
        Serialized boundary data
    """
    data = {
        "name": boundary.name,
        "health": boundary.health,
        "is_critical": boundary.is_critical,
        "guardian_bot": boundary.guardian_bot,
        "contract": {
            "provides": list(boundary.contract.provides),
            "requires": list(boundary.contract.requires)
        },
        "error_count": len(boundary.error_log),
        "recent_errors": [
            _serialize_error(error)
            for error in boundary.error_log[-5:]  # Last 5 errors
        ]
    }

    if include_dependencies:
        data["dependencies"] = registry.get_dependencies(boundary.name)
        data["dependents"] = registry.get_dependent_boundaries(boundary.name)

    return data


def _serialize_error(error: Dict[str, Any]) -> Dict[str, Any]:
    """
    Serialize an error log entry.

    Args:
        error: Error dictionary

    Returns:
        Serialized error
    """
    return {
        "timestamp": str(error.get("timestamp")),
        "type": error.get("type", "unknown"),
        "message": error.get("message", "")[:200],  # Truncate message
        "severity": error.get("severity", "unknown")
    }


def force_spawn_error(
    boundary_name: str,
    error_type: str,
    severity: str,
    boundary_registry: Any,
    world: Any
) -> Dict[str, Any]:
    """
    Force spawn an error in a boundary for testing.

    Args:
        boundary_name: Name of boundary to corrupt
        error_type: Type of error
        severity: Error severity
        boundary_registry: BoundaryRegistry instance
        world: ECS World instance

    Returns:
        Result of error spawning
    """
    if not boundary_registry:
        return {
            "success": False,
            "error": "Boundary registry not initialized"
        }

    try:
        # Get the boundary
        boundary = boundary_registry.get_boundary(boundary_name)
        if not boundary:
            return {
                "success": False,
                "error": f"Boundary '{boundary_name}' not found",
                "available_boundaries": boundary_registry.get_boundary_names()
            }

        # Create error log entry
        from datetime import datetime
        error_entry = {
            "timestamp": datetime.now(),
            "type": error_type,
            "severity": severity,
            "message": f"Forced error spawn for testing: {error_type}",
            "source": "mcp_force_spawn",
            "test_error": True
        }

        # Add to boundary error log
        boundary.error_log.append(error_entry)

        # Reduce boundary health based on severity
        severity_impacts = {
            "low": 0.05,
            "medium": 0.15,
            "high": 0.30,
            "critical": 0.50
        }

        impact = severity_impacts.get(severity, 0.15)
        boundary.health = max(0.0, boundary.health - impact)

        # If world exists and error is critical, spawn error entity
        error_entity_id = None
        if world and severity in ["high", "critical"]:
            error_entity_id = _spawn_error_entity(
                world,
                boundary_name,
                error_type,
                severity,
                error_entry
            )

        logger.warning(
            f"Forced error spawn in boundary '{boundary_name}': "
            f"{error_type} ({severity})"
        )

        return {
            "success": True,
            "boundary": boundary_name,
            "error_type": error_type,
            "severity": severity,
            "health_impact": -impact,
            "new_health": boundary.health,
            "error_entity_spawned": error_entity_id is not None,
            "error_entity_id": error_entity_id,
            "message": (
                f"Successfully spawned {severity} {error_type} error in "
                f"'{boundary_name}' boundary. Health: {boundary.health:.2f}"
            )
        }

    except Exception as e:
        logger.error(f"Error forcing error spawn: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def _spawn_error_entity(
    world: Any,
    boundary_name: str,
    error_type: str,
    severity: str,
    error_entry: Dict[str, Any]
) -> Optional[str]:
    """
    Spawn an error entity in the game world.

    Args:
        world: ECS World
        boundary_name: Boundary name
        error_type: Error type
        severity: Error severity
        error_entry: Error log entry

    Returns:
        Entity ID if spawned, None otherwise
    """
    try:
        # Create error entity
        entity = world.create_entity()

        # Import components (if available)
        try:
            from engine.ecs.component import Component
            from dataclasses import dataclass

            @dataclass
            class ErrorEntityComponent(Component):
                """Component marking an entity as a debuggable error."""
                boundary_name: str
                error_type: str
                severity: str
                message: str
                spawned_by: str = "mcp_tool"

            # Add error component
            error_component = ErrorEntityComponent(
                boundary_name=boundary_name,
                error_type=error_type,
                severity=severity,
                message=error_entry["message"]
            )
            world.add_component(entity.id, error_component)

            logger.info(f"Spawned error entity {entity.id} for testing")
            return entity.id

        except ImportError:
            logger.warning("Could not import component classes for error entity")
            return None

    except Exception as e:
        logger.error(f"Error spawning error entity: {e}", exc_info=True)
        return None


def get_boundary_dependencies_graph(boundary_registry: Any) -> Dict[str, Any]:
    """
    Get the full boundary dependency graph.

    Args:
        boundary_registry: BoundaryRegistry instance

    Returns:
        Dependency graph data
    """
    if not boundary_registry:
        return {"error": "Boundary registry not initialized"}

    try:
        boundaries = boundary_registry.get_all_boundaries()

        nodes = []
        edges = []

        for boundary in boundaries:
            nodes.append({
                "id": boundary.name,
                "health": boundary.health,
                "type": boundary.guardian_bot
            })

            dependencies = boundary_registry.get_dependencies(boundary.name)
            for dep in dependencies:
                edges.append({
                    "from": boundary.name,
                    "to": dep,
                    "type": "depends_on"
                })

        return {
            "success": True,
            "nodes": nodes,
            "edges": edges,
            "total_boundaries": len(nodes),
            "total_dependencies": len(edges)
        }

    except Exception as e:
        logger.error(f"Error getting dependency graph: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }
