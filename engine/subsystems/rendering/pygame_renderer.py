"""
Pygame renderer implementation for the Error Boundaries game engine.

This module provides a concrete implementation of the Renderer interface
using the Pygame library.
"""

import pygame
import math
from typing import Tuple, Optional, Dict
from pathlib import Path

from .renderer import Renderer
from .sprite_manager import SpriteManager


class PygameRenderer(Renderer):
    """Pygame-based renderer implementation."""

    def __init__(self):
        """Initialize the Pygame renderer."""
        self.screen: Optional[pygame.Surface] = None
        self.window_size: Tuple[int, int] = (800, 600)
        self.is_fullscreen: bool = False
        self.sprite_manager: Optional[SpriteManager] = None
        self.fonts: Dict[Tuple[Optional[str], int], pygame.font.Font] = {}
        self.initialized: bool = False
        self.camera_offset: Tuple[float, float] = (0, 0)
        self.camera_zoom: float = 1.0

    def initialize(self, width: int, height: int, title: str, fullscreen: bool = False) -> bool:
        """
        Initialize Pygame and create the window.

        Args:
            width: Window width in pixels
            height: Window height in pixels
            title: Window title
            fullscreen: Whether to start in fullscreen mode

        Returns:
            True if initialization succeeded, False otherwise
        """
        try:
            # Initialize Pygame
            pygame.init()
            pygame.font.init()

            # Set window size
            self.window_size = (width, height)
            self.is_fullscreen = fullscreen

            # Create window with RESIZABLE flag
            flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE
            if fullscreen:
                flags |= pygame.FULLSCREEN

            self.screen = pygame.display.set_mode(self.window_size, flags)
            pygame.display.set_caption(title)

            # Initialize sprite manager
            self.sprite_manager = SpriteManager()

            self.initialized = True
            return True

        except Exception as e:
            print(f"Failed to initialize Pygame renderer: {e}")
            return False

    def shutdown(self) -> None:
        """Clean up Pygame resources."""
        if self.initialized:
            self.fonts.clear()
            if self.sprite_manager:
                self.sprite_manager.clear()
            pygame.quit()
            self.initialized = False

    def clear(self, color: Tuple[int, int, int, int] = (0, 0, 0, 255)) -> None:
        """
        Clear the screen with the given color.

        Args:
            color: RGBA color tuple (0-255 for each component)
        """
        if not self.screen:
            return

        # Pygame uses RGB, ignore alpha for clear
        self.screen.fill(color[:3])

    def present(self) -> None:
        """Present the rendered frame (flip buffers)."""
        if self.screen:
            pygame.display.flip()

    def set_camera(self, offset: Tuple[float, float], zoom: float = 1.0) -> None:
        """
        Set camera transformation for world-to-screen conversion.

        Args:
            offset: Camera offset (x, y)
            zoom: Camera zoom level
        """
        self.camera_offset = offset
        self.camera_zoom = zoom

    def _world_to_screen(self, world_pos: Tuple[float, float]) -> Tuple[float, float]:
        """
        Convert world coordinates to screen coordinates.

        Args:
            world_pos: Position in world space

        Returns:
            Position in screen space
        """
        screen_x = (world_pos[0] - self.camera_offset[0]) * self.camera_zoom + self.window_size[0] / 2
        screen_y = (world_pos[1] - self.camera_offset[1]) * self.camera_zoom + self.window_size[1] / 2
        return (screen_x, screen_y)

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
        if not self.screen or not self.sprite_manager:
            return

        # Get the sprite surface
        sprite = self.sprite_manager.get_sprite(sprite_name)
        if not sprite:
            # Draw colored rectangle if sprite not found (use tint color or fallback)
            color = tint if tint else (255, 0, 255, 255)  # Use tint or magenta fallback
            self._draw_colored_rectangle(position, scale, color)
            return

        # Apply transformations
        transformed_sprite = sprite

        # Apply scaling (including camera zoom)
        final_scale = (scale[0] * self.camera_zoom, scale[1] * self.camera_zoom)
        if final_scale != (1.0, 1.0):
            new_size = (
                max(1, int(sprite.get_width() * final_scale[0])),
                max(1, int(sprite.get_height() * final_scale[1]))
            )
            transformed_sprite = pygame.transform.scale(transformed_sprite, new_size)

        # Apply flipping
        if flip_x or flip_y:
            transformed_sprite = pygame.transform.flip(transformed_sprite, flip_x, flip_y)

        # Apply rotation
        if rotation != 0.0:
            transformed_sprite = pygame.transform.rotate(transformed_sprite, -rotation)  # Pygame rotates CCW

        # Apply tint
        if tint:
            tint_surface = transformed_sprite.copy()
            tint_surface.fill(tint[:3], special_flags=pygame.BLEND_MULT)
            if len(tint) > 3 and tint[3] < 255:
                tint_surface.set_alpha(tint[3])
            transformed_sprite = tint_surface

        # Convert world position to screen position
        screen_pos = self._world_to_screen(position)

        # Calculate draw position based on origin
        sprite_rect = transformed_sprite.get_rect()
        draw_x = screen_pos[0] - sprite_rect.width * origin[0]
        draw_y = screen_pos[1] - sprite_rect.height * origin[1]

        # Draw the sprite
        self.screen.blit(transformed_sprite, (draw_x, draw_y))

    def _draw_placeholder(self, position: Tuple[float, float], scale: Tuple[float, float]) -> None:
        """
        Draw a placeholder rectangle for missing sprites.

        Args:
            position: Position in world coordinates
            scale: Scale factors
        """
        size = 32
        width = int(size * scale[0] * self.camera_zoom)
        height = int(size * scale[1] * self.camera_zoom)

        screen_pos = self._world_to_screen(position)
        rect = pygame.Rect(
            screen_pos[0] - width // 2,
            screen_pos[1] - height // 2,
            width,
            height
        )

        # Draw magenta placeholder with X
        pygame.draw.rect(self.screen, (255, 0, 255), rect)
        pygame.draw.line(self.screen, (0, 0, 0), rect.topleft, rect.bottomright, 2)
        pygame.draw.line(self.screen, (0, 0, 0), rect.topright, rect.bottomleft, 2)

    def draw_primitive_shape(
        self,
        shape: str,
        position: Tuple[float, float],
        size: Tuple[float, float],
        color: Tuple[int, int, int, int],
        rotation: float = 0.0,
        shape_parts: list = None
    ) -> None:
        """
        Draw a primitive shape at the given position.

        Args:
            shape: Shape type ("circle", "rectangle", "rounded_rect", "composite")
            position: (x, y) position in world coordinates
            size: (width, height) of the shape
            color: RGBA color tuple
            rotation: Rotation angle in degrees (currently ignored for primitives)
            shape_parts: For composite shapes, list of sub-shapes to draw
        """
        if not self.screen:
            return

        # Handle composite shapes
        if shape == "composite" and shape_parts:
            for part in shape_parts:
                part_type = part.get("type", "rectangle")
                relative_pos = part.get("relative_pos", [0, 0])
                part_size = part.get("size", [10, 10])
                part_color = part.get("color", color)

                # Calculate absolute position for this part
                part_position = (
                    position[0] + relative_pos[0],
                    position[1] + relative_pos[1]
                )

                # Recursively draw this part
                self.draw_primitive_shape(
                    shape=part_type,
                    position=part_position,
                    size=tuple(part_size) if isinstance(part_size, list) else part_size,
                    color=tuple(part_color) if isinstance(part_color, list) else part_color,
                    rotation=rotation
                )
            return

        # Convert world position to screen position
        screen_pos = self._world_to_screen(position)

        # Apply camera zoom to size
        scaled_width = size[0] * self.camera_zoom
        scaled_height = size[1] * self.camera_zoom

        # Create rectangle for the shape
        rect = pygame.Rect(
            int(screen_pos[0] - scaled_width / 2),
            int(screen_pos[1] - scaled_height / 2),
            int(scaled_width),
            int(scaled_height)
        )

        if shape == "circle":
            # Draw circle (use average of width/height as radius)
            radius = int((scaled_width + scaled_height) / 4)
            center = (int(screen_pos[0]), int(screen_pos[1]))

            # Handle alpha blending for circles
            if len(color) > 3 and color[3] < 255:
                # Create surface with alpha for the circle
                surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(surf, color, (radius, radius), radius)
                self.screen.blit(surf, (center[0] - radius, center[1] - radius))
            else:
                pygame.draw.circle(self.screen, color[:3], center, radius)

        elif shape == "rounded_rect":
            # Draw rounded rectangle
            border_radius = int(min(scaled_width, scaled_height) * 0.3)  # 30% of smallest dimension

            # Handle alpha blending
            if len(color) > 3 and color[3] < 255:
                surf = pygame.Surface((int(scaled_width), int(scaled_height)), pygame.SRCALPHA)
                pygame.draw.rect(surf, color, surf.get_rect(), border_radius=border_radius)
                self.screen.blit(surf, rect.topleft)
            else:
                pygame.draw.rect(self.screen, color[:3], rect, border_radius=border_radius)

        else:  # rectangle (default)
            # Handle alpha blending
            if len(color) > 3 and color[3] < 255:
                surf = pygame.Surface((int(scaled_width), int(scaled_height)), pygame.SRCALPHA)
                surf.fill(color)
                self.screen.blit(surf, rect.topleft)
            else:
                pygame.draw.rect(self.screen, color[:3], rect)

    def draw_rect(
        self,
        rect: Tuple[float, float, float, float],
        color: Tuple[int, int, int, int],
        filled: bool = True,
        width: int = 1,
        screen_space: bool = True
    ) -> None:
        """
        Draw a rectangle.

        Args:
            rect: (x, y, width, height) in world or screen coordinates
            color: RGBA color tuple
            filled: Whether to fill the rectangle
            width: Line width if not filled
            screen_space: If True, rect is in screen space (for UI). If False, in world space.
        """
        if not self.screen:
            return

        # Convert coordinates if needed
        if screen_space:
            screen_rect = pygame.Rect(rect[0], rect[1], rect[2], rect[3])
        else:
            # Convert world coordinates to screen coordinates
            top_left = self._world_to_screen((rect[0], rect[1]))
            scaled_width = rect[2] * self.camera_zoom
            scaled_height = rect[3] * self.camera_zoom
            screen_rect = pygame.Rect(
                top_left[0],
                top_left[1],
                scaled_width,
                scaled_height
            )

        # Handle alpha blending for filled rectangles
        if filled and len(color) > 3 and color[3] < 255:
            # Create a surface with per-pixel alpha
            surf = pygame.Surface((int(screen_rect.width), int(screen_rect.height)), pygame.SRCALPHA)
            surf.fill(color)
            self.screen.blit(surf, screen_rect.topleft)
        else:
            # Draw solid rectangle
            line_width = 0 if filled else width
            pygame.draw.rect(self.screen, color[:3], screen_rect, line_width)

    def draw_text(
        self,
        text: str,
        position: Tuple[float, float],
        font_name: Optional[str] = None,
        font_size: int = 24,
        color: Tuple[int, int, int, int] = (255, 255, 255, 255),
        align: str = "left",
        screen_space: bool = True
    ) -> None:
        """
        Draw text at the given position.

        Args:
            text: Text string to draw
            position: (x, y) position in world or screen coordinates
            font_name: Font name or path (None for default)
            font_size: Font size in points
            color: RGBA color tuple
            align: Text alignment ("left", "center", "right")
            screen_space: If True, position is in screen space (for UI). If False, in world space.
        """
        if not self.screen:
            return

        # Get or create font
        font_key = (font_name, font_size)
        if font_key not in self.fonts:
            try:
                if font_name and Path(font_name).exists():
                    self.fonts[font_key] = pygame.font.Font(font_name, font_size)
                elif font_name:
                    self.fonts[font_key] = pygame.font.SysFont(font_name, font_size)
                else:
                    self.fonts[font_key] = pygame.font.Font(None, font_size)
            except Exception:
                # Fallback to default font
                self.fonts[font_key] = pygame.font.Font(None, font_size)

        font = self.fonts[font_key]

        # Render text
        text_surface = font.render(text, True, color[:3])

        # Convert position to screen coordinates if needed
        screen_pos = position if screen_space else self._world_to_screen(position)

        # Apply alignment
        text_rect = text_surface.get_rect()
        if align == "center":
            text_rect.center = screen_pos
        elif align == "right":
            text_rect.right = screen_pos[0]
            text_rect.centery = screen_pos[1]
        else:  # left
            text_rect.left = screen_pos[0]
            text_rect.centery = screen_pos[1]

        # Apply alpha if specified
        if len(color) > 3 and color[3] < 255:
            text_surface.set_alpha(color[3])

        # Draw text
        self.screen.blit(text_surface, text_rect)

    def get_window_size(self) -> Tuple[int, int]:
        """
        Get the current window size.

        Returns:
            (width, height) tuple
        """
        return self.window_size

    def set_window_size(self, width: int, height: int) -> None:
        """
        Set the window size.

        Args:
            width: New window width
            height: New window height
        """
        if not self.screen:
            return

        self.window_size = (width, height)
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE
        if self.is_fullscreen:
            flags |= pygame.FULLSCREEN

        self.screen = pygame.display.set_mode(self.window_size, flags)

    def toggle_fullscreen(self) -> None:
        """Toggle between fullscreen and windowed mode."""
        if not self.screen:
            return

        self.is_fullscreen = not self.is_fullscreen
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE
        if self.is_fullscreen:
            flags |= pygame.FULLSCREEN

        self.screen = pygame.display.set_mode(self.window_size, flags)

    def get_sprite_size(self, sprite_name: str) -> Optional[Tuple[int, int]]:
        """
        Get the size of a sprite.

        Args:
            sprite_name: Name/path of the sprite

        Returns:
            (width, height) tuple or None if sprite not found
        """
        if not self.sprite_manager:
            return None

        sprite = self.sprite_manager.get_sprite(sprite_name)
        if sprite:
            return (sprite.get_width(), sprite.get_height())
        return None
