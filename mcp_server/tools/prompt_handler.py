"""
Prompt Handler Tool

MCP tool for processing natural language prompts and routing them to the orchestrator.
"""

from typing import Any, Dict, Optional, List
import logging

from mcp.types import Tool

logger = logging.getLogger(__name__)


def prompt_game_change_tool() -> Tool:
    """
    Define the prompt_game_change MCP tool.

    Returns:
        Tool definition
    """
    return Tool(
        name="prompt_game_change",
        description=(
            "Send a natural language prompt to modify the game. "
            "The orchestrator will analyze the prompt, decompose it into tasks, "
            "and coordinate specialist bots to implement the changes. "
            "Examples: 'Add a quest to collect 10 mushrooms', "
            "'Create a new enemy type that shoots fireballs', "
            "'Add a health bar to the UI'"
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Natural language description of the desired change"
                },
                "context": {
                    "type": "object",
                    "description": "Optional context information",
                    "properties": {
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"],
                            "description": "Priority level for this change"
                        },
                        "timeout": {
                            "type": "number",
                            "description": "Timeout in seconds for operation"
                        },
                        "validate_only": {
                            "type": "boolean",
                            "description": "Only validate the change without applying it"
                        }
                    }
                }
            },
            "required": ["prompt"]
        }
    )


async def handle_prompt(
    prompt: str,
    context: Optional[Dict[str, Any]],
    orchestrator: Any
) -> Dict[str, Any]:
    """
    Handle a game change prompt by routing it to the orchestrator.

    Args:
        prompt: Natural language prompt
        context: Optional context dictionary
        orchestrator: Orchestrator bot instance

    Returns:
        Result of prompt processing
    """
    if not orchestrator:
        return {
            "success": False,
            "error": "Bot system not initialized"
        }

    if not prompt or not prompt.strip():
        return {
            "success": False,
            "error": "Prompt cannot be empty"
        }

    try:
        logger.info(f"Processing prompt: {prompt[:100]}...")

        # Parse context
        context = context or {}
        validate_only = context.get("validate_only", False)
        timeout = context.get("timeout", 60.0)

        # Add metadata to context
        context["source"] = "mcp_server"
        context["validate_only"] = validate_only

        # Send to orchestrator
        result = await orchestrator.process_mcp_prompt(
            prompt=prompt,
            context=context
        )

        # Enhance result with additional info
        if result.get("success"):
            result["message"] = _generate_success_message(result, validate_only)
        else:
            result["message"] = _generate_error_message(result)

        logger.info(f"Prompt processing {'succeeded' if result.get('success') else 'failed'}")

        return result

    except Exception as e:
        logger.error(f"Error handling prompt: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to process prompt: {e}"
        }


def _generate_success_message(result: Dict[str, Any], validate_only: bool) -> str:
    """
    Generate a success message based on the result.

    Args:
        result: Result dictionary
        validate_only: Whether this was validation only

    Returns:
        Success message
    """
    if validate_only:
        return "Validation successful. Changes can be applied."

    operation_result = result.get("result", {})
    total = operation_result.get("total_subtasks", 0)
    successful = operation_result.get("successful", 0)
    failed = operation_result.get("failed", 0)

    if failed == 0:
        return (
            f"Successfully completed all {total} subtasks. "
            f"Changes have been applied to the game."
        )
    else:
        return (
            f"Completed {successful}/{total} subtasks. "
            f"{failed} subtasks failed. Check details for errors."
        )


def _generate_error_message(result: Dict[str, Any]) -> str:
    """
    Generate an error message based on the result.

    Args:
        result: Result dictionary

    Returns:
        Error message
    """
    error = result.get("error", "Unknown error")
    return f"Failed to process prompt: {error}"


