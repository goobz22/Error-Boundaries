"""
Knowledge Base Query Tool

MCP tool for querying the knowledge base for game development concepts.
"""

from typing import Any, Dict, List, Optional
import logging

from mcp.types import Tool

logger = logging.getLogger(__name__)


def query_knowledge_base_tool() -> Tool:
    """
    Define the query_knowledge_base MCP tool.

    Returns:
        Tool definition
    """
    return Tool(
        name="query_knowledge_base",
        description=(
            "Query the knowledge base for game development concepts and best practices. "
            "The knowledge base contains information about game mechanics, rendering, "
            "narrative design, and system architecture. Use this to understand how to "
            "implement features correctly."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language query (e.g., 'what is a quest?', 'how to implement health system')"
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 20
                },
                "filter": {
                    "type": "object",
                    "description": "Optional filters",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Filter by category (e.g., 'mechanics', 'rendering')"
                        },
                        "type": {
                            "type": "string",
                            "description": "Filter by concept type"
                        }
                    }
                }
            },
            "required": ["query"]
        }
    )


async def query_knowledge(
    query: str,
    n_results: int,
    knowledge_base: Any,
    filter_metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Query the knowledge base for relevant concepts.

    Args:
        query: Natural language query
        n_results: Number of results to return
        knowledge_base: KnowledgeBase instance
        filter_metadata: Optional metadata filters

    Returns:
        Query results
    """
    if not knowledge_base:
        return {
            "success": False,
            "error": "Knowledge base not initialized"
        }

    if not query or not query.strip():
        return {
            "success": False,
            "error": "Query cannot be empty"
        }

    try:
        logger.info(f"Querying knowledge base: {query[:100]}...")

        # Query the knowledge base
        results = await knowledge_base.query_async(
            query_text=query,
            n_results=n_results,
            filter_metadata=filter_metadata
        )

        # Format results for MCP
        formatted_results = []
        for result in results:
            formatted_results.append(_format_knowledge_result(result))

        # Get knowledge base stats
        stats = knowledge_base.get_stats()

        return {
            "success": True,
            "query": query,
            "results_count": len(formatted_results),
            "results": formatted_results,
            "knowledge_base_stats": stats
        }

    except Exception as e:
        logger.error(f"Error querying knowledge base: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def _format_knowledge_result(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format a knowledge base result for MCP transmission.

    Args:
        result: Raw result from knowledge base

    Returns:
        Formatted result
    """
    formatted = {
        "concept_id": result.get("concept_id"),
        "relevance": 1.0 - result.get("distance", 0.0),  # Convert distance to relevance
        "metadata": result.get("metadata", {}),
        "document": result.get("document", "")
    }

    # Include graph data if available
    graph_data = result.get("graph_data")
    if graph_data:
        formatted["related_concepts"] = graph_data.get("related_concepts", [])
        formatted["category"] = graph_data.get("category")
        formatted["type"] = graph_data.get("type")

    return formatted


def get_concept_details(
    concept_id: str,
    knowledge_base: Any,
    include_related: bool = True
) -> Dict[str, Any]:
    """
    Get detailed information about a specific concept.

    Args:
        concept_id: Concept ID
        knowledge_base: KnowledgeBase instance
        include_related: Include related concepts

    Returns:
        Concept details
    """
    if not knowledge_base:
        return {
            "success": False,
            "error": "Knowledge base not initialized"
        }

    try:
        concept = knowledge_base.get_concept_by_id(concept_id)

        if not concept:
            return {
                "success": False,
                "error": f"Concept '{concept_id}' not found"
            }

        result = {
            "success": True,
            "concept": concept
        }

        if include_related:
            related = knowledge_base.get_related_concepts(concept_id)
            result["related_concepts"] = related

        return result

    except Exception as e:
        logger.error(f"Error getting concept details: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def get_concepts_by_category(
    category: str,
    knowledge_base: Any
) -> Dict[str, Any]:
    """
    Get all concepts in a category.

    Args:
        category: Category name
        knowledge_base: KnowledgeBase instance

    Returns:
        List of concepts
    """
    if not knowledge_base:
        return {
            "success": False,
            "error": "Knowledge base not initialized"
        }

    try:
        concepts = knowledge_base.get_concepts_by_category(category)

        return {
            "success": True,
            "category": category,
            "count": len(concepts),
            "concepts": concepts
        }

    except Exception as e:
        logger.error(f"Error getting concepts by category: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def search_similar_concepts(
    concept_id: str,
    knowledge_base: Any,
    n_results: int = 5
) -> Dict[str, Any]:
    """
    Find concepts similar to a given concept.

    Args:
        concept_id: Concept ID to find similar concepts for
        knowledge_base: KnowledgeBase instance
        n_results: Number of results

    Returns:
        Similar concepts
    """
    if not knowledge_base:
        return {
            "success": False,
            "error": "Knowledge base not initialized"
        }

    try:
        # Get the concept
        concept = knowledge_base.get_concept_by_id(concept_id)

        if not concept:
            return {
                "success": False,
                "error": f"Concept '{concept_id}' not found"
            }

        # Use the concept's document for similarity search
        document = concept.get("document", "")

        # Query for similar concepts
        results = knowledge_base.query(
            query_text=document,
            n_results=n_results + 1  # +1 because the concept itself will be in results
        )

        # Filter out the original concept
        similar = [r for r in results if r.get("concept_id") != concept_id][:n_results]

        return {
            "success": True,
            "concept_id": concept_id,
            "similar_concepts": [_format_knowledge_result(r) for r in similar]
        }

    except Exception as e:
        logger.error(f"Error searching similar concepts: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def get_knowledge_stats(knowledge_base: Any) -> Dict[str, Any]:
    """
    Get statistics about the knowledge base.

    Args:
        knowledge_base: KnowledgeBase instance

    Returns:
        Statistics
    """
    if not knowledge_base:
        return {
            "success": False,
            "error": "Knowledge base not initialized"
        }

    try:
        stats = knowledge_base.get_stats()

        # Get additional details
        all_concepts = knowledge_base.get_all_concepts()

        # Count by category
        categories = {}
        for concept in all_concepts:
            category = concept.get("category", "unknown")
            categories[category] = categories.get(category, 0) + 1

        return {
            "success": True,
            "stats": stats,
            "categories": categories,
            "total_concepts": len(all_concepts)
        }

    except Exception as e:
        logger.error(f"Error getting knowledge stats: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def suggest_related_queries(query: str, knowledge_base: Any) -> List[str]:
    """
    Suggest related queries based on the initial query.

    Args:
        query: Original query
        knowledge_base: KnowledgeBase instance

    Returns:
        List of suggested queries
    """
    suggestions = []

    # Simple keyword-based suggestions
    query_lower = query.lower()

    if "quest" in query_lower:
        suggestions.extend([
            "quest objectives",
            "quest rewards",
            "quest tracking",
            "quest dialogue"
        ])

    if "health" in query_lower:
        suggestions.extend([
            "health regeneration",
            "health bar UI",
            "damage system",
            "death mechanics"
        ])

    if "enemy" in query_lower:
        suggestions.extend([
            "enemy AI",
            "enemy spawning",
            "enemy types",
            "combat system"
        ])

    if "render" in query_lower:
        suggestions.extend([
            "sprite rendering",
            "camera system",
            "visual effects",
            "particle systems"
        ])

    return suggestions[:5]  # Return top 5 suggestions
