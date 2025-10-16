"""
Vertical scrolling camera utilities for tower climbing games
"""

from typing import Tuple


class VerticalCamera:
    """Camera that follows the player vertically with smooth scrolling"""

    def __init__(self, screen_height: int, world_start_y: int = 0):
        self.y = world_start_y
        self.target_y = world_start_y
        self.screen_height = screen_height
        self.smoothing = 0.1  # Lower = smoother, higher = more responsive

    def update(self, player_y: float, dt: float):
        """Update camera position to follow player"""
        # Target is to keep player in center of screen
        self.target_y = player_y - self.screen_height // 2

        # Smooth interpolation
        self.y += (self.target_y - self.y) * self.smoothing

    def world_to_screen(self, world_y: float) -> float:
        """Convert world Y coordinate to screen Y coordinate"""
        return world_y - self.y

    def screen_to_world(self, screen_y: float) -> float:
        """Convert screen Y coordinate to world Y coordinate"""
        return screen_y + self.y

    def is_visible(self, world_y: float, obj_height: float = 0) -> bool:
        """Check if an object at world_y is visible on screen"""
        screen_y = self.world_to_screen(world_y)
        return -obj_height <= screen_y <= self.screen_height + obj_height
