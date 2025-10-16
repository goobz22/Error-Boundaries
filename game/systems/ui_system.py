"""
UI System - Handles user interface rendering and interaction.
"""

from engine.ecs import System, World, Health, Experience, PlayerTag, Inventory
from engine.subsystems.rendering import PygameRenderer


class UISystem(System):
    """
    Handles UI rendering (HUD, menus, etc.).

    Priority: 100 (runs last, draws on top of everything)
    """

    def __init__(self, renderer: PygameRenderer):
        super().__init__(priority=100)
        self.renderer = renderer
        self.show_debug = True
        self.fps = 0
        self.frame_count = 0

    def update(self, world: World, dt: float) -> None:
        """Render UI elements."""
        if not self.renderer or not self.renderer.initialized:
            return

        # Calculate FPS
        if dt > 0:
            self.fps = 1.0 / dt

        # Draw HUD for player
        for entity_id, (player, health, exp) in world.query(PlayerTag, Health, Experience):
            self._draw_player_hud(health, exp)

        # Draw debug info
        if self.show_debug:
            self._draw_debug_info(world)

    def _draw_player_hud(self, health: Health, exp: Experience) -> None:
        """Draw the player HUD (health bar, XP bar, etc.)."""
        window_width, window_height = self.renderer.get_window_size()

        # Health bar
        health_bar_x = 10
        health_bar_y = 10
        health_bar_width = 200
        health_bar_height = 20

        # Background
        self.renderer.draw_rect(
            (health_bar_x, health_bar_y, health_bar_width, health_bar_height),
            (50, 50, 50, 255),
            filled=True
        )

        # Health fill
        health_percent = health.current / health.maximum if health.maximum > 0 else 0
        fill_width = health_bar_width * health_percent
        self.renderer.draw_rect(
            (health_bar_x, health_bar_y, fill_width, health_bar_height),
            (200, 50, 50, 255),
            filled=True
        )

        # Health text
        health_text = f"HP: {int(health.current)}/{int(health.maximum)}"
        self.renderer.draw_text(
            health_text,
            (health_bar_x + health_bar_width / 2, health_bar_y + health_bar_height / 2),
            font_size=16,
            color=(255, 255, 255, 255),
            align="center"
        )

        # XP bar
        xp_bar_y = health_bar_y + health_bar_height + 5

        # Background
        self.renderer.draw_rect(
            (health_bar_x, xp_bar_y, health_bar_width, health_bar_height),
            (50, 50, 50, 255),
            filled=True
        )

        # XP fill
        xp_needed = exp.xp_to_next_level()
        xp_percent = exp.current_xp / xp_needed if xp_needed > 0 else 0
        xp_fill_width = health_bar_width * xp_percent
        self.renderer.draw_rect(
            (health_bar_x, xp_bar_y, xp_fill_width, health_bar_height),
            (100, 150, 255, 255),
            filled=True
        )

        # XP text
        xp_text = f"Level {exp.level} - XP: {exp.current_xp}/{xp_needed}"
        self.renderer.draw_text(
            xp_text,
            (health_bar_x + health_bar_width / 2, xp_bar_y + health_bar_height / 2),
            font_size=16,
            color=(255, 255, 255, 255),
            align="center"
        )

    def _draw_debug_info(self, world: World) -> None:
        """Draw debug information."""
        window_width, window_height = self.renderer.get_window_size()

        # FPS counter
        fps_text = f"FPS: {int(self.fps)}"
        self.renderer.draw_text(
            fps_text,
            (window_width - 10, 10),
            font_size=16,
            color=(0, 255, 0, 255),
            align="right"
        )

        # Entity count
        entity_count = world.get_entity_count()
        entity_text = f"Entities: {entity_count}"
        self.renderer.draw_text(
            entity_text,
            (window_width - 10, 30),
            font_size=16,
            color=(0, 255, 0, 255),
            align="right"
        )

    def toggle_debug(self) -> None:
        """Toggle debug info display."""
        self.show_debug = not self.show_debug
