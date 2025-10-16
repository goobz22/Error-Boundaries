"""
Abstract renderer interface for the Error Boundaries game engine.

This module defines the base renderer interface that all rendering implementations
must follow. This allows for multiple rendering backends (Pygame, OpenGL, etc.)
"""

from abc import ABC, abstractmethod
from typing import Tuple, Optional, Any


class Renderer(ABC):
    """Abstract base class for all renderer implementations."""

    @abstractmethod
    def initialize(self, width: int, height: int, title: str, fullscreen: bool = False) -> bool:
        """
        Initialize the renderer and create the window.

        Args:
            width: Window width in pixels
            height: Window height in pixels
            title: Window title
            fullscreen: Whether to start in fullscreen mode

        Returns:
            True if initialization succeeded, False otherwise
        """
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Clean up renderer resources."""
        pass

    @abstractmethod
    def clear(self, color: Tuple[int, int, int, int] = (0, 0, 0, 255)) -> None:
        """
        Clear the screen with the given color.

        Args:
            color: RGBA color tuple (0-255 for each component)
        """
        pass

    @abstractmethod
    def present(self) -> None:
        """Present the rendered frame (flip buffers)."""
        pass

    @abstractmethod
    def draw_sprite(
        self,
        sprite_name: str,
        position: Tuple[float, float],
        rotation: float = 0.0,
        scale: Tuple[float, float] = (1.0, 1.0),
        tint: Optional[Tuple[int, int, int, int]] = None,
        flip_x: bool = False,
        flip_y: bool = False,
        origin: Tuple[float, float] = (0.5, 0.5)
    ) -> None:
        """
        Draw a sprite at the given position.

        Args:
            sprite_name: Name/path of the sprite to draw
            position: (x, y) position in world coordinates
            rotation: Rotation angle in degrees
            scale: (x, y) scale factors
            tint: Optional RGBA color tint
            flip_x: Whether to flip horizontally
            flip_y: Whether to flip vertically
            origin: Normalized origin point (0-1, where 0.5,0.5 is center)
        """
        pass

    @abstractmethod
    def draw_rect(
        self,
        rect: Tuple[float, float, float, float],
        color: Tuple[int, int, int, int],
        filled: bool = True,
        width: int = 1
    ) -> None:
        """
        Draw a rectangle.

        Args:
            rect: (x, y, width, height) in world coordinates
            color: RGBA color tuple
            filled: Whether to fill the rectangle
            width: Line width if not filled
        """
        pass

    @abstractmethod
    def draw_text(
        self,
        text: str,
        position: Tuple[float, float],
        font_name: Optional[str] = None,
        font_size: int = 24,
        color: Tuple[int, int, int, int] = (255, 255, 255, 255),
        align: str = "left"
    ) -> None:
        """
        Draw text at the given position.

        Args:
            text: Text string to draw
            position: (x, y) position in world coordinates
            font_name: Font name or path (None for default)
            font_size: Font size in points
            color: RGBA color tuple
            align: Text alignment ("left", "center", "right")
        """
        pass

    @abstractmethod
    def get_window_size(self) -> Tuple[int, int]:
        """
        Get the current window size.

        Returns:
            (width, height) tuple
        """
        pass

    @abstractmethod
    def set_window_size(self, width: int, height: int) -> None:
        """
        Set the window size.

        Args:
            width: New window width
            height: New window height
        """
        pass

    @abstractmethod
    def toggle_fullscreen(self) -> None:
        """Toggle between fullscreen and windowed mode."""
        pass

    @abstractmethod
    def get_sprite_size(self, sprite_name: str) -> Optional[Tuple[int, int]]:
        """
        Get the size of a sprite.

        Args:
            sprite_name: Name/path of the sprite

        Returns:
            (width, height) tuple or None if sprite not found
        """
        pass
