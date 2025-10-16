"""
In-game UI elements for the Error Boundaries game.
Includes health bars, quest trackers, inventory displays, and HUD elements.
"""

import pygame
from typing import Optional, List, Dict, Tuple, Callable
from dataclasses import dataclass
from enum import Enum, auto

from .ui_manager import UIElement, UIStyle, UIProgressBar, UIText, UIPanel


class HUDPosition(Enum):
    """HUD element positioning."""
    TOP_LEFT = auto()
    TOP_CENTER = auto()
    TOP_RIGHT = auto()
    CENTER_LEFT = auto()
    CENTER_RIGHT = auto()
    BOTTOM_LEFT = auto()
    BOTTOM_CENTER = auto()
    BOTTOM_RIGHT = auto()


@dataclass
class Quest:
    """Quest data structure."""
    id: str
    title: str
    description: str
    objectives: List[str]
    completed_objectives: List[bool]
    completed: bool = False


@dataclass
class InventoryItem:
    """Inventory item data."""
    id: str
    name: str
    icon: Optional[pygame.Surface]
    quantity: int
    description: str


class HealthBar(UIElement):
    """Character health bar with optional label."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 max_health: float, current_health: float,
                 show_text: bool = True, style: Optional[UIStyle] = None):
        """
        Initialize health bar.

        Args:
            x, y: Position
            width, height: Dimensions
            max_health: Maximum health value
            current_health: Current health value
            show_text: Show health text overlay
            style: UI style
        """
        super().__init__(x, y, width, height, style=style)
        self.max_health = max_health
        self.current_health = current_health
        self.show_text = show_text
        self.font = pygame.font.Font(None, 20)

        # Colors
        self.health_color = (50, 200, 50)
        self.low_health_color = (200, 50, 50)
        self.background_color = (40, 40, 40)
        self.border_color = (100, 100, 100)

        # Animation
        self.target_health = current_health
        self.display_health = current_health
        self.animation_speed = 2.0

    def set_health(self, health: float) -> None:
        """Set current health value."""
        self.target_health = max(0, min(self.max_health, health))

    def update(self, input_manager, dt: float) -> None:
        """Update health bar animation."""
        # Smooth health change animation
        if self.display_health != self.target_health:
            diff = self.target_health - self.display_health
            self.display_health += diff * self.animation_speed * dt

            # Snap to target if close enough
            if abs(diff) < 0.1:
                self.display_health = self.target_health

        self.current_health = self.display_health
        super().update(input_manager, dt)

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render health bar."""
        rect = self.get_absolute_rect()

        # Background
        pygame.draw.rect(surface, self.background_color, rect)

        # Health fill
        health_pct = self.current_health / self.max_health if self.max_health > 0 else 0
        fill_width = int(rect.width * health_pct)
        fill_rect = pygame.Rect(rect.x, rect.y, fill_width, rect.height)

        # Color based on health percentage
        if health_pct < 0.3:
            color = self.low_health_color
        else:
            color = self.health_color

        pygame.draw.rect(surface, color, fill_rect)

        # Border
        pygame.draw.rect(surface, self.border_color, rect, 2)

        # Text overlay
        if self.show_text:
            text = f"{int(self.current_health)}/{int(self.max_health)}"
            text_surface = self.font.render(text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=rect.center)
            surface.blit(text_surface, text_rect)


