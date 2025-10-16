"""
Dear ImGui integration for debug UI in the Error Boundaries engine.
Provides engine inspection and debugging capabilities.
"""

import pygame
from typing import Optional, Callable, Dict, List, Any, Tuple


# Try to import imgui - gracefully handle if not installed
try:
    import imgui
    from imgui.integrations.pygame import PygameRenderer
    IMGUI_AVAILABLE = True
except ImportError:
    IMGUI_AVAILABLE = False
    print("Warning: imgui not available. Install with: pip install imgui[pygame]")


class ImGuiDebugger:
    """
    ImGui-based debug UI for engine inspection.
    Shows entity lists, component data, system stats, and more.
    """

    def __init__(self, window: pygame.Surface):
        """
        Initialize ImGui debugger.

        Args:
            window: Pygame window surface
        """
        self.enabled = False
        self.window = window

        if not IMGUI_AVAILABLE:
            return

        # Initialize ImGui
        imgui.create_context()
        self.impl = PygameRenderer()

        # UI state
        self.show_demo = False
        self.show_entities = True
        self.show_systems = True
        self.show_performance = True
        self.show_boundaries = True
        self.show_bots = True
        self.show_physics = False

        # Data references (set by engine)
        self.world = None
        self.boundary_manager = None
        self.bot_manager = None
        self.physics_world = None

        # Performance tracking
        self.fps_history: List[float] = []
        self.frame_time_history: List[float] = []
        self.max_history = 100

        # Custom windows
        self._custom_windows: Dict[str, Callable] = {}

    def toggle(self) -> None:
        """Toggle debug UI visibility."""
        self.enabled = not self.enabled

    def process_event(self, event: pygame.event.Event) -> bool:
        """
        Process pygame event for ImGui.

        Args:
            event: Pygame event

        Returns:
            True if event was consumed by ImGui
        """
        if not IMGUI_AVAILABLE or not self.enabled:
            return False

        return self.impl.process_event(event)

    def begin_frame(self) -> None:
        """Begin ImGui frame."""
        if not IMGUI_AVAILABLE or not self.enabled:
            return

        imgui.new_frame()

    def end_frame(self) -> None:
        """End ImGui frame and render."""
        if not IMGUI_AVAILABLE or not self.enabled:
            return

        imgui.render()
        self.impl.render(imgui.get_draw_data())

    def render(self, dt: float, fps: float) -> None:
        """
        Render debug UI.

        Args:
            dt: Delta time
            fps: Current FPS
        """
        if not IMGUI_AVAILABLE or not self.enabled:
            return

        # Update performance history
        self.fps_history.append(fps)
        self.frame_time_history.append(dt * 1000)  # ms
        if len(self.fps_history) > self.max_history:
            self.fps_history.pop(0)
            self.frame_time_history.pop(0)

        # Main menu bar
        if imgui.begin_main_menu_bar():
            if imgui.begin_menu("Windows"):
                clicked, self.show_entities = imgui.menu_item("Entities", selected=self.show_entities)
                clicked, self.show_systems = imgui.menu_item("Systems", selected=self.show_systems)
                clicked, self.show_performance = imgui.menu_item("Performance", selected=self.show_performance)
                clicked, self.show_boundaries = imgui.menu_item("Boundaries", selected=self.show_boundaries)
                clicked, self.show_bots = imgui.menu_item("Bots", selected=self.show_bots)
                clicked, self.show_physics = imgui.menu_item("Physics", selected=self.show_physics)
                imgui.separator()
                clicked, self.show_demo = imgui.menu_item("ImGui Demo", selected=self.show_demo)
                imgui.end_menu()

            # Custom windows menu
            if self._custom_windows and imgui.begin_menu("Custom"):
                for name in self._custom_windows.keys():
                    if imgui.menu_item(name)[0]:
                        pass  # Window state managed by custom code
                imgui.end_menu()

            imgui.end_main_menu_bar()

        # Render windows
        if self.show_entities:
            self._render_entities_window()

        if self.show_systems:
            self._render_systems_window()

        if self.show_performance:
            self._render_performance_window()

        if self.show_boundaries:
            self._render_boundaries_window()

        if self.show_bots:
            self._render_bots_window()

        if self.show_physics:
            self._render_physics_window()

        if self.show_demo:
            imgui.show_demo_window()

        # Render custom windows
        for name, render_func in self._custom_windows.items():
            render_func()

    def _render_entities_window(self) -> None:
        """Render entities inspection window."""
        imgui.begin("Entities", True)

        if self.world is None:
            imgui.text("No world reference")
            imgui.end()
            return

        entities = list(self.world.entities)
        imgui.text(f"Total Entities: {len(entities)}")
        imgui.separator()

        imgui.begin_child("entity_list", 0, 400, border=True)
        for entity_id in entities:
            if imgui.tree_node(f"Entity {entity_id}"):
                components = self.world.get_entity_components(entity_id)
                imgui.text(f"Components: {len(components)}")

                for component in components:
                    component_name = type(component).__name__
                    if imgui.tree_node(f"{component_name}###{entity_id}"):
                        # Show component fields
                        for attr_name in dir(component):
                            if not attr_name.startswith('_'):
                                try:
                                    value = getattr(component, attr_name)
                                    if not callable(value):
                                        imgui.text(f"  {attr_name}: {value}")
                                except:
                                    pass
                        imgui.tree_pop()

                imgui.tree_pop()
        imgui.end_child()

        imgui.end()

    def _render_systems_window(self) -> None:
        """Render systems status window."""
        imgui.begin("Systems", True)

        if self.world is None:
            imgui.text("No world reference")
            imgui.end()
            return

        imgui.text("Active Systems:")
        imgui.separator()

        # This would list registered systems if ECS tracks them
        imgui.text("System tracking not yet implemented")

        imgui.end()

    def _render_performance_window(self) -> None:
        """Render performance metrics window."""
        imgui.begin("Performance", True)

        if self.fps_history:
            avg_fps = sum(self.fps_history) / len(self.fps_history)
            min_fps = min(self.fps_history)
            max_fps = max(self.fps_history)

            imgui.text(f"FPS: {self.fps_history[-1]:.1f}")
            imgui.text(f"Avg: {avg_fps:.1f} | Min: {min_fps:.1f} | Max: {max_fps:.1f}")

            imgui.plot_lines("##fps", self.fps_history, scale_min=0, scale_max=max(max_fps, 60),
                           graph_size=(300, 80))

        imgui.separator()

        if self.frame_time_history:
            avg_frame = sum(self.frame_time_history) / len(self.frame_time_history)
            imgui.text(f"Frame Time: {self.frame_time_history[-1]:.2f}ms")
            imgui.text(f"Average: {avg_frame:.2f}ms")

            imgui.plot_lines("##frame_time", self.frame_time_history, scale_min=0,
                           scale_max=max(self.frame_time_history),
                           graph_size=(300, 80))

        imgui.separator()

        if self.world:
            imgui.text(f"Entities: {len(list(self.world.entities))}")

        if self.physics_world:
            imgui.text(f"Physics Bodies: {self.physics_world.get_body_count()}")

        imgui.end()

    def _render_boundaries_window(self) -> None:
        """Render boundary status window."""
        imgui.begin("Boundaries", True)

        if self.boundary_manager is None:
            imgui.text("No boundary manager reference")
            imgui.end()
            return

        boundaries = self.boundary_manager.boundaries
        imgui.text(f"Total Boundaries: {len(boundaries)}")
        imgui.separator()

        imgui.begin_child("boundary_list", 0, 400, border=True)
        for boundary_id, boundary in boundaries.items():
            if imgui.tree_node(f"Boundary {boundary_id}"):
                imgui.text(f"Type: {boundary.boundary_type}")
                imgui.text(f"Health: {boundary.health}/{boundary.max_health}")
                imgui.text(f"Stability: {boundary.stability:.2f}")
                imgui.text(f"Position: ({boundary.position[0]:.1f}, {boundary.position[1]:.1f})")

                # Health bar
                health_pct = boundary.health / boundary.max_health
                imgui.progress_bar(health_pct, (200, 20))

                imgui.tree_pop()
        imgui.end_child()

        imgui.end()

    def _render_bots_window(self) -> None:
        """Render bot status window."""
        imgui.begin("Bots", True)

        if self.bot_manager is None:
            imgui.text("No bot manager reference")
            imgui.end()
            return

        bots = self.bot_manager.bots
        imgui.text(f"Total Bots: {len(bots)}")
        imgui.separator()

        imgui.begin_child("bot_list", 0, 400, border=True)
        for bot_id, bot in bots.items():
            if imgui.tree_node(f"Bot {bot_id}"):
                imgui.text(f"Type: {bot.bot_type}")
                imgui.text(f"State: {bot.state}")
                imgui.text(f"Position: ({bot.position[0]:.1f}, {bot.position[1]:.1f})")
                if hasattr(bot, 'target_boundary'):
                    imgui.text(f"Target: {bot.target_boundary}")
                imgui.tree_pop()
        imgui.end_child()

        imgui.end()

    def _render_physics_window(self) -> None:
        """Render physics debug window."""
        imgui.begin("Physics", True)

        if self.physics_world is None:
            imgui.text("No physics world reference")
            imgui.end()
            return

        imgui.text(f"Bodies: {self.physics_world.get_body_count()}")

        gravity = self.physics_world.get_gravity()
        imgui.text(f"Gravity: ({gravity[0]:.1f}, {gravity[1]:.1f})")

        imgui.end()

    def add_custom_window(self, name: str, render_func: Callable) -> None:
        """
        Add a custom debug window.

        Args:
            name: Window name
            render_func: Function that renders the window content
        """
        self._custom_windows[name] = render_func

    def remove_custom_window(self, name: str) -> None:
        """Remove a custom debug window."""
        self._custom_windows.pop(name, None)

    def shutdown(self) -> None:
        """Shutdown ImGui."""
        if IMGUI_AVAILABLE and self.impl:
            self.impl.shutdown()


