"""
Mouse utility functions and constants for the Error Boundaries engine.
"""

import pygame
from typing import Tuple, Optional
from dataclasses import dataclass


# Mouse button constants
MOUSE_LEFT = 1
MOUSE_MIDDLE = 2
MOUSE_RIGHT = 3
MOUSE_WHEEL_UP = 4
MOUSE_WHEEL_DOWN = 5


@dataclass
class MouseState:
    """Current mouse state."""
    position: Tuple[int, int]
    delta: Tuple[int, int]
    wheel: Tuple[int, int]
    buttons: Tuple[bool, bool, bool]  # left, middle, right

    @staticmethod
    def from_input_manager(input_manager) -> 'MouseState':
        """Create MouseState from InputManager."""
        buttons = pygame.mouse.get_pressed()
        return MouseState(
            position=input_manager.get_mouse_position(),
            delta=input_manager.get_mouse_delta(),
            wheel=input_manager.get_mouse_wheel(),
            buttons=(buttons[0], buttons[1], buttons[2])
        )


def get_mouse_position() -> Tuple[int, int]:
    """Get current mouse position."""
    return pygame.mouse.get_pos()


def get_mouse_pressed() -> Tuple[bool, bool, bool]:
    """Get current mouse button states (left, middle, right)."""
    return pygame.mouse.get_pressed()


def set_mouse_position(x: int, y: int) -> None:
    """Set mouse cursor position."""
    pygame.mouse.set_pos(x, y)


def show_cursor(visible: bool = True) -> None:
    """Show or hide mouse cursor."""
    pygame.mouse.set_visible(visible)


def hide_cursor() -> None:
    """Hide mouse cursor."""
    pygame.mouse.set_visible(False)


def is_cursor_visible() -> bool:
    """Check if cursor is visible."""
    return pygame.mouse.get_visible()


def set_cursor(cursor_type: int = pygame.SYSTEM_CURSOR_ARROW) -> None:
    """
    Set mouse cursor type.

    Args:
        cursor_type: Pygame cursor constant (e.g., pygame.SYSTEM_CURSOR_HAND)
    """
    cursor = pygame.cursors.Cursor(cursor_type)
    pygame.mouse.set_cursor(cursor)


def set_relative_mode(enabled: bool) -> None:
    """
    Enable relative mouse mode (useful for FPS controls).
    In relative mode, cursor is hidden and position delta is reported.

    Args:
        enabled: True to enable relative mode
    """
    pygame.mouse.set_visible(not enabled)
    pygame.event.set_grab(enabled)


def world_to_screen(world_pos: Tuple[float, float],
                   camera_pos: Tuple[float, float],
                   screen_center: Tuple[int, int]) -> Tuple[int, int]:
    """
    Convert world coordinates to screen coordinates.

    Args:
        world_pos: Position in world space
        camera_pos: Camera position
        screen_center: Screen center point

    Returns:
        Screen position
    """
    screen_x = int(world_pos[0] - camera_pos[0] + screen_center[0])
    screen_y = int(world_pos[1] - camera_pos[1] + screen_center[1])
    return (screen_x, screen_y)


def screen_to_world(screen_pos: Tuple[int, int],
                   camera_pos: Tuple[float, float],
                   screen_center: Tuple[int, int]) -> Tuple[float, float]:
    """
    Convert screen coordinates to world coordinates.

    Args:
        screen_pos: Position on screen
        camera_pos: Camera position
        screen_center: Screen center point

    Returns:
        World position
    """
    world_x = screen_pos[0] - screen_center[0] + camera_pos[0]
    world_y = screen_pos[1] - screen_center[1] + camera_pos[1]
    return (world_x, world_y)


class MouseRegion:
    """Represents a rectangular mouse-sensitive region."""

    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Initialize mouse region.

        Args:
            x: Region x position (top-left)
            y: Region y position (top-left)
            width: Region width
            height: Region height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def contains(self, pos: Tuple[int, int]) -> bool:
        """Check if position is inside region."""
        return (self.x <= pos[0] < self.x + self.width and
                self.y <= pos[1] < self.y + self.height)

    def is_mouse_over(self) -> bool:
        """Check if mouse is currently over this region."""
        return self.contains(get_mouse_position())

    def is_clicked(self, input_manager, button: int = MOUSE_LEFT) -> bool:
        """
        Check if this region was clicked.

        Args:
            input_manager: InputManager instance
            button: Mouse button to check

        Returns:
            True if region was clicked this frame
        """
        return (self.is_mouse_over() and
                input_manager.is_mouse_button_pressed(button))

    def set_bounds(self, x: int, y: int, width: int, height: int) -> None:
        """Update region bounds."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height


class MouseCircle:
    """Represents a circular mouse-sensitive region."""

    def __init__(self, x: int, y: int, radius: int):
        """
        Initialize mouse circle.

        Args:
            x: Circle center x
            y: Circle center y
            radius: Circle radius
        """
        self.x = x
        self.y = y
        self.radius = radius

    def contains(self, pos: Tuple[int, int]) -> bool:
        """Check if position is inside circle."""
        dx = pos[0] - self.x
        dy = pos[1] - self.y
        return (dx * dx + dy * dy) <= (self.radius * self.radius)

    def is_mouse_over(self) -> bool:
        """Check if mouse is currently over this circle."""
        return self.contains(get_mouse_position())

    def is_clicked(self, input_manager, button: int = MOUSE_LEFT) -> bool:
        """Check if this circle was clicked."""
        return (self.is_mouse_over() and
                input_manager.is_mouse_button_pressed(button))


class DragHandler:
    """Handles mouse drag operations."""

    def __init__(self, button: int = MOUSE_LEFT):
        """
        Initialize drag handler.

        Args:
            button: Mouse button for dragging
        """
        self.button = button
        self.is_dragging = False
        self.drag_start: Optional[Tuple[int, int]] = None
        self.drag_offset: Tuple[int, int] = (0, 0)

    def update(self, input_manager) -> None:
        """Update drag state."""
        if input_manager.is_mouse_button_pressed(self.button):
            self.is_dragging = True
            self.drag_start = input_manager.get_mouse_position()
            self.drag_offset = (0, 0)

        elif input_manager.is_mouse_button_released(self.button):
            self.is_dragging = False
            self.drag_start = None

        elif self.is_dragging and self.drag_start:
            current_pos = input_manager.get_mouse_position()
            self.drag_offset = (
                current_pos[0] - self.drag_start[0],
                current_pos[1] - self.drag_start[1]
            )

    def get_drag_delta(self, input_manager) -> Tuple[int, int]:
        """Get drag movement delta this frame."""
        if self.is_dragging:
            return input_manager.get_mouse_delta()
        return (0, 0)

    def get_total_drag(self) -> Tuple[int, int]:
        """Get total drag offset from start."""
        return self.drag_offset if self.is_dragging else (0, 0)

    def reset(self) -> None:
        """Reset drag state."""
        self.is_dragging = False
        self.drag_start = None
        self.drag_offset = (0, 0)