class QuestTracker(UIPanel):
    """Quest tracking UI panel."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 style: Optional[UIStyle] = None):
        """Initialize quest tracker."""
        super().__init__(x, y, width, height, style)
        self.quests: List[Quest] = []
        self.font_title = pygame.font.Font(None, 24)
        self.font_objective = pygame.font.Font(None, 18)
        self.expanded = True

    def add_quest(self, quest: Quest) -> None:
        """Add quest to tracker."""
        if quest not in self.quests:
            self.quests.append(quest)

    def remove_quest(self, quest_id: str) -> None:
        """Remove quest from tracker."""
        self.quests = [q for q in self.quests if q.id != quest_id]

    def update_quest_objective(self, quest_id: str, objective_index: int,
                              completed: bool) -> None:
        """Update quest objective completion status."""
        for quest in self.quests:
            if quest.id == quest_id:
                if 0 <= objective_index < len(quest.completed_objectives):
                    quest.completed_objectives[objective_index] = completed

                # Check if all objectives completed
                if all(quest.completed_objectives):
                    quest.completed = True

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render quest tracker."""
        super()._render_self(surface)

        if not self.expanded or not self.quests:
            return

        rect = self.get_absolute_rect()
        y_offset = rect.y + 10

        # Header
        header = self.font_title.render("Active Quests", True, (255, 255, 255))
        surface.blit(header, (rect.x + 10, y_offset))
        y_offset += 30

        # Render active quests
        for quest in self.quests:
            if quest.completed:
                continue

            # Quest title
            title = self.font_title.render(quest.title, True, (255, 200, 100))
            surface.blit(title, (rect.x + 10, y_offset))
            y_offset += 25

            # Objectives
            for i, objective in enumerate(quest.objectives):
                completed = quest.completed_objectives[i]
                color = (100, 255, 100) if completed else (200, 200, 200)
                check = "[X]" if completed else "[ ]"

                obj_text = f"{check} {objective}"
                obj_surface = self.font_objective.render(obj_text, True, color)
                surface.blit(obj_surface, (rect.x + 20, y_offset))
                y_offset += 20

            y_offset += 10  # Spacing between quests


class InventoryUI(UIPanel):
    """Inventory display UI."""

    def __init__(self, x: int, y: int, width: int, height: int,
                 grid_size: Tuple[int, int] = (5, 4),
                 style: Optional[UIStyle] = None):
        """
        Initialize inventory UI.

        Args:
            x, y: Position
            width, height: Dimensions
            grid_size: (columns, rows) for item grid
            style: UI style
        """
        super().__init__(x, y, width, height, style)
        self.grid_cols, self.grid_rows = grid_size
        self.items: List[Optional[InventoryItem]] = [None] * (self.grid_cols * self.grid_rows)
        self.selected_slot: Optional[int] = None
        self.font = pygame.font.Font(None, 16)

        # Calculate slot dimensions
        self.slot_size = min(
            (width - 20) // self.grid_cols,
            (height - 40) // self.grid_rows
        )

    def add_item(self, item: InventoryItem, slot: Optional[int] = None) -> bool:
        """
        Add item to inventory.

        Args:
            item: Item to add
            slot: Specific slot (None = find first empty)

        Returns:
            True if added successfully
        """
        if slot is not None:
            if 0 <= slot < len(self.items) and self.items[slot] is None:
                self.items[slot] = item
                return True
            return False

        # Find first empty slot
        for i in range(len(self.items)):
            if self.items[i] is None:
                self.items[i] = item
                return True

        return False  # Inventory full

    def remove_item(self, slot: int) -> Optional[InventoryItem]:
        """Remove and return item from slot."""
        if 0 <= slot < len(self.items):
            item = self.items[slot]
            self.items[slot] = None
            return item
        return None

    def get_item(self, slot: int) -> Optional[InventoryItem]:
        """Get item at slot."""
        if 0 <= slot < len(self.items):
            return self.items[slot]
        return None

    def update(self, input_manager, dt: float) -> None:
        """Update inventory UI."""
        super().update(input_manager, dt)

        if not self.visible or not self.enabled:
            return

        # Check for slot clicks
        if input_manager.is_mouse_button_pressed(1):
            mouse_pos = input_manager.get_mouse_position()
            slot = self._get_slot_at_position(mouse_pos)
            if slot is not None:
                self.selected_slot = slot

    def _get_slot_at_position(self, pos: Tuple[int, int]) -> Optional[int]:
        """Get inventory slot at screen position."""
        rect = self.get_absolute_rect()
        rel_x = pos[0] - (rect.x + 10)
        rel_y = pos[1] - (rect.y + 30)

        if rel_x < 0 or rel_y < 0:
            return None

        col = rel_x // self.slot_size
        row = rel_y // self.slot_size

        if 0 <= col < self.grid_cols and 0 <= row < self.grid_rows:
            return row * self.grid_cols + col

        return None

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render inventory UI."""
        super()._render_self(surface)

        rect = self.get_absolute_rect()

        # Title
        title = self.font.render("Inventory", True, (255, 255, 255))
        surface.blit(title, (rect.x + 10, rect.y + 5))

        # Render grid
        start_x = rect.x + 10
        start_y = rect.y + 30

        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                slot_index = row * self.grid_cols + col
                slot_x = start_x + col * self.slot_size
                slot_y = start_y + row * self.slot_size

                slot_rect = pygame.Rect(slot_x, slot_y, self.slot_size - 2, self.slot_size - 2)

                # Slot background
                if slot_index == self.selected_slot:
                    color = (100, 100, 150)
                else:
                    color = (60, 60, 60)

                pygame.draw.rect(surface, color, slot_rect)
                pygame.draw.rect(surface, (120, 120, 120), slot_rect, 1)

                # Item
                item = self.items[slot_index]
                if item is not None:
                    # Draw icon if available
                    if item.icon:
                        icon_rect = item.icon.get_rect(center=slot_rect.center)
                        surface.blit(item.icon, icon_rect)

                    # Draw quantity
                    if item.quantity > 1:
                        qty_text = self.font.render(str(item.quantity), True, (255, 255, 255))
                        qty_pos = (slot_rect.right - 20, slot_rect.bottom - 18)
                        surface.blit(qty_text, qty_pos)


class MiniMap(UIElement):
    """Mini-map display."""

    def __init__(self, x: int, y: int, size: int, world_size: Tuple[float, float],
                 style: Optional[UIStyle] = None):
        """
        Initialize mini-map.

        Args:
            x, y: Position
            size: Map size (square)
            world_size: World dimensions
            style: UI style
        """
        super().__init__(x, y, size, size, style=style)
        self.world_width, self.world_height = world_size
        self.player_position = (0, 0)
        self.entities: List[Tuple[Tuple[float, float], Tuple[int, int, int]]] = []

        # Scale
        self.scale_x = size / world_size[0]
        self.scale_y = size / world_size[1]

    def set_player_position(self, x: float, y: float) -> None:
        """Set player position."""
        self.player_position = (x, y)

    def add_entity(self, position: Tuple[float, float],
                  color: Tuple[int, int, int] = (255, 0, 0)) -> None:
        """Add entity to mini-map."""
        self.entities.append((position, color))

    def clear_entities(self) -> None:
        """Clear all entities from map."""
        self.entities.clear()

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render mini-map."""
        rect = self.get_absolute_rect()

        # Background
        pygame.draw.rect(surface, (20, 20, 20), rect)
        pygame.draw.rect(surface, (100, 100, 100), rect, 2)

        # Entities
        for pos, color in self.entities:
            map_x = int(rect.x + pos[0] * self.scale_x)
            map_y = int(rect.y + pos[1] * self.scale_y)
            pygame.draw.circle(surface, color, (map_x, map_y), 2)

        # Player
        player_x = int(rect.x + self.player_position[0] * self.scale_x)
        player_y = int(rect.y + self.player_position[1] * self.scale_y)
        pygame.draw.circle(surface, (0, 255, 0), (player_x, player_y), 3)