class ImGuiConsole:
    """ImGui-based debug console for commands and logging."""

    def __init__(self):
        """Initialize console."""
        self.visible = False
        self.input_buffer = ""
        self.history: List[str] = []
        self.commands: Dict[str, Callable] = {}
        self.max_history = 100

    def toggle(self) -> None:
        """Toggle console visibility."""
        self.visible = not self.visible

    def register_command(self, name: str, callback: Callable) -> None:
        """Register a console command."""
        self.commands[name] = callback

    def execute_command(self, command: str) -> None:
        """Execute a console command."""
        self.add_to_history(f"> {command}")

        parts = command.split()
        if not parts:
            return

        cmd_name = parts[0]
        args = parts[1:]

        if cmd_name in self.commands:
            try:
                result = self.commands[cmd_name](*args)
                if result:
                    self.add_to_history(str(result))
            except Exception as e:
                self.add_to_history(f"Error: {e}")
        else:
            self.add_to_history(f"Unknown command: {cmd_name}")

    def add_to_history(self, message: str) -> None:
        """Add message to console history."""
        self.history.append(message)
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def render(self) -> None:
        """Render console window."""
        if not IMGUI_AVAILABLE or not self.visible:
            return

        imgui.begin("Console", True)

        # History
        imgui.begin_child("console_history", 0, -30, border=True)
        for line in self.history:
            imgui.text(line)
        imgui.end_child()

        # Input
        imgui.separator()
        changed, self.input_buffer = imgui.input_text("##input", self.input_buffer, 256,
                                                      imgui.INPUT_TEXT_ENTER_RETURNS_TRUE)
        if changed and self.input_buffer:
            self.execute_command(self.input_buffer)
            self.input_buffer = ""

        imgui.end()
