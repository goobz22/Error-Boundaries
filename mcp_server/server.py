"""
Error Boundaries MCP Server

Main MCP server that bridges Claude Code with the Error Boundaries game engine.
Exposes tools for game state manipulation, boundary monitoring, and bot control.
"""

import asyncio
import logging
import sys
from typing import Any, Dict, List, Optional
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from bots.core.orchestrator import OrchestratorBot
from bots.core.task_queue import TaskQueue
from bots.core.communication import MessageBus
from bots.knowledge.knowledge_base import KnowledgeBase
from bots.tools.engine_api import EngineAPI
from engine.boundaries.registry import BoundaryRegistry
from engine.ecs.world import World

from tools.game_state import get_game_state_tool, query_game_state
from tools.bot_status import get_bot_status_tool, query_bot_status
from tools.error_boundaries import (
    get_error_boundaries_tool,
    get_boundary_health,
    force_spawn_error_tool,
    force_spawn_error
)
from tools.prompt_handler import (
    prompt_game_change_tool,
    handle_prompt
)
from tools.knowledge_query import (
    query_knowledge_base_tool,
    query_knowledge
)
from tools.game_manager import (
    create_game_tool,
    update_game_tool,
    load_game_tool,
    list_games_tool,
    delete_game_tool,
    search_games_tool,
    create_game,
    update_game,
    load_game,
    list_games,
    delete_game,
    search_games
)
from tools.utility_manager import (
    create_utility_tool,
    update_utility_tool,
    load_utility_tool,
    list_utilities_tool,
    delete_utility_tool,
    search_utilities_tool,
    create_utility,
    update_utility,
    load_utility,
    list_utilities,
    delete_utility,
    search_utilities
)

from engine.storage.game_storage import GameStorage
from engine.storage.utility_storage import UtilityStorage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ErrorBoundariesMCP")


