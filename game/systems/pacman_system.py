"""
Pac-Man Game System
Integrates Pac-Man into the ECS engine
"""

import pygame
import logging
from game.pacman_game import PacManGame, Direction

logger = logging.getLogger(__name__)


class PacManSystem:
    """System that runs the Pac-Man game"""

    def __init__(self):
        self.game = PacManGame()
        self.move_timer = 0.0
        self.move_interval = 0.15  # Move every 150ms
        self.enabled = True
        self.current_direction = None
        logger.info("PacManSystem initialized")

    def initialize(self, world):
        """Initialize system (required by engine)"""
        pass

    def update(self, world, dt: float):
        """Update Pac-Man game"""
        # Handle input - check which direction is being pressed
        keys = pygame.key.get_pressed()

        # Set direction based on key presses (last pressed takes priority)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.current_direction = Direction.UP
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.current_direction = Direction.DOWN
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.current_direction = Direction.LEFT
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.current_direction = Direction.RIGHT

        # Handle restart
        if keys[pygame.K_r]:
            self.game = PacManGame()
            self.current_direction = None

        # Update game logic
        # Check if game needs keys/mouse (like Brick Attack) or just dt (like Pac-Man)
        import inspect
        sig = inspect.signature(self.game.update)
        if len(sig.parameters) >= 3:
            # Game needs keys and mouse_pos (e.g., BrickAttackGame)
            # Convert pygame keys to dict format
            keys_dict = {key: keys[key] for key in [
                pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s,
                pygame.K_SPACE, pygame.K_r
            ]}
            mouse_pos = pygame.mouse.get_pos()
            self.game.update(dt, keys_dict, mouse_pos)
        else:
            # Game only needs dt (e.g., PacManGame)
            self.game.update(dt)

        # Handle continuous movement and ghost movement on timer
        self.move_timer += dt
        if self.move_timer >= self.move_interval:
            self.move_timer = 0.0

            # Move Pac-Man in current direction if one is set
            if self.current_direction:
                self.game.move_pacman(self.current_direction)

            # Move ghosts
            self.game.move_ghosts()
            self.game.check_collisions()

    def shutdown(self):
        """Shutdown system"""
        pass

    def get_priority(self) -> int:
        """Get system priority"""
        return 5  # Run early
