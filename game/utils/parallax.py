"""
Parallax scrolling utility for creating depth in side-scrolling games.
"""

from typing import List, Tuple, Optional
import pygame


class ParallaxLayer:
    """A single layer in a parallax scrolling background."""

    def __init__(
        self,
        image: Optional[pygame.Surface],
        scroll_speed: float,
        color: Optional[Tuple[int, int, int]] = None,
        vertical_offset: float = 0.0
    ):
        """
        Initialize a parallax layer.

        Args:
            image: Surface to use for this layer (None for solid color)
            scroll_speed: Speed multiplier (0.0 = no movement, 1.0 = full speed)
            color: Color if no image provided
            vertical_offset: Vertical position offset
        """
        self.image = image
        self.scroll_speed = scroll_speed
        self.color = color or (0, 0, 0)
        self.vertical_offset = vertical_offset
        self.offset_x = 0.0

    def update(self, camera_dx: float):
        """
        Update layer position based on camera movement.

        Args:
            camera_dx: Change in camera X position
        """
        self.offset_x += camera_dx * self.scroll_speed

    def render(self, screen: pygame.Surface):
        """Render the parallax layer."""
        screen_width, screen_height = screen.get_size()

        if self.image:
            # Tile the image horizontally
            img_width = self.image.get_width()

            # Calculate starting position
            start_x = -(self.offset_x % img_width)

            # Draw tiles to fill screen
            x = start_x
            while x < screen_width:
                screen.blit(self.image, (x, self.vertical_offset))
                x += img_width
        else:
            # Draw solid color
            rect = pygame.Rect(0, self.vertical_offset, screen_width, screen_height)
            pygame.draw.rect(screen, self.color, rect)


class ParallaxBackground:
    """Manages multiple parallax layers for depth effect."""

    def __init__(self):
        """Initialize parallax background."""
        self.layers: List[ParallaxLayer] = []

    def add_layer(
        self,
        image: Optional[pygame.Surface] = None,
        scroll_speed: float = 0.5,
        color: Optional[Tuple[int, int, int]] = None,
        vertical_offset: float = 0.0
    ) -> ParallaxLayer:
        """
        Add a new parallax layer.

        Args:
            image: Surface to use for this layer
            scroll_speed: Speed multiplier
            color: Color if no image
            vertical_offset: Vertical position

        Returns:
            The created layer
        """
        layer = ParallaxLayer(image, scroll_speed, color, vertical_offset)
        self.layers.append(layer)
        return layer

    def update(self, camera_dx: float):
        """
        Update all layers.

        Args:
            camera_dx: Change in camera X position
        """
        for layer in self.layers:
            layer.update(camera_dx)

    def render(self, screen: pygame.Surface):
        """Render all layers in order."""
        for layer in self.layers:
            layer.render(screen)
