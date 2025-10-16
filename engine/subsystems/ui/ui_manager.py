"""
UI management system for the Error Boundaries engine.
Handles UI elements like text, buttons, panels, and layouts.
"""

import pygame
from typing import Dict, List, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
from enum import Enum, auto
import uuid


class UIAnchor(Enum):
    """UI element anchoring modes."""
    TOP_LEFT = auto()
    TOP_CENTER = auto()
    TOP_RIGHT = auto()
    CENTER_LEFT = auto()
    CENTER = auto()
    CENTER_RIGHT = auto()
    BOTTOM_LEFT = auto()
    BOTTOM_CENTER = auto()
    BOTTOM_RIGHT = auto()


@dataclass
class UIStyle:
    """Style configuration for UI elements."""
    # Colors
    background_color: Tuple[int, int, int, int] = (50, 50, 50, 255)
    foreground_color: Tuple[int, int, int, int] = (255, 255, 255, 255)
    border_color: Tuple[int, int, int, int] = (100, 100, 100, 255)
    hover_color: Tuple[int, int, int, int] = (70, 70, 70, 255)
    active_color: Tuple[int, int, int, int] = (90, 90, 90, 255)

    # Text
    font_name: Optional[str] = None
    font_size: int = 16
    text_color: Tuple[int, int, int, int] = (255, 255, 255, 255)

    # Layout
    padding: int = 8
    margin: int = 4
    border_width: int = 1

    # Effects
    corner_radius: int = 0
    shadow_offset: Tuple[int, int] = (2, 2)
    shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 128)


class UIElement:
    """Base class for UI elements."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 anchor: UIAnchor = UIAnchor.TOP_LEFT, style: Optional[UIStyle] = None):
        """
        Initialize UI element.

        Args:
            x: X position
            y: Y position
            width: Element width
            height: Element height
            anchor: Anchoring mode
            style: UI style (None = default)
        """
        self.id = str(uuid.uuid4())
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.anchor = anchor
        self.style = style or UIStyle()

        self.visible = True
        self.enabled = True
        self.focused = False
        self.hovered = False

        # Layout
        self.parent: Optional['UIElement'] = None
        self.children: List['UIElement'] = []

        # Event callbacks
        self._on_click: Optional[Callable] = None
        self._on_hover: Optional[Callable] = None
        self._on_focus: Optional[Callable] = None

    def update(self, input_manager, dt: float) -> None:
        """Update element state."""
        if not self.visible or not self.enabled:
            return

        # Check hover
        rect = self.get_absolute_rect()
        mouse_pos = input_manager.get_mouse_position()
        was_hovered = self.hovered
        self.hovered = rect.collidepoint(mouse_pos)

        if self.hovered and not was_hovered and self._on_hover:
            self._on_hover(self)

        # Check click
        if self.hovered and input_manager.is_mouse_button_pressed(1):
            if self._on_click:
                self._on_click(self)

        # Update children
        for child in self.children:
            child.update(input_manager, dt)

    def render(self, surface: pygame.Surface) -> None:
        """Render element."""
        if not self.visible:
            return

        self._render_self(surface)

        # Render children
        for child in self.children:
            child.render(surface)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render this element (override in subclasses)."""
        pass

    def get_absolute_rect(self) -> pygame.Rect:
        """Get absolute screen rectangle."""
        x, y = self.get_absolute_position()
        return pygame.Rect(x, y, self.width, self.height)

    def get_absolute_position(self) -> Tuple[int, int]:
        """Get absolute screen position."""
        x, y = self.x, self.y

        if self.parent:
            parent_x, parent_y = self.parent.get_absolute_position()
            x += parent_x
            y += parent_y

        return x, y

    def add_child(self, child: 'UIElement') -> None:
        """Add child element."""
        child.parent = self
        self.children.append(child)

    def remove_child(self, child: 'UIElement') -> None:
        """Remove child element."""
        if child in self.children:
            child.parent = None
            self.children.remove(child)

    def on_click(self, callback: Callable) -> 'UIElement':
        """Set click callback."""
        self._on_click = callback
        return self

    def on_hover(self, callback: Callable) -> 'UIElement':
        """Set hover callback."""
        self._on_hover = callback
        return self

    def set_position(self, x: int, y: int) -> None:
        """Set element position."""
        self.x = x
        self.y = y


