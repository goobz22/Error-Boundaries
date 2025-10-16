"""
Main entry point for Error Boundaries game.

This module initializes all systems and starts the game engine.
It also manages the bot orchestrator and MCP server in background threads.
"""

import sys
import logging
import argparse
import threading
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from engine.core import GameEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Config.ROOT_DIR / "error_boundaries.log")
    ]
)

logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Error Boundaries - A Self-Improving RPG")

    parser.add_argument(
        "--no-bots",
        action="store_true",
        help="Disable AI bot system"
    )

    parser.add_argument(
        "--no-mcp",
        action="store_true",
        help="Disable MCP server"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )

    parser.add_argument(
        "--fps",
        type=int,
        default=Config.FPS,
        help=f"Target FPS (default: {Config.FPS})"
    )

    parser.add_argument(
        "--width",
        type=int,
        default=Config.WINDOW_WIDTH,
        help=f"Window width (default: {Config.WINDOW_WIDTH})"
    )

    parser.add_argument(
        "--height",
        type=int,
        default=Config.WINDOW_HEIGHT,
        help=f"Window height (default: {Config.WINDOW_HEIGHT})"
    )

    parser.add_argument(
        "--fullscreen",
        action="store_true",
        help="Start in fullscreen mode"
    )

    return parser.parse_args()


