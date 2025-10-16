"""
Universal Pause Menu System
Can be used by any game in the Error Boundaries engine
"""

import pygame
from typing import Optional, Callable, List, Tuple


class MenuItem:
    """Represents a menu item with text and action"""
    def __init__(self, text: str, action: Callable, hotkey: Optional[int] = None):
        self.text = text
        self.action = action
        self.hotkey = hotkey
        self.hovered = False


class PauseMenu:
    """
    Universal pause menu that can be used by any game.

    Features:
    - Renders semi-transparent overlay
    - Shows menu items with hover effects
    - Supports mouse and keyboard navigation
    - Customizable menu items
    """

    def __init__(self):
        self.is_open = False
        self.menu_items: List[MenuItem] = []
        self.selected_index = 0
        self.font_size = 36
        self.title_font_size = 48
        self.font: Optional[pygame.font.Font] = None
        self.title_font: Optional[pygame.font.Font] = None

        # Colors
        self.bg_color = (0, 0, 0, 180)  # Semi-transparent black
        self.title_color = (255, 255, 255)
        self.item_color = (200, 200, 200)
        self.hover_color = (255, 255, 0)
        self.selected_color = (255, 200, 0)

    def initialize(self):
        """Initialize fonts"""
        self.font = pygame.font.Font(None, self.font_size)
        self.title_font = pygame.font.Font(None, self.title_font_size)

    def open(self, menu_items: List[MenuItem]):
        """
        Open the pause menu with specified items.

        Args:
            menu_items: List of MenuItem objects to display
        """
        self.is_open = True
        self.menu_items = menu_items
        self.selected_index = 0

    def close(self):
        """Close the pause menu"""
        self.is_open = False
        self.menu_items = []

    def toggle(self, menu_items: Optional[List[MenuItem]] = None):
        """Toggle pause menu open/closed"""
        if self.is_open:
            self.close()
        else:
            if menu_items:
                self.open(menu_items)

    def handle_key_press(self, event: pygame.event.Event) -> bool:
        """
        Handle keyboard input.

        Args:
            event: Pygame key event

        Returns:
            True if event was handled, False otherwise
        """
        if not self.is_open:
            return False

        if event.key == pygame.K_UP or event.key == pygame.K_w:
            self.selected_index = (self.selected_index - 1) % len(self.menu_items)
            return True
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            self.selected_index = (self.selected_index + 1) % len(self.menu_items)
            return True
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            if 0 <= self.selected_index < len(self.menu_items):
                self.menu_items[self.selected_index].action()
            return True

        # Check hotkeys
        for item in self.menu_items:
            if item.hotkey and event.key == item.hotkey:
                item.action()
                return True

        return False

    def handle_mouse_motion(self, pos: Tuple[int, int], screen_size: Tuple[int, int]) -> bool:
        """
        Handle mouse motion for hover effects.

        Args:
            pos: Mouse position (x, y)
            screen_size: Screen size (width, height)

        Returns:
            True if hovering over menu, False otherwise
        """
        if not self.is_open:
            return False

        screen_width, screen_height = screen_size
        menu_y = screen_height // 2 - 50

        for i, item in enumerate(self.menu_items):
            item_y = menu_y + i * 60
            item_rect = pygame.Rect(
                screen_width // 2 - 150,
                item_y,
                300,
                50
            )

            if item_rect.collidepoint(pos):
                item.hovered = True
                self.selected_index = i
            else:
                item.hovered = False

        return True

    def handle_mouse_click(self, pos: Tuple[int, int], screen_size: Tuple[int, int]) -> bool:
        """
        Handle mouse clicks.

        Args:
            pos: Mouse position (x, y)
            screen_size: Screen size (width, height)

        Returns:
            True if click was on menu item, False otherwise
        """
        if not self.is_open:
            return False

        screen_width, screen_height = screen_size
        menu_y = screen_height // 2 - 50

        for i, item in enumerate(self.menu_items):
            item_y = menu_y + i * 60
            item_rect = pygame.Rect(
                screen_width // 2 - 150,
                item_y,
                300,
                50
            )

            if item_rect.collidepoint(pos):
                item.action()
                return True

        return False

    def render(self, screen: pygame.Surface):
        """
        Render the pause menu.

        Args:
            screen: Pygame surface to render to
        """
        if not self.is_open:
            return

        if not self.font or not self.title_font:
            self.initialize()

        screen_width, screen_height = screen.get_size()

        # Draw semi-transparent overlay
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill(self.bg_color)
        screen.blit(overlay, (0, 0))

        # Draw title
        title_text = self.title_font.render("PAUSED", True, self.title_color)
        title_rect = title_text.get_rect(center=(screen_width // 2, screen_height // 2 - 150))
        screen.blit(title_text, title_rect)

        # Draw menu items
        menu_y = screen_height // 2 - 50
        for i, item in enumerate(self.menu_items):
            # Determine color
            if i == self.selected_index or item.hovered:
                color = self.hover_color
            else:
                color = self.item_color

            # Render text
            item_text = self.font.render(item.text, True, color)
            item_rect = item_text.get_rect(center=(screen_width // 2, menu_y + i * 60))

            # Draw background highlight for selected/hovered
            if i == self.selected_index or item.hovered:
                highlight_rect = pygame.Rect(
                    item_rect.left - 20,
                    item_rect.top - 10,
                    item_rect.width + 40,
                    item_rect.height + 20
                )
                pygame.draw.rect(screen, (50, 50, 50, 200), highlight_rect, border_radius=10)

            screen.blit(item_text, item_rect)

        # Draw hint text
        hint_font = pygame.font.Font(None, 24)
        hint_text = hint_font.render("Use Arrow Keys or Mouse | ENTER to select | ESC to resume", True, (150, 150, 150))
        hint_rect = hint_text.get_rect(center=(screen_width // 2, screen_height - 50))
        screen.blit(hint_text, hint_rect)
