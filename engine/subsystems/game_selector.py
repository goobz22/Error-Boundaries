"""
Game Selector Dropdown
Allows switching between different games in the engine.
Loads games dynamically from ChromaDB.
"""

import pygame
import logging
from typing import List, Tuple, Callable, Optional, Any, Dict

logger = logging.getLogger(__name__)


class GameOption:
    """Represents a selectable game option"""
    def __init__(self, name: str, display_name: str, on_select: Callable, metadata: Optional[Dict[str, Any]] = None):
        self.name = name
        self.display_name = display_name
        self.on_select = on_select
        self.metadata = metadata or {}


class GameSelector:
    """
    Dropdown menu for selecting which game to play.
    Positioned in the upper right corner of the screen.
    Loads games dynamically from ChromaDB via GameStorage.
    """

    def __init__(self, game_storage=None):
        self.is_open = False
        self.games: List[GameOption] = []
        self.selected_index = 0
        self.hovered_index = -1
        self.game_storage = game_storage
        self.game_switch_callback: Optional[Callable[[str, Any], None]] = None

        # UI styling
        self.font_size = 20
        self.font: Optional[pygame.font.Font] = None

        # Colors
        self.bg_color = (40, 40, 40)
        self.border_color = (100, 100, 100)
        self.text_color = (255, 255, 255)
        self.hover_color = (70, 70, 70)
        self.selected_color = (60, 120, 180)

        # Layout
        self.width = 200
        self.item_height = 35
        self.padding = 10
        self.dropdown_x = 0  # Will be set based on screen size
        self.dropdown_y = 10

    def initialize(self):
        """Initialize fonts and load games from ChromaDB"""
        self.font = pygame.font.Font(None, self.font_size)
        if self.game_storage:
            self.load_games_from_storage()

    def set_game_switch_callback(self, callback: Callable[[str, Any], None]):
        """
        Set the callback function to call when switching games.

        Args:
            callback: Function(game_id, game_instance) -> None
        """
        self.game_switch_callback = callback

    def load_games_from_storage(self):
        """Load all games from ChromaDB and populate the selector"""
        if not self.game_storage:
            logger.warning("No GameStorage instance provided, cannot load games")
            return

        try:
            games = self.game_storage.list_games()
            logger.info(f"Found {len(games)} games in storage")

            for game_data in games:
                game_id = game_data['id']
                display_name = game_data.get('name', game_id)
                metadata = {k: v for k, v in game_data.items() if k != 'id'}

                # Create the select callback
                def make_callback(gid, meta):
                    return lambda: self._on_game_selected(gid, meta)

                self.add_game(
                    name=game_id,
                    display_name=display_name,
                    on_select=make_callback(game_id, metadata),
                    metadata=metadata
                )

            logger.info(f"Loaded {len(self.games)} games into selector")

        except Exception as e:
            logger.error(f"Error loading games from storage: {e}", exc_info=True)

    def _on_game_selected(self, game_id: str, metadata: Dict[str, Any]):
        """
        Handle game selection - load and instantiate the game from ChromaDB.

        Args:
            game_id: ID of the selected game
            metadata: Game metadata
        """
        if not self.game_storage:
            logger.error("Cannot switch games: no GameStorage instance")
            return

        try:
            logger.info(f"Loading game: {game_id}")
            game_data = self.game_storage.load_game(game_id)

            if not game_data:
                logger.error(f"Failed to load game: {game_id}")
                return

            # Execute the game code to define the game class
            code = game_data['code']
            namespace = {}
            exec(code, namespace)

            # Find the game class (look for a class ending with "Game")
            game_class = None
            for name, obj in namespace.items():
                if isinstance(obj, type) and name.endswith('Game'):
                    game_class = obj
                    break

            if not game_class:
                logger.error(f"No game class found in {game_id}")
                return

            # Instantiate the game
            game_instance = game_class()
            logger.info(f"Successfully instantiated {game_id}")

            # Call the callback if set
            if self.game_switch_callback:
                self.game_switch_callback(game_id, game_instance)

        except Exception as e:
            logger.error(f"Error loading game {game_id}: {e}", exc_info=True)

    def add_game(self, name: str, display_name: str, on_select: Callable, metadata: Optional[Dict[str, Any]] = None):
        """Add a game option to the selector"""
        self.games.append(GameOption(name, display_name, on_select, metadata))

    def set_current_game(self, name: str):
        """Set which game is currently selected"""
        for i, game in enumerate(self.games):
            if game.name == name:
                self.selected_index = i
                break

    def toggle(self):
        """Toggle dropdown open/closed"""
        self.is_open = not self.is_open
        if not self.is_open:
            self.hovered_index = -1

    def handle_mouse_click(self, pos: Tuple[int, int], screen_size: Tuple[int, int]) -> bool:
        """
        Handle mouse click.

        Returns:
            True if click was handled, False otherwise
        """
        screen_width, screen_height = screen_size
        self.dropdown_x = screen_width - self.width - 10

        # Check if clicking on the main button
        button_rect = pygame.Rect(
            self.dropdown_x,
            self.dropdown_y,
            self.width,
            self.item_height
        )

        if button_rect.collidepoint(pos):
            self.toggle()
            return True

        # If dropdown is open, check if clicking on an item
        if self.is_open:
            for i, game in enumerate(self.games):
                item_y = self.dropdown_y + self.item_height + i * self.item_height
                item_rect = pygame.Rect(
                    self.dropdown_x,
                    item_y,
                    self.width,
                    self.item_height
                )

                if item_rect.collidepoint(pos):
                    # Select this game
                    self.selected_index = i
                    game.on_select()
                    self.is_open = False
                    self.hovered_index = -1
                    return True

            # Clicked somewhere in dropdown area but not on an item - close it
            dropdown_height = self.item_height + len(self.games) * self.item_height
            dropdown_rect = pygame.Rect(
                self.dropdown_x,
                self.dropdown_y,
                self.width,
                dropdown_height
            )

            if not dropdown_rect.collidepoint(pos):
                # Clicked outside dropdown - close it
                self.is_open = False
                self.hovered_index = -1
                return False

        return False

    def handle_mouse_motion(self, pos: Tuple[int, int], screen_size: Tuple[int, int]):
        """Handle mouse motion for hover effects"""
        if not self.is_open:
            return

        screen_width, screen_height = screen_size
        self.dropdown_x = screen_width - self.width - 10

        self.hovered_index = -1

        for i, game in enumerate(self.games):
            item_y = self.dropdown_y + self.item_height + i * self.item_height
            item_rect = pygame.Rect(
                self.dropdown_x,
                item_y,
                self.width,
                self.item_height
            )

            if item_rect.collidepoint(pos):
                self.hovered_index = i
                break

    def render(self, screen: pygame.Surface):
        """Render the game selector dropdown"""
        if not self.font:
            self.initialize()

        screen_width, screen_height = screen.get_size()
        self.dropdown_x = screen_width - self.width - 10

        # Draw main button showing current selection
        button_rect = pygame.Rect(
            self.dropdown_x,
            self.dropdown_y,
            self.width,
            self.item_height
        )

        # Button background
        pygame.draw.rect(screen, self.bg_color, button_rect)
        pygame.draw.rect(screen, self.border_color, button_rect, 2)

        # Button text
        if self.selected_index < len(self.games):
            current_text = self.games[self.selected_index].display_name
        else:
            current_text = "Select Game"

        text_surface = self.font.render(current_text, True, self.text_color)
        text_x = self.dropdown_x + self.padding
        text_y = self.dropdown_y + (self.item_height - text_surface.get_height()) // 2
        screen.blit(text_surface, (text_x, text_y))

        # Draw dropdown arrow
        arrow_x = self.dropdown_x + self.width - 25
        arrow_y = self.dropdown_y + self.item_height // 2
        if self.is_open:
            # Up arrow
            points = [
                (arrow_x, arrow_y + 3),
                (arrow_x + 8, arrow_y - 3),
                (arrow_x + 16, arrow_y + 3)
            ]
        else:
            # Down arrow
            points = [
                (arrow_x, arrow_y - 3),
                (arrow_x + 8, arrow_y + 3),
                (arrow_x + 16, arrow_y - 3)
            ]
        pygame.draw.polygon(screen, self.text_color, points)

        # If dropdown is open, draw the options
        if self.is_open:
            for i, game in enumerate(self.games):
                item_y = self.dropdown_y + self.item_height + i * self.item_height
                item_rect = pygame.Rect(
                    self.dropdown_x,
                    item_y,
                    self.width,
                    self.item_height
                )

                # Background color based on hover/selected state
                if i == self.hovered_index:
                    bg_color = self.hover_color
                elif i == self.selected_index:
                    bg_color = self.selected_color
                else:
                    bg_color = self.bg_color

                pygame.draw.rect(screen, bg_color, item_rect)
                pygame.draw.rect(screen, self.border_color, item_rect, 1)

                # Item text
                item_text = self.font.render(game.display_name, True, self.text_color)
                item_text_x = self.dropdown_x + self.padding
                item_text_y = item_y + (self.item_height - item_text.get_height()) // 2
                screen.blit(item_text, (item_text_x, item_text_y))

                # Checkmark for selected item
                if i == self.selected_index:
                    check_x = self.dropdown_x + self.width - 20
                    check_y = item_y + self.item_height // 2
                    pygame.draw.circle(screen, (0, 255, 0), (check_x, check_y), 4)