class ErrorBoundariesMCP:
    """
    Main MCP Server for Error Boundaries game engine.

    This server exposes tools that allow Claude Code to:
    - Send game modification prompts
    - Query game state
    - Monitor error boundaries
    - Query the knowledge base
    - Get bot status
    - Test error spawning
    - Create and manage games in ChromaDB
    - Load and update games dynamically
    - Search for games
    """

    def __init__(self):
        """Initialize the MCP server and game engine components."""
        logger.info("Initializing Error Boundaries MCP Server...")

        # Initialize MCP server
        self.server = Server("error-boundaries")

        # Initialize game engine components
        self.world: Optional[World] = None
        self.boundary_registry: Optional[BoundaryRegistry] = None
        self.knowledge_base: Optional[KnowledgeBase] = None
        self.orchestrator: Optional[OrchestratorBot] = None
        self.engine_api: Optional[EngineAPI] = None
        self.task_queue: Optional[TaskQueue] = None
        self.message_bus: Optional[MessageBus] = None

        # Initialize game storage
        self.game_storage = GameStorage()

        # Initialize utility storage
        self.utility_storage = UtilityStorage()

        # Register handlers
        self._register_handlers()

        logger.info("MCP Server initialized")

    def _register_handlers(self) -> None:
        """Register MCP server handlers for tools and resources."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List all available MCP tools."""
            return [
                prompt_game_change_tool(),
                get_game_state_tool(),
                get_error_boundaries_tool(),
                query_knowledge_base_tool(),
                get_bot_status_tool(),
                force_spawn_error_tool(),
                # Game management tools
                create_game_tool(),
                update_game_tool(),
                load_game_tool(),
                list_games_tool(),
                delete_game_tool(),
                search_games_tool(),
                # Utility management tools
                create_utility_tool(),
                update_utility_tool(),
                load_utility_tool(),
                list_utilities_tool(),
                delete_utility_tool(),
                search_utilities_tool()
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls from Claude Code."""
            logger.info(f"Tool called: {name} with args: {arguments}")

            try:
                if name == "prompt_game_change":
                    result = await self._handle_prompt_game_change(arguments)

                elif name == "get_game_state":
                    result = await self._handle_get_game_state(arguments)

                elif name == "get_error_boundaries":
                    result = await self._handle_get_error_boundaries(arguments)

                elif name == "query_knowledge_base":
                    result = await self._handle_query_knowledge_base(arguments)

                elif name == "get_bot_status":
                    result = await self._handle_get_bot_status(arguments)

                elif name == "force_spawn_error":
                    result = await self._handle_force_spawn_error(arguments)

                # Game management tools
                elif name == "create_game":
                    result = await self._handle_create_game(arguments)

                elif name == "update_game":
                    result = await self._handle_update_game(arguments)

                elif name == "load_game":
                    result = await self._handle_load_game(arguments)

                elif name == "list_games":
                    result = await self._handle_list_games(arguments)

                elif name == "delete_game":
                    result = await self._handle_delete_game(arguments)

                elif name == "search_games":
                    result = await self._handle_search_games(arguments)

                # Utility management tools
                elif name == "create_utility":
                    result = await self._handle_create_utility(arguments)

                elif name == "update_utility":
                    result = await self._handle_update_utility(arguments)

                elif name == "load_utility":
                    result = await self._handle_load_utility(arguments)

                elif name == "list_utilities":
                    result = await self._handle_list_utilities(arguments)

                elif name == "delete_utility":
                    result = await self._handle_delete_utility(arguments)

                elif name == "search_utilities":
                    result = await self._handle_search_utilities(arguments)

                else:
                    result = {
                        "success": False,
                        "error": f"Unknown tool: {name}"
                    }

                # Format response
                return [TextContent(
                    type="text",
                    text=self._format_result(result)
                )]

            except Exception as e:
                logger.error(f"Error executing tool {name}: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]

    async def _handle_prompt_game_change(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle prompt_game_change tool call."""
        prompt = args.get("prompt", "")
        context = args.get("context")

        if not prompt:
            return {"success": False, "error": "Prompt is required"}

        return await handle_prompt(
            prompt=prompt,
            context=context,
            orchestrator=self.orchestrator
        )

    async def _handle_get_game_state(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle get_game_state tool call."""
        filters = args.get("filters")

        return query_game_state(
            world=self.world,
            filters=filters
        )

    async def _handle_get_error_boundaries(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle get_error_boundaries tool call."""
        return get_boundary_health(
            boundary_registry=self.boundary_registry
        )

    async def _handle_query_knowledge_base(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle query_knowledge_base tool call."""
        query = args.get("query", "")
        n_results = args.get("n_results", 5)

        if not query:
            return {"success": False, "error": "Query is required"}

        return await query_knowledge(
            query=query,
            n_results=n_results,
            knowledge_base=self.knowledge_base
        )

    async def _handle_get_bot_status(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle get_bot_status tool call."""
        bot_id = args.get("bot_id")

        return query_bot_status(
            orchestrator=self.orchestrator,
            task_queue=self.task_queue,
            bot_id=bot_id
        )

    async def _handle_force_spawn_error(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle force_spawn_error tool call."""
        boundary = args.get("boundary", "")
        error_type = args.get("error_type", "validation")
        severity = args.get("severity", "medium")

        if not boundary:
            return {"success": False, "error": "Boundary name is required"}

        return force_spawn_error(
            boundary_name=boundary,
            error_type=error_type,
            severity=severity,
            boundary_registry=self.boundary_registry,
            world=self.world
        )

    # Game management handlers

    async def _handle_create_game(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle create_game tool call."""
        return await create_game(
            game_id=args.get("game_id"),
            code=args.get("code"),
            name=args.get("name"),
            description=args.get("description", ""),
            version=args.get("version", "1.0.0"),
            author=args.get("author", "AI"),
            game_storage=self.game_storage
        )

    async def _handle_update_game(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle update_game tool call."""
        return await update_game(
            game_id=args.get("game_id"),
            code=args.get("code"),
            name=args.get("name"),
            description=args.get("description"),
            version=args.get("version"),
            game_storage=self.game_storage
        )

    async def _handle_load_game(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle load_game tool call."""
        return await load_game(
            game_id=args.get("game_id"),
            game_storage=self.game_storage
        )

    async def _handle_list_games(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list_games tool call."""
        return await list_games(game_storage=self.game_storage)

    async def _handle_delete_game(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle delete_game tool call."""
        return await delete_game(
            game_id=args.get("game_id"),
            game_storage=self.game_storage
        )

    async def _handle_search_games(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle search_games tool call."""
        return await search_games(
            query=args.get("query"),
            n_results=args.get("n_results", 5),
            game_storage=self.game_storage
        )

    # Utility management handlers

    async def _handle_create_utility(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle create_utility tool call."""
        return await create_utility(
            utility_id=args.get("utility_id"),
            code=args.get("code"),
            name=args.get("name"),
            category=args.get("category", "general"),
            description=args.get("description", ""),
            tags=args.get("tags", []),
            parameters=args.get("parameters", ""),
            returns=args.get("returns", ""),
            use_cases=args.get("use_cases", ""),
            version=args.get("version", "1.0.0"),
            author=args.get("author", "AI"),
            utility_storage=self.utility_storage
        )

    async def _handle_update_utility(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle update_utility tool call."""
        return await update_utility(
            utility_id=args.get("utility_id"),
            code=args.get("code"),
            name=args.get("name"),
            category=args.get("category"),
            tags=args.get("tags"),
            description=args.get("description"),
            parameters=args.get("parameters"),
            returns=args.get("returns"),
            use_cases=args.get("use_cases"),
            version=args.get("version"),
            utility_storage=self.utility_storage
        )

    async def _handle_load_utility(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle load_utility tool call."""
        return await load_utility(
            utility_id=args.get("utility_id"),
            utility_storage=self.utility_storage
        )

    async def _handle_list_utilities(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list_utilities tool call."""
        return await list_utilities(
            category=args.get("category"),
            utility_storage=self.utility_storage
        )

    async def _handle_delete_utility(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle delete_utility tool call."""
        return await delete_utility(
            utility_id=args.get("utility_id"),
            utility_storage=self.utility_storage
        )

    async def _handle_search_utilities(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle search_utilities tool call."""
        return await search_utilities(
            query=args.get("query"),
            category=args.get("category"),
            n_results=args.get("n_results", 5),
            utility_storage=self.utility_storage
        )

    def _format_result(self, result: Dict[str, Any]) -> str:
        """Format a result dictionary as readable text."""
        import json
        return json.dumps(result, indent=2, default=str)

    async def initialize_engine(
        self,
        world: World,
        boundary_registry: BoundaryRegistry,
        knowledge_base: KnowledgeBase,
        orchestrator: OrchestratorBot,
        engine_api: EngineAPI,
        task_queue: TaskQueue,
        message_bus: MessageBus
    ) -> None:
        """
        Initialize the MCP server with game engine components.

        This should be called by the main game engine after it has
        initialized all systems.

        Args:
            world: ECS World instance
            boundary_registry: Boundary registry
            knowledge_base: Knowledge base
            orchestrator: Orchestrator bot
            engine_api: Engine API
            task_queue: Task queue
            message_bus: Message bus
        """
        logger.info("Initializing MCP server with engine components...")

        self.world = world
        self.boundary_registry = boundary_registry
        self.knowledge_base = knowledge_base
        self.orchestrator = orchestrator
        self.engine_api = engine_api
        self.task_queue = task_queue
        self.message_bus = message_bus

        logger.info("Engine components initialized")

    async def run(self) -> None:
        """Run the MCP server using stdio transport."""
        logger.info("Starting MCP server on stdio...")

        try:
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
        except Exception as e:
            logger.error(f"Error running MCP server: {e}", exc_info=True)
            raise


async def main():
    """Main entry point for standalone MCP server."""
    logger.info("Starting Error Boundaries MCP Server (standalone mode)...")

    # Create server
    mcp_server = ErrorBoundariesMCP()

    # In standalone mode, we initialize with mock/empty components
    # In production, the game engine will call initialize_engine()
    logger.warning("Running in standalone mode with uninitialized engine components")
    logger.warning("Tool calls will fail until engine is initialized")

    # Run server
    await mcp_server.run()


if __name__ == "__main__":
    asyncio.run(main())