def validate_prompt(prompt: str) -> Dict[str, Any]:
    """
    Validate a prompt before processing.

    Args:
        prompt: Prompt to validate

    Returns:
        Validation result
    """
    issues = []

    # Check length
    if len(prompt) < 5:
        issues.append("Prompt is too short (minimum 5 characters)")

    if len(prompt) > 5000:
        issues.append("Prompt is too long (maximum 5000 characters)")

    # Check for potentially dangerous operations
    dangerous_keywords = [
        "delete all", "remove all", "clear all", "drop all",
        "format", "reset", "destroy"
    ]

    prompt_lower = prompt.lower()
    for keyword in dangerous_keywords:
        if keyword in prompt_lower:
            issues.append(
                f"Prompt contains potentially dangerous operation: '{keyword}'. "
                f"Please be more specific."
            )

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "prompt_length": len(prompt)
    }


def analyze_prompt_complexity(prompt: str) -> Dict[str, Any]:
    """
    Analyze the complexity of a prompt.

    Args:
        prompt: Prompt to analyze

    Returns:
        Complexity analysis
    """
    # Simple heuristic-based complexity analysis
    prompt_lower = prompt.lower()

    # Count domain keywords
    domains = {
        "rendering": ["render", "visual", "graphics", "ui", "display", "draw"],
        "mechanics": ["mechanic", "gameplay", "physics", "combat", "interact"],
        "story": ["quest", "dialogue", "narrative", "story", "character", "npc"],
        "data": ["save", "load", "data", "persist", "serialize"]
    }

    involved_domains = []
    for domain, keywords in domains.items():
        if any(kw in prompt_lower for kw in keywords):
            involved_domains.append(domain)

    # Estimate complexity
    if len(involved_domains) == 0:
        complexity = "unknown"
        estimated_time = "unknown"
    elif len(involved_domains) == 1:
        complexity = "simple"
        estimated_time = "5-15 seconds"
    elif len(involved_domains) == 2:
        complexity = "moderate"
        estimated_time = "15-30 seconds"
    else:
        complexity = "complex"
        estimated_time = "30-60 seconds"

    return {
        "complexity": complexity,
        "involved_domains": involved_domains,
        "estimated_time": estimated_time,
        "requires_validation": len(involved_domains) > 1
    }


def suggest_prompt_improvements(prompt: str) -> List[str]:
    """
    Suggest improvements to a prompt.

    Args:
        prompt: Prompt to analyze

    Returns:
        List of suggestions
    """
    suggestions = []

    # Check if prompt is too vague
    vague_indicators = ["something", "stuff", "thing", "maybe", "try"]
    if any(indicator in prompt.lower() for indicator in vague_indicators):
        suggestions.append(
            "Be more specific about what you want. "
            "Instead of 'add something', specify exactly what to add."
        )

    # Check if prompt includes constraints
    if "but" not in prompt.lower() and "except" not in prompt.lower():
        if len(prompt.split()) < 10:
            suggestions.append(
                "Consider adding constraints or requirements. "
                "For example: 'Add a quest, but make sure it's completable in 5 minutes'"
            )

    # Check if prompt is asking a question
    if "?" in prompt:
        suggestions.append(
            "This looks like a question. For better results, use imperative statements. "
            "Instead of 'Can you add a health bar?', use 'Add a health bar to the UI'"
        )

    return suggestions


def extract_entities_from_prompt(prompt: str) -> Dict[str, List[str]]:
    """
    Extract entities mentioned in the prompt.

    Args:
        prompt: Prompt to analyze

    Returns:
        Dictionary of entity types and their values
    """
    entities = {
        "numbers": [],
        "items": [],
        "actions": [],
        "attributes": []
    }

    # Extract numbers
    import re
    numbers = re.findall(r'\b\d+\b', prompt)
    entities["numbers"] = numbers

    # Extract common items
    common_items = ["mushroom", "sword", "potion", "key", "gold", "gem", "coin"]
    for item in common_items:
        if item in prompt.lower():
            entities["items"].append(item)

    # Extract action verbs
    action_verbs = ["add", "create", "remove", "delete", "modify", "update", "spawn"]
    for verb in action_verbs:
        if verb in prompt.lower():
            entities["actions"].append(verb)

    return entities
