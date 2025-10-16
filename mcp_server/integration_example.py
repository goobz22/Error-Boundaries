"""
Integration Example for Error Boundaries MCP Server

This file demonstrates how to integrate the MCP server with the game engine.
"""

import asyncio
import logging
from pathlib import Path

# Import game engine components
from engine.ecs.world import World
from engine.boundaries.registry import BoundaryRegistry
from bots.core.orchestrator import OrchestratorBot
from bots.core.task_queue import TaskQueue
from bots.core.communication import MessageBus
from bots.knowledge.knowledge_base import KnowledgeBase
from bots.tools.engine_api import EngineAPI

# Import MCP server
from mcp_server import ErrorBoundariesMCP
from mcp_server.streaming import StreamingManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """
    Example of integrating MCP server with game engine.
    """
    logger.info("Initializing Error Boundaries with MCP server...")

    # 1. Initialize game engine components
    logger.info("Creating game engine components...")

    # Create ECS World
    world = World()

    # Create boundary registry
    boundary_registry = BoundaryRegistry()

    # Create knowledge base
    knowledge_base = KnowledgeBase()

    # Seed knowledge base if needed
    # knowledge_base.seed_knowledge()

    # Create message bus for bot communication
    message_bus = MessageBus()

    # Create task queue
    task_queue = TaskQueue()

    # Create engine API
    engine_api = EngineAPI(
        world=world,
        boundary_registry=boundary_registry
    )

    # Create orchestrator bot (requires LLM configuration)
    # Note: In production, configure with actual Claude API
    try:
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            temperature=0,
            max_tokens=4096
        )

        orchestrator = OrchestratorBot(
            llm=llm,
            tools=[],  # Tools will be registered separately
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )
    except ImportError:
        logger.warning("LangChain not available, creating mock orchestrator")
        orchestrator = None

    # 2. Create and initialize MCP server
    logger.info("Creating MCP server...")
    mcp_server = ErrorBoundariesMCP()

    # Initialize MCP server with engine components
    await mcp_server.initialize_engine(
        world=world,
        boundary_registry=boundary_registry,
        knowledge_base=knowledge_base,
        orchestrator=orchestrator,
        engine_api=engine_api,
        task_queue=task_queue,
        message_bus=message_bus
    )

    # 3. Optional: Set up streaming
    logger.info("Setting up streaming...")
    streaming_manager = StreamingManager()

    # Subscribe to events
    async def on_boundary_health_change(event):
        logger.info(f"Boundary health changed: {event}")

    streaming_manager.subscribe("boundary_health", on_boundary_health_change)

    # Start monitoring
    await streaming_manager.start_monitoring(
        world=world,
        boundary_registry=boundary_registry,
        orchestrator=orchestrator,
        interval=2.0  # Update every 2 seconds
    )

    # 4. Run MCP server
    logger.info("Starting MCP server...")
    logger.info("MCP server is now ready to accept connections from Claude Code")

    try:
        # Run the server
        await mcp_server.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        # Clean up
        await streaming_manager.stop_monitoring()


async def test_tools_directly():
    """
    Example of testing MCP tools directly without running the server.
    """
    logger.info("Testing MCP tools directly...")

    # Create minimal engine setup
    world = World()
    boundary_registry = BoundaryRegistry()
    knowledge_base = KnowledgeBase()

    # Test game state tool
    from mcp_server.tools.game_state import query_game_state

    # Create some test entities
    entity1 = world.create_entity("test-entity-1")
    entity2 = world.create_entity("test-entity-2")

    # Query game state
    result = query_game_state(world=world)
    logger.info(f"Game state: {result}")

    # Test boundary health tool
    from mcp_server.tools.error_boundaries import get_boundary_health

    result = get_boundary_health(boundary_registry=boundary_registry)
    logger.info(f"Boundary health: {result}")

    # Test knowledge base tool
    from mcp_server.tools.knowledge_query import query_knowledge

    result = await query_knowledge(
        query="what is a quest",
        n_results=3,
        knowledge_base=knowledge_base
    )
    logger.info(f"Knowledge query: {result}")


async def example_prompt_workflow():
    """
    Example workflow: Send a prompt and monitor execution.
    """
    logger.info("Example: Prompt workflow...")

    # This would be done through MCP in production,
    # but shown here for illustration

    from mcp_server.tools.prompt_handler import handle_prompt

    # Create mock orchestrator (in production, use real one)
    class MockOrchestrator:
        bot_id = "test-orchestrator"
        bot_type = "orchestrator"
        active = True

        async def process_mcp_prompt(self, prompt, context):
            return {
                "success": True,
                "operation_id": "test-op-001",
                "result": {
                    "total_subtasks": 2,
                    "successful": 2,
                    "failed": 0,
                    "overall_success": True
                }
            }

        def get_active_operations(self):
            return []

    orchestrator = MockOrchestrator()

    # Send prompt
    result = await handle_prompt(
        prompt="Add a quest to collect 5 gold coins",
        context={"priority": "medium"},
        orchestrator=orchestrator
    )

    logger.info(f"Prompt result: {result}")


async def example_error_spawning():
    """
    Example: Force spawn an error for testing.
    """
    logger.info("Example: Error spawning...")

    from engine.boundaries.boundary import ErrorBoundary
    from engine.boundaries.contract import Contract
    from engine.boundaries.validator import Validator
    from mcp_server.tools.error_boundaries import force_spawn_error

    # Create boundary registry and add a test boundary
    registry = BoundaryRegistry()
    world = World()

    # Create a test boundary
    test_boundary = ErrorBoundary(
        name="test",
        contract=Contract(provides=["test"], requires=[]),
        validator=Validator(),
        guardian_bot="test-bot"
    )

    registry.register_boundary(test_boundary)

    # Force spawn an error
    result = force_spawn_error(
        boundary_name="test",
        error_type="validation",
        severity="medium",
        boundary_registry=registry,
        world=world
    )

    logger.info(f"Error spawn result: {result}")
    logger.info(f"Boundary health after error: {test_boundary.health}")


if __name__ == "__main__":
    # Choose which example to run:

    # 1. Full integration (requires game engine running)
    # asyncio.run(main())

    # 2. Test tools directly
    # asyncio.run(test_tools_directly())

    # 3. Test prompt workflow
    # asyncio.run(example_prompt_workflow())

    # 4. Test error spawning
    asyncio.run(example_error_spawning())