def initialize_bot_system():
    """
    Initialize the bot orchestrator and specialist bots.

    Returns:
        Orchestrator instance or None if disabled/failed
    """
    if not Config.ENABLE_BOTS:
        logger.info("Bot system disabled by configuration")
        return None

    try:
        logger.info("Initializing bot system...")

        # Import bot modules (only when needed to avoid import errors without API keys)
        from bots.core.orchestrator import OrchestratorBot
        from bots.core.task_queue import TaskQueue
        from bots.knowledge.knowledge_base import KnowledgeBase
        from bots.tools.engine_api import EngineAPI
        from bots.core.communication import MessageBus
        from bots.core.llm_manager import get_llm_manager

        # Import specialist bots
        from bots.specialists import (
            RenderingBot,
            MechanicsBot,
            StoryBot,
            DataBot,
            TestingBot,
            AssetBot
        )

        # Initialize LLM Manager (handles OpenAI/Anthropic with fallback)
        llm_manager = get_llm_manager()
        logger.info(f"LLM Manager initialized: {llm_manager.get_info()}")

        # Initialize supporting systems
        task_queue = TaskQueue()
        knowledge_base = KnowledgeBase(
            data_dir=str(Config.KNOWLEDGE_DB_PATH)
        )
        message_bus = MessageBus()

        # Initialize EngineAPI with references to supporting systems
        engine_api = EngineAPI(
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            message_bus=message_bus
        )

        # Initialize orchestrator
        orchestrator = OrchestratorBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Initialize specialist bots
        logger.info("Initializing specialist bots...")

        rendering_bot = RenderingBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        mechanics_bot = MechanicsBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        story_bot = StoryBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        data_bot = DataBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        testing_bot = TestingBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        asset_bot = AssetBot(
            llm=llm_manager,
            tools=[],
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        specialist_bots = [
            rendering_bot,
            mechanics_bot,
            story_bot,
            data_bot,
            testing_bot,
            asset_bot
        ]

        logger.info(f"Initialized {len(specialist_bots)} specialist bots")

        # Start worker threads for each specialist bot
        logger.info("Starting specialist bot workers...")
        for bot in specialist_bots:
            bot.start_worker()
            logger.info(f"  - {bot.bot_id} worker started")

        # Create bot lookup dictionary
        bots_dict = {
            "rendering": rendering_bot,
            "mechanics": mechanics_bot,
            "story": story_bot,
            "data": data_bot,
            "testing": testing_bot,
            "asset": asset_bot
        }

        logger.info("Bot system initialized successfully")
        return orchestrator, engine_api, bots_dict, task_queue, knowledge_base, message_bus

    except Exception as e:
        logger.error(f"Failed to initialize bot system: {e}", exc_info=True)
        return None, None, None, None, None, None


def initialize_mcp_server():
    """
    Initialize the MCP server.

    Returns:
        MCP server instance or None if disabled/failed
    """
    if not Config.ENABLE_MCP:
        logger.info("MCP server disabled by configuration")
        return None

    try:
        logger.info("Initializing MCP server...")

        # Import MCP server
        sys.path.insert(0, str(Path(__file__).parent / "mcp_server"))
        from server import ErrorBoundariesMCP

        # Create MCP server instance
        mcp_server = ErrorBoundariesMCP()
        logger.info("MCP server initialized successfully")

        return mcp_server

    except Exception as e:
        logger.error(f"Failed to initialize MCP server: {e}", exc_info=True)
        return None


def run_bot_orchestrator(orchestrator):
    """
    Run the bot orchestrator in a background thread.

    Args:
        orchestrator: OrchestratorBot instance
    """
    if not orchestrator:
        return

    logger.info("Starting bot orchestrator thread...")

    try:
        # Start orchestrator event loop
        # orchestrator.run()
        logger.info("Bot orchestrator running")
    except Exception as e:
        logger.error(f"Bot orchestrator error: {e}", exc_info=True)


def run_mcp_server(mcp_server, orchestrator, engine_api, engine):
    """
    Run the MCP server in a background thread.

    Args:
        mcp_server: MCP server instance
        orchestrator: Orchestrator bot
        engine_api: Engine API
        engine: Game engine instance
    """
    if not mcp_server:
        return

    logger.info("Starting MCP server thread...")

    try:
        import asyncio

        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        # Initialize MCP server with engine components
        logger.info("Connecting MCP server to engine components...")
        loop.run_until_complete(
            mcp_server.initialize_engine(
                world=engine.world,
                boundary_registry=engine.boundary_registry,
                knowledge_base=engine_api.knowledge_base if hasattr(engine_api, 'knowledge_base') else None,
                orchestrator=orchestrator,
                engine_api=engine_api,
                task_queue=engine_api.task_queue if hasattr(engine_api, 'task_queue') else None,
                message_bus=engine_api.message_bus if hasattr(engine_api, 'message_bus') else None
            )
        )
        logger.info("MCP server connected to engine")

        # Run MCP server (this blocks until server stops)
        logger.info("MCP server listening on stdio...")
        loop.run_until_complete(mcp_server.run())

    except Exception as e:
        logger.error(f"MCP server error: {e}", exc_info=True)
    finally:
        loop.close()


def main():
    """Main entry point."""
    # Parse arguments
    args = parse_args()

    # Apply command line overrides to config
    if args.debug:
        Config.DEBUG_MODE = True
        logging.getLogger().setLevel(logging.DEBUG)

    if args.no_bots:
        Config.ENABLE_BOTS = False

    if args.no_mcp:
        Config.ENABLE_MCP = False

    Config.FPS = args.fps
    Config.WINDOW_WIDTH = args.width
    Config.WINDOW_HEIGHT = args.height
    Config.FULLSCREEN = args.fullscreen

    # Print banner
    logger.info("=" * 60)
    logger.info("Error Boundaries - A Self-Improving RPG")
    logger.info("=" * 60)

    # Create necessary directories
    Config.create_directories()

    # Validate configuration
    if not Config.validate():
        logger.error("Configuration validation failed!")
        return 1

    # Print configuration
    if Config.DEBUG_MODE:
        Config.print_config()

    # Initialize bot system
    orchestrator = None
    engine_api = None
    bots_dict = None
    task_queue = None
    knowledge_base = None
    message_bus = None
    if Config.ENABLE_BOTS:
        orchestrator, engine_api, bots_dict, task_queue, knowledge_base, message_bus = initialize_bot_system()

    # Initialize MCP server
    mcp_server = None
    if Config.ENABLE_MCP:
        mcp_server = initialize_mcp_server()

    # Start bot orchestrator thread
    bot_thread = None
    if orchestrator:
        bot_thread = threading.Thread(
            target=run_bot_orchestrator,
            args=(orchestrator,),
            daemon=True,
            name="BotOrchestrator"
        )
        bot_thread.start()

    # Initialize game engine (pass orchestrator for command prompt integration)
    logger.info("Initializing game engine...")
    engine = GameEngine(Config, orchestrator=orchestrator)

    if not engine.initialize():
        logger.error("Failed to initialize game engine!")
        return 1

    # Connect EngineAPI to the actual game engine (if bots are enabled)
    if orchestrator:
        engine_api.connect_to_engine(engine)
        logger.info("EngineAPI connected to game engine")

    # Start HTTP API server for Claude Code integration
    http_server = None
    if orchestrator and bots_dict:
        try:
            from bots.api.http_server import BotHTTPServer

            http_server = BotHTTPServer(port=5555)
            http_server.connect_bots(
                orchestrator=orchestrator,
                bots=bots_dict,
                engine_api=engine_api,
                world=engine.world
            )
            http_server.start()
            logger.info("HTTP API server started for Claude Code orchestration")
        except Exception as e:
            logger.error(f"Failed to start HTTP API server: {e}", exc_info=True)

    # Start MCP server thread (after engine is initialized so we can pass it)
    mcp_thread = None
    if mcp_server and orchestrator and engine_api:
        mcp_thread = threading.Thread(
            target=run_mcp_server,
            args=(mcp_server, orchestrator, engine_api, engine),
            daemon=True,
            name="MCPServer"
        )
        mcp_thread.start()
        logger.info("MCP server thread started")

    # Spawn player
    logger.info("Spawning player...")
    player_id = engine.spawn_player()

    # Run game (blocking call)
    logger.info("Starting game...")
    try:
        engine.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Game error: {e}", exc_info=True)
        return 1
    finally:
        # Cleanup
        logger.info("Cleaning up...")
        engine.shutdown()

        # Wait for background threads to finish (with timeout)
        if bot_thread and bot_thread.is_alive():
            logger.info("Waiting for bot thread to finish...")
            bot_thread.join(timeout=2.0)

        if mcp_thread and mcp_thread.is_alive():
            logger.info("Waiting for MCP thread to finish...")
            mcp_thread.join(timeout=2.0)

    logger.info("Game exited successfully")
    return 0


if __name__ == "__main__":
    sys.exit(main())