class UIText(UIElement):
    """Text label element."""

    def __init__(self, x: int, y: int, text: str, style: Optional[UIStyle] = None):
        """Initialize text element."""
        style = style or UIStyle()
        self.text = text
        self.font = pygame.font.Font(style.font_name, style.font_size)

        # Calculate size
        text_surface = self.font.render(text, True, (255, 255, 255))
        super().__init__(x, y, text_surface.get_width(), text_surface.get_height(), style=style)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render text."""
        text_surface = self.font.render(self.text, True, self.style.text_color[:3])
        x, y = self.get_absolute_position()
        surface.blit(text_surface, (x, y))

    def set_text(self, text: str) -> None:
        """Update text content."""
        self.text = text
        text_surface = self.font.render(text, True, (255, 255, 255))
        self.width = text_surface.get_width()
        self.height = text_surface.get_height()


class UIButton(UIElement):
    """Clickable button element."""

    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 style: Optional[UIStyle] = None):
        """Initialize button."""
        super().__init__(x, y, width, height, style=style)
        self.text = text
        self.font = pygame.font.Font(self.style.font_name, self.style.font_size)
        self.pressed = False

    def update(self, input_manager, dt: float) -> None:
        """Update button state."""
        if not self.visible or not self.enabled:
            return

        rect = self.get_absolute_rect()
        mouse_pos = input_manager.get_mouse_position()
        self.hovered = rect.collidepoint(mouse_pos)

        # Check for press
        if self.hovered and input_manager.is_mouse_button_held(1):
            self.pressed = True
        else:
            was_pressed = self.pressed
            self.pressed = False

            # Trigger click on release
            if was_pressed and self.hovered and self._on_click:
                self._on_click(self)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render button."""
        rect = self.get_absolute_rect()

        # Choose color based on state
        if not self.enabled:
            color = self.style.background_color
        elif self.pressed:
            color = self.style.active_color
        elif self.hovered:
            color = self.style.hover_color
        else:
            color = self.style.background_color

        # Draw background
        if self.style.corner_radius > 0:
            pygame.draw.rect(surface, color[:3], rect, border_radius=self.style.corner_radius)
        else:
            pygame.draw.rect(surface, color[:3], rect)

        # Draw border
        if self.style.border_width > 0:
            pygame.draw.rect(surface, self.style.border_color[:3], rect,
                           self.style.border_width, border_radius=self.style.corner_radius)

        # Draw text
        text_surface = self.font.render(self.text, True, self.style.text_color[:3])
        text_rect = text_surface.get_rect(center=rect.center)
        surface.blit(text_surface, text_rect)


class UIPanel(UIElement):
    """Container panel element."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 style: Optional[UIStyle] = None):
        """Initialize panel."""
        super().__init__(x, y, width, height, style=style)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render panel."""
        rect = self.get_absolute_rect()

        # Draw background
        if self.style.corner_radius > 0:
            pygame.draw.rect(surface, self.style.background_color[:3], rect,
                           border_radius=self.style.corner_radius)
        else:
            pygame.draw.rect(surface, self.style.background_color[:3], rect)

        # Draw border
        if self.style.border_width > 0:
            pygame.draw.rect(surface, self.style.border_color[:3], rect,
                           self.style.border_width, border_radius=self.style.corner_radius)


class UIProgressBar(UIElement):
    """Progress bar element."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 min_value: float = 0.0, max_value: float = 1.0,
                 current_value: float = 0.0, style: Optional[UIStyle] = None):
        """Initialize progress bar."""
        super().__init__(x, y, width, height, style=style)
        self.min_value = min_value
        self.max_value = max_value
        self.current_value = current_value

    def set_value(self, value: float) -> None:
        """Set current value."""
        self.current_value = max(self.min_value, min(self.max_value, value))

    def get_percentage(self) -> float:
        """Get progress as percentage (0.0 to 1.0)."""
        if self.max_value == self.min_value:
            return 1.0
        return (self.current_value - self.min_value) / (self.max_value - self.min_value)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render progress bar."""
        rect = self.get_absolute_rect()

        # Draw background
        pygame.draw.rect(surface, self.style.background_color[:3], rect)

        # Draw fill
        fill_width = int(rect.width * self.get_percentage())
        fill_rect = pygame.Rect(rect.x, rect.y, fill_width, rect.height)
        pygame.draw.rect(surface, self.style.foreground_color[:3], fill_rect)

        # Draw border
        if self.style.border_width > 0:
            pygame.draw.rect(surface, self.style.border_color[:3], rect,
                           self.style.border_width)


class UIManager:
    """
    Central UI management system.
    Manages UI elements, input handling, and rendering.
    """

    def __init__(self):
        """Initialize UI manager."""
        self.elements: List[UIElement] = []
        self.focused_element: Optional[UIElement] = None

        # Default styles
        self.default_style = UIStyle()

        # Layer system
        self._layers: Dict[int, List[UIElement]] = {}

    def add_element(self, element: UIElement, layer: int = 0) -> None:
        """Add UI element."""
        self.elements.append(element)
        if layer not in self._layers:
            self._layers[layer] = []
        self._layers[layer].append(element)

    def remove_element(self, element: UIElement) -> None:
        """Remove UI element."""
        if element in self.elements:
            self.elements.remove(element)
            for layer_elements in self._layers.values():
                if element in layer_elements:
                    layer_elements.remove(element)

    def update(self, input_manager, dt: float) -> None:
        """Update all UI elements."""
        # Update in layer order (highest last for input priority)
        for layer in sorted(self._layers.keys()):
            for element in self._layers[layer]:
                element.update(input_manager, dt)

    def render(self, surface: pygame.Surface) -> None:
        """Render all UI elements."""
        # Render in layer order (lowest first)
        for layer in sorted(self._layers.keys()):
            for element in self._layers[layer]:
                element.render(surface)

    def clear(self) -> None:
        """Clear all UI elements."""
        self.elements.clear()
        self._layers.clear()
        self.focused_element = None

    def get_element_by_id(self, element_id: str) -> Optional[UIElement]:
        """Get element by ID."""
        for element in self.elements:
            if element.id == element_id:
                return element
        return None

    def get_elements_at_position(self, x: int, y: int) -> List[UIElement]:
        """Get all elements at screen position."""
        results = []
        for element in self.elements:
            if element.visible and element.get_absolute_rect().collidepoint(x, y):
                results.append(element)
        return results
