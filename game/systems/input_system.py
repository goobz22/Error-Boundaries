"""
Input System - Processes player input and updates entity components.
"""

import pygame
from engine.ecs import System, World, Transform, Velocity, PlayerTag
from engine.core.event_bus import get_event_bus


class InputSystem(System):
    """
    Handles player input and converts it to entity movement.

    Priority: 0 (runs first)
    """

    def __init__(self):
        super().__init__(priority=0)
        self.event_bus = get_event_bus()
        self.keys_pressed = None
        self.mouse_pos = (0, 0)
        self.mouse_buttons = (False, False, False)
        self.command_prompt_system = None  # Will be set by engine

    def update(self, world: World, dt: float) -> None:
        """Process input and update player entities."""
        # Get current input state
        self.keys_pressed = pygame.key.get_pressed()
        self.mouse_pos = pygame.mouse.get_pos()
        self.mouse_buttons = pygame.mouse.get_pressed()

        # Don't process player movement if command prompt is open
        if self.command_prompt_system and self.command_prompt_system.is_open:
            # Stop player movement when command prompt is open
            for entity_id, (player, transform, velocity) in world.query(PlayerTag, Transform, Velocity):
                velocity.vx = 0.0
                velocity.vy = 0.0
            return

        # Process player movement
        for entity_id, (player, transform, velocity) in world.query(PlayerTag, Transform, Velocity):
            # Calculate movement direction
            dx, dy = 0.0, 0.0

            if self.keys_pressed[pygame.K_w] or self.keys_pressed[pygame.K_UP]:
                dy -= 1.0
            if self.keys_pressed[pygame.K_s] or self.keys_pressed[pygame.K_DOWN]:
                dy += 1.0
            if self.keys_pressed[pygame.K_a] or self.keys_pressed[pygame.K_LEFT]:
                dx -= 1.0
            if self.keys_pressed[pygame.K_d] or self.keys_pressed[pygame.K_RIGHT]:
                dx += 1.0

            # Normalize diagonal movement
            if dx != 0 and dy != 0:
                length = (dx * dx + dy * dy) ** 0.5
                dx /= length
                dy /= length

            # Apply velocity
            velocity.vx = dx * velocity.max_speed
            velocity.vy = dy * velocity.max_speed

    def is_key_pressed(self, key: int) -> bool:
        """Check if a key is currently pressed."""
        return self.keys_pressed[key] if self.keys_pressed else False

    def is_mouse_button_pressed(self, button: int) -> bool:
        """Check if a mouse button is pressed (0=left, 1=middle, 2=right)."""
        if button < len(self.mouse_buttons):
            return self.mouse_buttons[button]
        return False
