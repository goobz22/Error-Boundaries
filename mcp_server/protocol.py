"""
MCP Protocol Utilities

Helper functions and utilities for MCP communication.
"""

import json
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)


def format_response(
    success: bool,
    data: Any = None,
    error: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Format a standard response for MCP tools.

    Args:
        success: Whether the operation succeeded
        data: Response data
        error: Error message if failed
        metadata: Optional metadata

    Returns:
        Formatted response dictionary
    """
    response = {
        "success": success,
        "timestamp": datetime.now().isoformat()
    }

    if data is not None:
        response["data"] = data

    if error is not None:
        response["error"] = error

    if metadata is not None:
        response["metadata"] = metadata

    return response


def validate_arguments(
    args: Dict[str, Any],
    required: List[str],
    optional: Optional[List[str]] = None
) -> Optional[str]:
    """
    Validate tool arguments.

    Args:
        args: Arguments dictionary
        required: List of required argument names
        optional: List of optional argument names

    Returns:
        Error message if validation fails, None if valid
    """
    # Check required arguments
    for arg_name in required:
        if arg_name not in args:
            return f"Missing required argument: {arg_name}"

        value = args[arg_name]
        if value is None or (isinstance(value, str) and not value.strip()):
            return f"Argument '{arg_name}' cannot be empty"

    # Check for unexpected arguments
    all_args = set(required + (optional or []))
    provided_args = set(args.keys())
    unexpected = provided_args - all_args

    if unexpected:
        logger.warning(f"Unexpected arguments provided: {unexpected}")

    return None


def serialize_for_mcp(obj: Any) -> Any:
    """
    Serialize an object for MCP transmission.

    Handles common Python types that aren't JSON-serializable.

    Args:
        obj: Object to serialize

    Returns:
        JSON-serializable version of the object
    """
    if isinstance(obj, datetime):
        return obj.isoformat()

    if isinstance(obj, (set, frozenset)):
        return list(obj)

    if hasattr(obj, "__dict__"):
        # Convert objects to dictionaries
        return {
            k: serialize_for_mcp(v)
            for k, v in obj.__dict__.items()
            if not k.startswith("_")
        }

    if isinstance(obj, dict):
        return {k: serialize_for_mcp(v) for k, v in obj.items()}

    if isinstance(obj, (list, tuple)):
        return [serialize_for_mcp(item) for item in obj]

    # Return as-is for primitive types
    return obj


def format_error(error: Exception, include_traceback: bool = False) -> Dict[str, Any]:
    """
    Format an exception for MCP response.

    Args:
        error: Exception to format
        include_traceback: Whether to include traceback

    Returns:
        Formatted error dictionary
    """
    error_dict = {
        "type": type(error).__name__,
        "message": str(error),
        "timestamp": datetime.now().isoformat()
    }

    if include_traceback:
        import traceback
        error_dict["traceback"] = traceback.format_exc()

    return error_dict


def parse_filters(filters: Optional[Union[str, Dict[str, Any]]]) -> Dict[str, Any]:
    """
    Parse filter arguments from string or dict.

    Args:
        filters: Filter specification (JSON string or dict)

    Returns:
        Parsed filters dictionary
    """
    if filters is None:
        return {}

    if isinstance(filters, str):
        try:
            return json.loads(filters)
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse filters as JSON: {filters}")
            return {}

    if isinstance(filters, dict):
        return filters

    logger.warning(f"Unexpected filters type: {type(filters)}")
    return {}


def truncate_data(data: Any, max_items: int = 100, max_str_length: int = 1000) -> Any:
    """
    Truncate large data structures for MCP response.

    Args:
        data: Data to truncate
        max_items: Maximum items in lists/dicts
        max_str_length: Maximum string length

    Returns:
        Truncated data
    """
    if isinstance(data, str):
        if len(data) > max_str_length:
            return data[:max_str_length] + f"... (truncated, {len(data)} total chars)"
        return data

    if isinstance(data, (list, tuple)):
        if len(data) > max_items:
            truncated = [truncate_data(item, max_items, max_str_length) for item in data[:max_items]]
            truncated.append(f"... ({len(data) - max_items} more items truncated)")
            return truncated
        return [truncate_data(item, max_items, max_str_length) for item in data]

    if isinstance(data, dict):
        if len(data) > max_items:
            items = list(data.items())[:max_items]
            truncated = {
                k: truncate_data(v, max_items, max_str_length)
                for k, v in items
            }
            truncated["__truncated__"] = f"{len(data) - max_items} more keys"
            return truncated
        return {k: truncate_data(v, max_items, max_str_length) for k, v in data.items()}

    return data


def create_progress_update(
    operation_id: str,
    stage: str,
    progress: float,
    message: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a progress update message.

    Args:
        operation_id: Operation identifier
        stage: Current stage name
        progress: Progress value (0.0-1.0)
        message: Optional progress message

    Returns:
        Progress update dictionary
    """
    update = {
        "operation_id": operation_id,
        "stage": stage,
        "progress": min(max(progress, 0.0), 1.0),  # Clamp to [0, 1]
        "timestamp": datetime.now().isoformat()
    }

    if message:
        update["message"] = message

    return update


def batch_operations(
    operations: List[Dict[str, Any]],
    batch_size: int = 10
) -> List[List[Dict[str, Any]]]:
    """
    Batch a list of operations for processing.

    Args:
        operations: List of operations
        batch_size: Maximum batch size

    Returns:
        List of batches
    """
    batches = []
    for i in range(0, len(operations), batch_size):
        batches.append(operations[i:i + batch_size])
    return batches


def merge_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge multiple operation results.

    Args:
        results: List of result dictionaries

    Returns:
        Merged result
    """
    if not results:
        return format_response(success=True, data=[])

    # Check if all succeeded
    all_success = all(r.get("success", False) for r in results)

    # Collect errors
    errors = [r.get("error") for r in results if r.get("error")]

    # Collect data
    data = [r.get("data") for r in results if r.get("data")]

    return {
        "success": all_success,
        "total_operations": len(results),
        "successful": sum(1 for r in results if r.get("success", False)),
        "failed": sum(1 for r in results if not r.get("success", False)),
        "results": data,
        "errors": errors if errors else None,
        "timestamp": datetime.now().isoformat()
    }


def format_game_state_summary(world: Any) -> Dict[str, Any]:
    """
    Create a summary of game state.

    Args:
        world: ECS World instance

    Returns:
        State summary
    """
    return {
        "total_entities": len(world.entities) if world else 0,
        "active_entities": world.get_entity_count() if world else 0,
        "component_types": len(world.components) if world else 0
    }


def format_boundary_summary(boundary_registry: Any) -> Dict[str, Any]:
    """
    Create a summary of boundary states.

    Args:
        boundary_registry: BoundaryRegistry instance

    Returns:
        Boundary summary
    """
    if not boundary_registry:
        return {"error": "Boundary registry not initialized"}

    return {
        "total_boundaries": len(boundary_registry.get_all_boundaries()),
        "system_health": boundary_registry.get_system_health(),
        "unhealthy_count": len(boundary_registry.get_unhealthy_boundaries()),
        "critical_count": len(boundary_registry.get_critical_boundaries())
    }


def format_bot_summary(orchestrator: Any, task_queue: Any) -> Dict[str, Any]:
    """
    Create a summary of bot status.

    Args:
        orchestrator: Orchestrator bot
        task_queue: Task queue

    Returns:
        Bot summary
    """
    if not orchestrator:
        return {"error": "Orchestrator not initialized"}

    active_ops = orchestrator.get_active_operations() if orchestrator else []

    return {
        "orchestrator_id": orchestrator.bot_id if orchestrator else None,
        "active_operations": len(active_ops),
        "pending_tasks": task_queue.get_pending_count() if task_queue else 0,
        "completed_tasks": task_queue.get_completed_count() if task_queue else 0
    }
