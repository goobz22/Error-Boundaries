"""
Game Engine - Main integration layer for Error Boundaries.

This module wires together all subsystems and provides the main game loop.
"""

import pygame
import time
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path

from engine.ecs import World, System
from engine.core.event_bus import get_event_bus, EventBus
from engine.subsystems.rendering import PygameRenderer
from engine.subsystems.pause_menu import PauseMenu, MenuItem
from engine.subsystems.game_selector import GameSelector
from engine.storage.game_storage import GameStorage
from engine.boundaries import ErrorBoundary, BoundaryRegistry, Contract, Validator
from engine.gameplay.entity_factory import EntityFactory

# Import game systems
from game.systems import (
    InputSystem,
    AISystem,
    PhysicsSystem,
    GameplaySystem,
    QuestSystem,
    CombatSystem,
    InventorySystem,
    ProgressionSystem,
    BugFixingSystem,
    RenderingSystem,
    UISystem,
    CommandPromptSystem,
)
from game.systems.chromadb_game_system import ChromaDBGameSystem

logger = logging.getLogger(__name__)


class GameEngine:
    """
    Main game engine that orchestrates all systems and subsystems.

    The engine:
    - Initializes all subsystems (renderer, audio, input, etc.)
    - Creates and manages the ECS world
    - Registers and updates all systems
    - Sets up error boundaries
    - Runs the main game loop
    """

    def __init__(self, config: Any, orchestrator=None):
        """
        Initialize the game engine.

        Args:
            config: Configuration object with all game settings
            orchestrator: Bot orchestrator instance (optional)
        """
        self.config = config
        self.orchestrator = orchestrator
        self.running = False
        self.paused = False
        self.clock = pygame.time.Clock()
        self.target_fps = config.FPS

        # Core components
        self.world: Optional[World] = None
        self.event_bus: Optional[EventBus] = None
        self.renderer: Optional[PygameRenderer] = None
        self.entity_factory: Optional[EntityFactory] = None
        self.boundary_registry: Optional[BoundaryRegistry] = None
        self.pause_menu: Optional[PauseMenu] = None
        self.game_selector: Optional[GameSelector] = None
        self.current_game: str = "pacman"  # Current active game

        # Systems
        self.systems: List[System] = []
        self.systems_by_name: Dict[str, System] = {}

        # Command prompt system (special handling for input)
        self.command_prompt_system: Optional[CommandPromptSystem] = None

        # ChromaDB game system (runs current game from database)
        self.game_system: Optional[ChromaDBGameSystem] = None

        # Performance tracking
        self.frame_count = 0
        self.total_time = 0.0
        self.avg_fps = 0.0

        logger.info("GameEngine initialized")

    def initialize(self) -> bool:
        """
        Initialize all engine subsystems.

        Returns:
            True if initialization successful, False otherwise
        """
        logger.info("Initializing GameEngine...")

        try:
            # Initialize event bus
            self.event_bus = get_event_bus()
            logger.info("Event bus initialized")

            # Initialize renderer
            self.renderer = PygameRenderer()
            if not self.renderer.initialize(
                width=self.config.WINDOW_WIDTH,
                height=self.config.WINDOW_HEIGHT,
                title=self.config.WINDOW_TITLE,
                fullscreen=self.config.FULLSCREEN
            ):
                logger.error("Failed to initialize renderer")
                return False
            logger.info("Renderer initialized")

            # Set camera to center
            self.renderer.set_camera((0, 0), 1.0)

            # Initialize pause menu
            self.pause_menu = PauseMenu()
            self.pause_menu.initialize()
            logger.info("Pause menu initialized")

            # Initialize game storage
            self.game_storage = GameStorage()
            logger.info("Game storage initialized")

            # Initialize game selector with ChromaDB support
            self.game_selector = GameSelector(game_storage=self.game_storage)
            self.game_selector.initialize()
            self.game_selector.set_game_switch_callback(self._on_game_loaded)
            logger.info("Game selector initialized with ChromaDB")

            # Initialize ECS world
            self.world = World()
            logger.info("ECS World initialized")

            # Initialize entity factory
            template_dir = str(self.config.TEMPLATES_DIR)
            self.entity_factory = EntityFactory(template_dir)
            logger.info("Entity factory initialized")

            # Initialize error boundaries
            self.boundary_registry = BoundaryRegistry()
            self._setup_boundaries()
            logger.info("Error boundaries initialized")

            # Initialize systems
            self._initialize_systems()
            logger.info("All systems initialized")

            logger.info("GameEngine initialization complete!")
            return True

        except Exception as e:
            logger.error(f"Failed to initialize GameEngine: {e}", exc_info=True)
            return False

    def _setup_boundaries(self) -> None:
        """Create and register all error boundaries."""
        logger.info("Setting up error boundaries...")

        # Import specialized validators
        from engine.boundaries import (
            RenderingValidator,
            MechanicsValidator,
            StoryValidator,
            DataValidator
        )

        # Rendering boundary
        rendering_contract = Contract(
            name="rendering_contract",
            invariants={
                "fps_acceptable": "FPS must be above 10",
                "entities_renderable": "No render errors should occur",
            },
            metadata={"description": "Contract for rendering subsystem"}
        )
        rendering_validator = RenderingValidator()
        rendering_boundary = ErrorBoundary(
            name="rendering",
            contract=rendering_contract,
            validator=rendering_validator,
            guardian_bot="rendering-bot-001"
        )
        self.boundary_registry.register_boundary(rendering_boundary)

        # Mechanics boundary
        mechanics_contract = Contract(
            name="mechanics_contract",
            invariants={
                "physics_stable": "Physics system must be stable",
                "collision_valid": "Collision detection must be valid",
            },
            metadata={"description": "Contract for game mechanics"}
        )
        mechanics_validator = MechanicsValidator()
        mechanics_boundary = ErrorBoundary(
            name="mechanics",
            contract=mechanics_contract,
            validator=mechanics_validator,
            guardian_bot="mechanics-bot-001"
        )
        self.boundary_registry.register_boundary(mechanics_boundary)

        # Story boundary
        story_contract = Contract(
            name="story_contract",
            invariants={
                "dialogue_valid": "Dialogue system must be valid",
                "quest_valid": "Quest system must be valid",
            },
            metadata={"description": "Contract for story and dialogue"}
        )
        story_validator = StoryValidator()
        story_boundary = ErrorBoundary(
            name="story",
            contract=story_contract,
            validator=story_validator,
            guardian_bot="story-bot-001"
        )
        self.boundary_registry.register_boundary(story_boundary)

        # Data boundary
        data_contract = Contract(
            name="data_contract",
            invariants={
                "save_valid": "Save operations must succeed",
                "load_valid": "Load operations must succeed",
            },
            metadata={"description": "Contract for data integrity"}
        )
        data_validator = DataValidator()
        data_boundary = ErrorBoundary(
            name="data",
            contract=data_contract,
            validator=data_validator,
            guardian_bot="data-bot-001"
        )
        self.boundary_registry.register_boundary(data_boundary)

        logger.info(f"Registered {len(self.boundary_registry.get_all_boundaries())} error boundaries")

    def _on_game_loaded(self, game_id: str, game_instance: Any) -> None:
        """
        Callback when a game is loaded from ChromaDB.

        Args:
            game_id: ID of the loaded game
            game_instance: Instantiated game object
        """
        logger.info(f"Game loaded from ChromaDB: {game_id}")
        self.current_game = game_id

        # Update the game system with the new game instance
        if self.game_system:
            self.game_system.set_game(game_instance)
            logger.info(f"Game system updated with {game_id} instance")

        # If pause menu is open, close it
        if self.pause_menu and self.pause_menu.is_open:
            self.pause_menu.close()
            self.paused = False

    def _initialize_systems(self) -> None:
        """Initialize all game systems in correct order."""
        logger.info("Initializing systems...")

        # Create generic ChromaDB game system
        self.game_system = ChromaDBGameSystem()

        # Create systems in priority order
        systems = [
            self.game_system,        # Priority 5 - ChromaDB games!
            InputSystem(),           # Priority 0
            AISystem(),              # Priority 10
            PhysicsSystem(),         # Priority 20
            GameplaySystem(),        # Priority 30
            QuestSystem(),           # Priority 40
            CombatSystem(),          # Priority 50
            InventorySystem(),       # Priority 60
            ProgressionSystem(),     # Priority 70
            BugFixingSystem(),       # Priority 80
            RenderingSystem(self.renderer),  # Priority 90
            UISystem(self.renderer), # Priority 100
        ]

        # Create command prompt system (priority 110)
        self.command_prompt_system = CommandPromptSystem(self.orchestrator)
        self.command_prompt_system.initialize(self.renderer)
        systems.append(self.command_prompt_system)

        # Sort by priority
        def get_system_priority(s):
            if hasattr(s, 'get_priority'):
                return s.get_priority()
            elif hasattr(s, 'priority'):
                return s.priority
            else:
                return 100  # Default priority

        systems.sort(key=get_system_priority)

        # Initialize each system
        for system in systems:
            if system != self.command_prompt_system:  # Already initialized
                system.initialize(self.world)
            self.systems.append(system)
            self.systems_by_name[system.__class__.__name__] = system
            logger.info(f"  - {system.__class__.__name__} (priority {get_system_priority(system)})")

        # Connect InputSystem to CommandPromptSystem so it can check if prompt is open
        input_system = self.systems_by_name.get("InputSystem")
        if input_system and self.command_prompt_system:
            input_system.command_prompt_system = self.command_prompt_system
            logger.info("InputSystem connected to CommandPromptSystem")

        logger.info(f"Initialized {len(self.systems)} systems")

    def run(self) -> None:
        """
        Run the main game loop.

        This is a blocking call that runs until the game exits.
        """
        logger.info("Starting game loop...")
        self.running = True
        last_time = time.time()

        while self.running:
            # Calculate delta time
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time

            # Cap delta time to prevent spiral of death
            dt = min(dt, 0.1)

            # Handle events
            self._handle_events()

            # Clear screen BEFORE systems draw
            if self.renderer:
                self.renderer.clear((0, 0, 0, 255))  # Black background for Pac-Man

            # Update game (unless paused) - systems draw here
            if not self.paused:
                self._update(dt)

            # Always render current game (even when paused)
            if self.game_system and self.renderer:
                self.game_system.render(self.renderer.screen)

            # Render game selector (always visible in upper right)
            if self.game_selector and self.renderer:
                self.game_selector.render(self.renderer.screen)

            # Render pause menu on top of everything if open
            if self.pause_menu and self.pause_menu.is_open and self.renderer:
                self.pause_menu.render(self.renderer.screen)

            # Present the frame
            self._render()

            # Update performance metrics
            self.frame_count += 1
            self.total_time += dt
            if self.frame_count % 60 == 0:
                self.avg_fps = 60.0 / self.total_time if self.total_time > 0 else 0
                self.total_time = 0.0

            # Cap framerate
            self.clock.tick(self.target_fps)

        logger.info("Game loop ended")

    def _handle_events(self) -> None:
        """Handle pygame events."""
        for event in pygame.event.get():
            # Let pause menu handle events first if open
            handled = False
            if self.pause_menu and self.pause_menu.is_open:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    handled = self.pause_menu.handle_mouse_click(event.pos, self.renderer.get_window_size())
                elif event.type == pygame.MOUSEMOTION:
                    handled = self.pause_menu.handle_mouse_motion(event.pos, self.renderer.get_window_size())
                elif event.type == pygame.KEYDOWN:
                    handled = self.pause_menu.handle_key_press(event)

            # If pause menu handled it, skip default handling
            if handled:
                continue

            # Let game selector handle events (always visible)
            if self.game_selector and not handled:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    handled = self.game_selector.handle_mouse_click(event.pos, self.renderer.get_window_size())
                elif event.type == pygame.MOUSEMOTION:
                    self.game_selector.handle_mouse_motion(event.pos, self.renderer.get_window_size())

            # If game selector handled it, skip default handling
            if handled:
                continue

            # Let command prompt system handle events second
            if self.command_prompt_system and not self.pause_menu.is_open:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    handled = self.command_prompt_system.handle_mouse_click(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    self.command_prompt_system.handle_mouse_motion(event.pos)
                elif event.type == pygame.KEYDOWN:
                    handled = self.command_prompt_system.handle_key_press(event)

            # If command prompt handled it, skip default handling
            if handled:
                continue

            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.VIDEORESIZE:
                # Handle window resize
                if self.renderer:
                    self.renderer.set_window_size(event.w, event.h)
                    logger.info(f"Window resized to {event.w}x{event.h}")

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # Toggle pause menu instead of quitting
                    if not (self.command_prompt_system and self.command_prompt_system.is_open):
                        self._toggle_pause_menu()
                elif event.key == pygame.K_F1:
                    # Toggle debug UI
                    ui_system = self.systems_by_name.get("UISystem")
                    if ui_system:
                        ui_system.toggle_debug()
                elif event.key == pygame.K_PAUSE or event.key == pygame.K_p:
                    self.paused = not self.paused
                    logger.info(f"Game {'paused' if self.paused else 'resumed'}")

    def _toggle_pause_menu(self) -> None:
        """Toggle the pause menu open/closed."""
        if not self.pause_menu:
            return

        if self.pause_menu.is_open:
            # Close pause menu and resume game
            self.pause_menu.close()
            self.paused = False
            logger.info("Pause menu closed - game resumed")
        else:
            # Open pause menu and pause game
            menu_items = [
                MenuItem("Resume", self._resume_game, pygame.K_r),
                MenuItem("Restart Game", self._restart_pacman, pygame.K_n),
                MenuItem("Quit to Desktop", self._quit_game, pygame.K_q),
            ]
            self.pause_menu.open(menu_items)
            self.paused = True
            logger.info("Pause menu opened - game paused")

    def _resume_game(self) -> None:
        """Resume game from pause menu."""
        if self.pause_menu:
            self.pause_menu.close()
        self.paused = False
        logger.info("Game resumed")

    def _restart_pacman(self) -> None:
        """Restart current game from ChromaDB."""
        if self.game_system and self.game_storage:
            try:
                # Reload the current game from ChromaDB
                game_data = self.game_storage.load_game(self.current_game)

                if game_data:
                    # Execute the game code
                    code = game_data['code']
                    namespace = {}
                    exec(code, namespace)

                    # Find and instantiate the game class
                    game_class = None
                    for name, obj in namespace.items():
                        if isinstance(obj, type) and name.endswith('Game'):
                            game_class = obj
                            break

                    if game_class:
                        self.game_system.set_game(game_class())
                        logger.info(f"Game '{self.current_game}' restarted from ChromaDB")
                    else:
                        logger.error(f"No game class found in '{self.current_game}'")
                else:
                    logger.error(f"Failed to load game '{self.current_game}' from ChromaDB")
            except Exception as e:
                logger.error(f"Error restarting game: {e}", exc_info=True)

        if self.pause_menu:
            self.pause_menu.close()
        self.paused = False

    def _quit_game(self) -> None:
        """Quit the game."""
        self.running = False
        logger.info("Quitting game from pause menu")

    def _update(self, dt: float) -> None:
        """
        Update all systems.

        Args:
            dt: Delta time in seconds
        """
        # Update all enabled systems
        for system in self.systems:
            if system.enabled:
                try:
                    # Command prompt system needs renderer
                    if system == self.command_prompt_system:
                        system.update(dt, self.world, self.renderer)
                    else:
                        system.update(self.world, dt)
                except Exception as e:
                    logger.error(f"Error in {system.__class__.__name__}.update(): {e}", exc_info=True)
                    # TODO: Report to appropriate error boundary

        # Process event queue
        if self.event_bus:
            self.event_bus.process_events()

    def _render(self) -> None:
        """Render the frame."""
        if not self.renderer:
            return

        # Systems have already drawn during update()
        # Just present the frame
        self.renderer.present()

    def shutdown(self) -> None:
        """Clean up and shut down the engine."""
        logger.info("Shutting down GameEngine...")

        # Shutdown systems
        for system in reversed(self.systems):
            try:
                system.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down {system.__class__.__name__}: {e}")

        # Shutdown subsystems
        if self.renderer:
            self.renderer.shutdown()

        # Clear world
        if self.world:
            self.world.clear()

        logger.info("GameEngine shutdown complete")

    def hot_reload(self, changes: Dict[str, Any]) -> None:
        """
        Handle hot reload when bots make changes.

        Args:
            changes: Dictionary describing what changed
        """
        logger.info(f"Hot reload triggered: {changes}")

        # TODO: Implement hot reload logic
        # - Reload modified systems
        # - Reload modified components
        # - Reload modified entities
        # - Preserve game state where possible

        logger.warning("Hot reload not yet implemented")

    def get_system(self, system_name: str) -> Optional[System]:
        """
        Get a system by name.

        Args:
            system_name: Name of the system class

        Returns:
            System instance or None if not found
        """
        return self.systems_by_name.get(system_name)

    def spawn_player(self, x: float = None, y: float = None) -> str:
        """
        Spawn the player entity.

        Args:
            x: Starting X position (uses config default if None)
            y: Starting Y position (uses config default if None)

        Returns:
            Player entity ID
        """
        if x is None:
            x = self.config.PLAYER_START_X
        if y is None:
            y = self.config.PLAYER_START_Y

        player_id = self.entity_factory.create_player(self.world, x, y)
        logger.info(f"Player spawned at ({x}, {y}) with ID: {player_id}")

        return player_id

    def get_stats(self) -> Dict[str, Any]:
        """
        Get engine statistics.

        Returns:
            Dictionary of engine stats
        """
        return {
            "running": self.running,
            "paused": self.paused,
            "frame_count": self.frame_count,
            "avg_fps": self.avg_fps,
            "entity_count": self.world.get_entity_count() if self.world else 0,
            "system_count": len(self.systems),
            "boundary_count": len(self.boundary_registry.get_all_boundaries()) if self.boundary_registry else 0,
        }
