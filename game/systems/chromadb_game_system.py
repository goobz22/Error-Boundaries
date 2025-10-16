"""
ChromaDB Game System
Generic system for running any game loaded from ChromaDB
"""

import pygame
import logging
import inspect

logger = logging.getLogger(__name__)


class ChromaDBGameSystem:
    """Generic system that can run any game from ChromaDB"""

    def __init__(self):
        self.game = None
        self.enabled = True
        logger.info("ChromaDBGameSystem initialized")

    def initialize(self, world):
        """Initialize system (required by engine)"""
        pass

    def set_game(self, game_instance):
        """Set the current game instance"""
        self.game = game_instance
        logger.info(f"Game instance set: {type(game_instance).__name__}")

    def update(self, world, dt: float):
        """Update current game"""
        if not self.game:
            return

        # Get input state
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()

        # Check what parameters the game's update method needs
        try:
            sig = inspect.signature(self.game.update)
            param_count = len(sig.parameters)

            if param_count >= 3:
                # Game needs dt, keys, and mouse_pos (e.g., BrickAttackGame)
                keys_dict = {key: keys[key] for key in [
                    pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                    pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s,
                    pygame.K_SPACE, pygame.K_r
                ]}
                self.game.update(dt, keys_dict, mouse_pos)
            elif param_count == 1:
                # Game only needs dt (e.g., PacManGame with internal input handling)
                self.game.update(dt)

                # Check if game has Pac-Man specific methods (for backwards compatibility)
                if hasattr(self.game, 'move_pacman') and hasattr(self.game, 'move_ghosts'):
                    # This is Pac-Man, handle its specific input
                    from game.pacman_game import Direction

                    # Handle direction input
                    direction = None
                    if keys[pygame.K_UP] or keys[pygame.K_w]:
                        direction = Direction.UP
                    elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                        direction = Direction.DOWN
                    elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                        direction = Direction.LEFT
                    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                        direction = Direction.RIGHT

                    # Move every frame for smoother movement
                    if direction:
                        self.game.move_pacman(direction)

                    # Move ghosts and check collisions
                    self.game.move_ghosts()
                    self.game.check_collisions()
            else:
                # Unknown signature, just call with dt
                self.game.update(dt)

        except Exception as e:
            logger.error(f"Error updating game: {e}")

    def render(self, screen):
        """Render the current game"""
        if self.game and hasattr(self.game, 'render'):
            self.game.render(screen)

    def shutdown(self):
        """Shutdown system"""
        pass

    def get_priority(self) -> int:
        """Get system priority"""
        return 5  # Run early
