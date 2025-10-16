"""
Camera system for the Error Boundaries game engine.

Handles viewport transformation, camera movement, and following targets.
"""

import math
from typing import Tuple, Optional


class Camera:
    """
    Camera for 2D world-to-screen transformation.

    The camera can follow targets smoothly, zoom in/out, and provides
    utilities for coordinate conversion.
    """

    def __init__(
        self,
        viewport_width: int,
        viewport_height: int,
        position: Tuple[float, float] = (0.0, 0.0),
        zoom: float = 1.0
    ):
        """
        Initialize the camera.

        Args:
            viewport_width: Width of the viewport in pixels
            viewport_height: Height of the viewport in pixels
            position: Initial camera position in world coordinates
            zoom: Initial zoom level (1.0 = normal, >1 = zoomed in, <1 = zoomed out)
        """
        self.position: Tuple[float, float] = position
        self.zoom: float = zoom
        self.viewport_width: int = viewport_width
        self.viewport_height: int = viewport_height

        # Camera bounds (None = unbounded)
        self.min_x: Optional[float] = None
        self.max_x: Optional[float] = None
        self.min_y: Optional[float] = None
        self.max_y: Optional[float] = None

        # Zoom limits
        self.min_zoom: float = 0.1
        self.max_zoom: float = 5.0

        # Smooth following
        self.follow_target: Optional[Tuple[float, float]] = None
        self.follow_smoothness: float = 0.1  # Lower = smoother (0-1)
        self.follow_offset: Tuple[float, float] = (0.0, 0.0)

        # Shake effect
        self.shake_amount: float = 0.0
        self.shake_decay: float = 0.9
        self.shake_offset: Tuple[float, float] = (0.0, 0.0)

    def set_position(self, x: float, y: float) -> None:
        """
        Set the camera position directly.

        Args:
            x: X position in world coordinates
            y: Y position in world coordinates
        """
        self.position = (x, y)
        self._apply_bounds()

    def move(self, dx: float, dy: float) -> None:
        """
        Move the camera by a delta.

        Args:
            dx: Change in x position
            dy: Change in y position
        """
        self.position = (self.position[0] + dx, self.position[1] + dy)
        self._apply_bounds()

    def set_zoom(self, zoom: float) -> None:
        """
        Set the zoom level.

        Args:
            zoom: Zoom level (1.0 = normal)
        """
        self.zoom = max(self.min_zoom, min(self.max_zoom, zoom))

    def adjust_zoom(self, delta: float) -> None:
        """
        Adjust zoom by a delta.

        Args:
            delta: Amount to change zoom by
        """
        self.set_zoom(self.zoom + delta)

    def set_bounds(
        self,
        min_x: Optional[float] = None,
        max_x: Optional[float] = None,
        min_y: Optional[float] = None,
        max_y: Optional[float] = None
    ) -> None:
        """
        Set camera movement bounds.

        Args:
            min_x: Minimum x coordinate (None = unbounded)
            max_x: Maximum x coordinate (None = unbounded)
            min_y: Minimum y coordinate (None = unbounded)
            max_y: Maximum y coordinate (None = unbounded)
        """
        self.min_x = min_x
        self.max_x = max_x
        self.min_y = min_y
        self.max_y = max_y
        self._apply_bounds()

    def set_zoom_limits(self, min_zoom: float, max_zoom: float) -> None:
        """
        Set zoom limits.

        Args:
            min_zoom: Minimum zoom level
            max_zoom: Maximum zoom level
        """
        self.min_zoom = min_zoom
        self.max_zoom = max_zoom
        self.zoom = max(min_zoom, min(max_zoom, self.zoom))

    def follow(
        self,
        target: Tuple[float, float],
        smoothness: float = 0.1,
        offset: Tuple[float, float] = (0.0, 0.0)
    ) -> None:
        """
        Set the camera to follow a target position.

        Args:
            target: Target position to follow
            smoothness: Follow smoothness (0-1, lower = smoother)
            offset: Offset from target position
        """
        self.follow_target = target
        self.follow_smoothness = max(0.0, min(1.0, smoothness))
        self.follow_offset = offset

    def stop_following(self) -> None:
        """Stop following the current target."""
        self.follow_target = None

    def shake(self, amount: float, decay: float = 0.9) -> None:
        """
        Apply a screen shake effect.

        Args:
            amount: Shake intensity in pixels
            decay: How fast the shake decays (0-1, higher = slower decay)
        """
        self.shake_amount = max(self.shake_amount, amount)
        self.shake_decay = max(0.0, min(1.0, decay))

    def update(self, dt: float) -> None:
        """
        Update camera state (following, shake, etc.).

        Args:
            dt: Delta time in seconds
        """
        # Update following
        if self.follow_target:
            target_x = self.follow_target[0] + self.follow_offset[0]
            target_y = self.follow_target[1] + self.follow_offset[1]

            # Smooth interpolation
            t = 1.0 - math.pow(1.0 - self.follow_smoothness, dt * 60.0)  # Frame-rate independent
            new_x = self.position[0] + (target_x - self.position[0]) * t
            new_y = self.position[1] + (target_y - self.position[1]) * t

            self.position = (new_x, new_y)
            self._apply_bounds()

        # Update shake
        if self.shake_amount > 0.01:
            import random
            angle = random.uniform(0, math.pi * 2)
            self.shake_offset = (
                math.cos(angle) * self.shake_amount,
                math.sin(angle) * self.shake_amount
            )
            self.shake_amount *= self.shake_decay
        else:
            self.shake_amount = 0.0
            self.shake_offset = (0.0, 0.0)

    def world_to_screen(self, world_pos: Tuple[float, float]) -> Tuple[float, float]:
        """
        Convert world coordinates to screen coordinates.

        Args:
            world_pos: Position in world space

        Returns:
            Position in screen space
        """
        # Apply camera transformation
        cam_x = self.position[0] + self.shake_offset[0]
        cam_y = self.position[1] + self.shake_offset[1]

        screen_x = (world_pos[0] - cam_x) * self.zoom + self.viewport_width / 2
        screen_y = (world_pos[1] - cam_y) * self.zoom + self.viewport_height / 2

        return (screen_x, screen_y)

    def screen_to_world(self, screen_pos: Tuple[float, float]) -> Tuple[float, float]:
        """
        Convert screen coordinates to world coordinates.

        Args:
            screen_pos: Position in screen space

        Returns:
            Position in world space
        """
        cam_x = self.position[0] + self.shake_offset[0]
        cam_y = self.position[1] + self.shake_offset[1]

        world_x = (screen_pos[0] - self.viewport_width / 2) / self.zoom + cam_x
        world_y = (screen_pos[1] - self.viewport_height / 2) / self.zoom + cam_y

        return (world_x, world_y)

    def get_visible_bounds(self) -> Tuple[float, float, float, float]:
        """
        Get the world-space bounds of what's currently visible.

        Returns:
            (min_x, min_y, max_x, max_y) in world coordinates
        """
        top_left = self.screen_to_world((0, 0))
        bottom_right = self.screen_to_world((self.viewport_width, self.viewport_height))

        return (
            top_left[0],
            top_left[1],
            bottom_right[0],
            bottom_right[1]
        )

    def is_visible(self, position: Tuple[float, float], margin: float = 0.0) -> bool:
        """
        Check if a world position is visible in the viewport.

        Args:
            position: World position to check
            margin: Extra margin around viewport edges

        Returns:
            True if position is visible
        """
        bounds = self.get_visible_bounds()
        return (
            bounds[0] - margin <= position[0] <= bounds[2] + margin and
            bounds[1] - margin <= position[1] <= bounds[3] + margin
        )

    def set_viewport_size(self, width: int, height: int) -> None:
        """
        Update the viewport size.

        Args:
            width: New viewport width
            height: New viewport height
        """
        self.viewport_width = width
        self.viewport_height = height

    def _apply_bounds(self) -> None:
        """Apply camera bounds to current position."""
        x, y = self.position

        # Calculate half viewport size in world coordinates
        half_width = (self.viewport_width / 2) / self.zoom
        half_height = (self.viewport_height / 2) / self.zoom

        # Apply bounds
        if self.min_x is not None:
            x = max(x, self.min_x + half_width)
        if self.max_x is not None:
            x = min(x, self.max_x - half_width)
        if self.min_y is not None:
            y = max(y, self.min_y + half_height)
        if self.max_y is not None:
            y = min(y, self.max_y - half_height)

        self.position = (x, y)

    def get_position(self) -> Tuple[float, float]:
        """
        Get the current camera position.

        Returns:
            (x, y) position in world coordinates
        """
        return self.position

    def get_zoom(self) -> float:
        """
        Get the current zoom level.

        Returns:
            Current zoom level
        """
        return self.zoom
