"""
Basic test for Error Boundaries game engine.

This test spawns a player entity and runs the renderer for a few seconds
to verify that the core systems are working correctly.
"""

import sys
import time
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from engine.core import GameEngine

# Configure minimal logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_basic_rendering():
    """Test basic rendering with a player entity."""
    logger.info("=" * 60)
    logger.info("Error Boundaries - Basic Rendering Test")
    logger.info("=" * 60)

    # Override config for testing
    Config.ENABLE_BOTS = False
    Config.ENABLE_MCP = False
    Config.WINDOW_WIDTH = 800
    Config.WINDOW_HEIGHT = 600
    Config.FPS = 60

    # Create directories
    Config.create_directories()

    # Initialize engine
    logger.info("Initializing game engine...")
    engine = GameEngine(Config)

    if not engine.initialize():
        logger.error("Failed to initialize game engine!")
        return False

    # Spawn player at center of screen
    logger.info("Spawning player...")
    player_id = engine.spawn_player(
        x=Config.WINDOW_WIDTH / 2,
        y=Config.WINDOW_HEIGHT / 2
    )

    logger.info(f"Player spawned with ID: {player_id}")
    logger.info("Press ESC to exit, or test will auto-close in 10 seconds")

    # Run for a few seconds or until user exits
    logger.info("Starting render loop...")
    start_time = time.time()
    frame_count = 0
    test_duration = 10.0  # seconds

    try:
        import pygame

        clock = pygame.time.Clock()
        running = True

        while running and (time.time() - start_time) < test_duration:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

            # Update (small timestep)
            dt = 1.0 / Config.FPS
            engine._update(dt)

            # Render
            engine._render()

            # Track frames
            frame_count += 1

            # Cap framerate
            clock.tick(Config.FPS)

        elapsed_time = time.time() - start_time
        avg_fps = frame_count / elapsed_time if elapsed_time > 0 else 0

        logger.info("=" * 60)
        logger.info("Test completed successfully!")
        logger.info(f"  Duration: {elapsed_time:.2f} seconds")
        logger.info(f"  Frames rendered: {frame_count}")
        logger.info(f"  Average FPS: {avg_fps:.2f}")
        logger.info(f"  Entity count: {engine.world.get_entity_count()}")
        logger.info("=" * 60)

        return True

    except Exception as e:
        logger.error(f"Test failed with error: {e}", exc_info=True)
        return False

    finally:
        # Cleanup
        logger.info("Shutting down...")
        engine.shutdown()


def test_entity_creation():
    """Test entity creation without rendering."""
    logger.info("\nTesting entity creation...")

    Config.ENABLE_BOTS = False
    Config.ENABLE_MCP = False

    engine = GameEngine(Config)

    if not engine.initialize():
        logger.error("Failed to initialize engine")
        return False

    try:
        # Test player creation
        player_id = engine.spawn_player(100, 100)
        assert player_id is not None, "Player ID should not be None"
        assert engine.world.entity_exists(player_id), "Player entity should exist"

        # Verify player has required components
        from engine.ecs import Transform, Renderable, Health, PlayerTag, Velocity

        assert engine.world.has_component(player_id, Transform), "Player should have Transform"
        assert engine.world.has_component(player_id, Renderable), "Player should have Renderable"
        assert engine.world.has_component(player_id, Health), "Player should have Health"
        assert engine.world.has_component(player_id, PlayerTag), "Player should have PlayerTag"
        assert engine.world.has_component(player_id, Velocity), "Player should have Velocity"

        # Get transform and verify position
        transform = engine.world.get_component(player_id, Transform)
        assert transform.x == 100, "Player X position should be 100"
        assert transform.y == 100, "Player Y position should be 100"

        logger.info("  - Player entity created successfully")
        logger.info(f"  - Player ID: {player_id}")
        logger.info(f"  - Position: ({transform.x}, {transform.y})")
        logger.info("  - All required components present")

        return True

    except AssertionError as e:
        logger.error(f"Assertion failed: {e}")
        return False
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        return False
    finally:
        engine.shutdown()


def main():
    """Run all tests."""
    logger.info("Starting Error Boundaries tests...\n")

    # Test 1: Entity creation
    if not test_entity_creation():
        logger.error("Entity creation test FAILED")
        return 1

    logger.info("Entity creation test PASSED\n")

    # Test 2: Basic rendering
    logger.info("Starting rendering test...")
    logger.info("You should see a window with a player entity.")
    logger.info("The test will run for 10 seconds or until you press ESC.\n")

    if not test_basic_rendering():
        logger.error("Rendering test FAILED")
        return 1

    logger.info("Rendering test PASSED\n")

    logger.info("=" * 60)
    logger.info("All tests PASSED!")
    logger.info("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