class NotificationSystem:
    """Displays temporary notification messages."""

    def __init__(self, screen_width: int, screen_height: int):
        """Initialize notification system."""
        self.notifications: List[Dict] = []
        self.font = pygame.font.Font(None, 24)
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.notification_duration = 3.0  # seconds

    def add_notification(self, message: str, color: Tuple[int, int, int] = (255, 255, 255)) -> None:
        """Add notification message."""
        self.notifications.append({
            'message': message,
            'color': color,
            'time_remaining': self.notification_duration,
            'alpha': 255
        })

    def update(self, dt: float) -> None:
        """Update notifications."""
        for notif in self.notifications[:]:
            notif['time_remaining'] -= dt

            # Fade out in last second
            if notif['time_remaining'] < 1.0:
                notif['alpha'] = int(255 * notif['time_remaining'])

            # Remove expired
            if notif['time_remaining'] <= 0:
                self.notifications.remove(notif)

    def render(self, surface: pygame.Surface) -> None:
        """Render notifications."""
        y_offset = 100
        for notif in self.notifications:
            text_surface = self.font.render(notif['message'], True, notif['color'])
            text_surface.set_alpha(notif['alpha'])

            text_rect = text_surface.get_rect(centerx=self.screen_width // 2, y=y_offset)
            surface.blit(text_surface, text_rect)

            y_offset += 30
