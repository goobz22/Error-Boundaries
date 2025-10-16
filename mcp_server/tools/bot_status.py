"""
Bot Status Tool

MCP tool for getting status information about the bot system.
"""

from typing import Any, Dict, List, Optional
import logging

from mcp.types import Tool

logger = logging.getLogger(__name__)


def get_bot_status_tool() -> Tool:
    """
    Define the get_bot_status MCP tool.

    Returns:
        Tool definition
    """
    return Tool(
        name="get_bot_status",
        description=(
            "Get the current status of the bot system. "
            "Returns information about the orchestrator, active operations, "
            "task queue status, and specialist bots. "
            "Optionally query a specific bot by ID."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "bot_id": {
                    "type": "string",
                    "description": "Optional: Get status for specific bot ID"
                },
                "include_history": {
                    "type": "boolean",
                    "description": "Include operation history",
                    "default": False
                }
            }
        }
    )


def query_bot_status(
    orchestrator: Any,
    task_queue: Any,
    bot_id: Optional[str] = None,
    include_history: bool = False
) -> Dict[str, Any]:
    """
    Query the bot system status.

    Args:
        orchestrator: Orchestrator bot instance
        task_queue: Task queue instance
        bot_id: Optional specific bot ID to query
        include_history: Include operation history

    Returns:
        Bot status information
    """
    if not orchestrator:
        return {
            "success": False,
            "error": "Bot system not initialized"
        }

    try:
        status = {
            "success": True,
            "orchestrator": _get_orchestrator_status(orchestrator, include_history),
            "task_queue": _get_task_queue_status(task_queue),
            "specialists": _get_specialists_status(orchestrator)
        }

        # If specific bot requested, filter results
        if bot_id:
            status["requested_bot"] = bot_id
            if bot_id == orchestrator.bot_id:
                status["bot_details"] = status["orchestrator"]
            elif bot_id in orchestrator.specialists.values():
                status["bot_details"] = _get_specialist_details(
                    orchestrator,
                    bot_id
                )
            else:
                status["bot_details"] = None
                status["error"] = f"Bot {bot_id} not found"

        return status

    except Exception as e:
        logger.error(f"Error querying bot status: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def _get_orchestrator_status(
    orchestrator: Any,
    include_history: bool
) -> Dict[str, Any]:
    """
    Get orchestrator bot status.

    Args:
        orchestrator: Orchestrator instance
        include_history: Include operation history

    Returns:
        Orchestrator status
    """
    active_operations = orchestrator.get_active_operations()

    status = {
        "bot_id": orchestrator.bot_id,
        "bot_type": orchestrator.bot_type,
        "active": orchestrator.active,
        "active_operations_count": len(active_operations),
        "active_operations": [
            _serialize_operation(op)
            for op in active_operations
        ]
    }

    if include_history:
        all_operations = orchestrator.active_operations
        status["total_operations"] = len(all_operations)
        status["completed_operations"] = sum(
            1 for op in all_operations.values()
            if op["status"] == "completed"
        )
        status["failed_operations"] = sum(
            1 for op in all_operations.values()
            if op["status"] == "failed"
        )

    return status


def _serialize_operation(operation: Dict[str, Any]) -> Dict[str, Any]:
    """
    Serialize an operation for transmission.

    Args:
        operation: Operation dictionary

    Returns:
        Serialized operation
    """
    return {
        "operation_id": operation.get("operation_id"),
        "status": operation.get("status"),
        "prompt": operation.get("prompt", "")[:100] + "...",  # Truncate prompt
        "subtasks_count": len(operation.get("subtasks", [])),
        "started_at": str(operation.get("started_at")),
        "completed_at": str(operation.get("completed_at")) if operation.get("completed_at") else None
    }


def _get_task_queue_status(task_queue: Any) -> Dict[str, Any]:
    """
    Get task queue status.

    Args:
        task_queue: Task queue instance

    Returns:
        Task queue status
    """
    if not task_queue:
        return {"error": "Task queue not initialized"}

    try:
        return {
            "pending_tasks": task_queue.get_pending_count(),
            "active_tasks": task_queue.get_active_count(),
            "completed_tasks": task_queue.get_completed_count(),
            "failed_tasks": task_queue.get_failed_count()
        }
    except AttributeError:
        # Fallback if methods don't exist
        return {
            "status": "unknown",
            "error": "Task queue methods not available"
        }


def _get_specialists_status(orchestrator: Any) -> Dict[str, Dict[str, Any]]:
    """
    Get status of all specialist bots.

    Args:
        orchestrator: Orchestrator instance

    Returns:
        Dictionary of specialist statuses
    """
    specialists = {}

    for specialist_type, bot_id in orchestrator.specialists.items():
        specialists[specialist_type] = {
            "bot_id": bot_id,
            "type": specialist_type,
            "status": "active"  # In full implementation, query actual status
        }

    return specialists


def _get_specialist_details(
    orchestrator: Any,
    bot_id: str
) -> Dict[str, Any]:
    """
    Get detailed status for a specific specialist bot.

    Args:
        orchestrator: Orchestrator instance
        bot_id: Bot ID

    Returns:
        Specialist details
    """
    # Find which specialist type this bot is
    specialist_type = None
    for spec_type, spec_id in orchestrator.specialists.items():
        if spec_id == bot_id:
            specialist_type = spec_type
            break

    if not specialist_type:
        return {"error": "Bot not found in specialists"}

    return {
        "bot_id": bot_id,
        "type": specialist_type,
        "status": "active",
        "description": _get_specialist_description(specialist_type)
    }


def _get_specialist_description(specialist_type: str) -> str:
    """
    Get description of a specialist type.

    Args:
        specialist_type: Specialist type name

    Returns:
        Description string
    """
    descriptions = {
        "rendering": "Handles graphics, UI, visual effects, and rendering systems",
        "mechanics": "Implements game mechanics, physics, and interactions",
        "story": "Manages narrative, dialogue, quests, and characters",
        "data": "Handles data structures, serialization, and state management",
        "testing": "Creates and runs tests, validates functionality",
        "asset": "Manages art assets, audio, and resources"
    }

    return descriptions.get(specialist_type, "Unknown specialist type")


def get_bot_health(orchestrator: Any) -> Dict[str, Any]:
    """
    Get overall health of the bot system.

    Args:
        orchestrator: Orchestrator instance

    Returns:
        Health status
    """
    if not orchestrator:
        return {
            "healthy": False,
            "error": "Bot system not initialized"
        }

    try:
        active_ops = orchestrator.get_active_operations()

        # Consider system healthy if orchestrator is active
        # and there are no stuck operations
        healthy = orchestrator.active and len(active_ops) < 10

        return {
            "healthy": healthy,
            "orchestrator_active": orchestrator.active,
            "active_operations": len(active_ops),
            "status": "healthy" if healthy else "degraded"
        }
    except Exception as e:
        return {
            "healthy": False,
            "error": str(e)
        }
