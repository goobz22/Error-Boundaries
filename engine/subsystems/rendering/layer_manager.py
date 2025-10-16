"""
Layer management system for the Error Boundaries game engine.

Handles Z-ordering and rendering of game objects in layers.
"""

from typing import List, Dict, Callable, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import IntEnum


class RenderLayer(IntEnum):
    """Predefined render layers with Z-ordering."""

    BACKGROUND = 0
    BACKGROUND_EFFECTS = 10
    TERRAIN = 20
    SHADOWS = 30
    ENTITIES = 40
    PLAYER = 50
    PROJECTILES = 60
    PARTICLES = 70
    EFFECTS = 80
    UI_BACKGROUND = 90
    UI = 100
    UI_OVERLAY = 110
    DEBUG = 120


@dataclass(order=True)
class Renderable:
    """
    A renderable object with layer and depth information.

    Objects are sorted first by layer, then by depth within the layer.
    """

    layer: int
    depth: float = 0.0  # For sorting within a layer (higher = in front)
    render_func: Callable[[], None] = field(compare=False, default=lambda: None)
    entity_id: Optional[str] = field(compare=False, default=None)
    position: Tuple[float, float] = field(compare=False, default=(0.0, 0.0))

    def render(self) -> None:
        """Execute the render function."""
        if self.render_func:
            self.render_func()


class LayerManager:
    """
    Manages rendering layers and sorting of renderable objects.

    Provides efficient sorting and rendering of objects based on their
    layer and depth values.
    """

    def __init__(self):
        """Initialize the layer manager."""
        self.renderables: List[Renderable] = []
        self.layers_enabled: Dict[int, bool] = {}
        self._needs_sort: bool = False

    def add(
        self,
        render_func: Callable[[], None],
        layer: int = RenderLayer.ENTITIES,
        depth: float = 0.0,
        entity_id: Optional[str] = None,
        position: Tuple[float, float] = (0.0, 0.0)
    ) -> Renderable:
        """
        Add a renderable object to the layer manager.

        Args:
            render_func: Function to call when rendering
            layer: Render layer (lower numbers render first)
            depth: Depth within the layer (higher = in front)
            entity_id: Optional ID for later removal
            position: World position (for culling)

        Returns:
            The created Renderable object
        """
        renderable = Renderable(
            layer=layer,
            depth=depth,
            render_func=render_func,
            entity_id=entity_id,
            position=position
        )
        self.renderables.append(renderable)
        self._needs_sort = True
        return renderable

    def remove(self, renderable: Renderable) -> bool:
        """
        Remove a renderable object.

        Args:
            renderable: The Renderable to remove

        Returns:
            True if removed, False if not found
        """
        try:
            self.renderables.remove(renderable)
            return True
        except ValueError:
            return False

    def remove_by_id(self, entity_id: str) -> int:
        """
        Remove all renderables with the given entity ID.

        Args:
            entity_id: Entity ID to remove

        Returns:
            Number of renderables removed
        """
        initial_count = len(self.renderables)
        self.renderables = [r for r in self.renderables if r.entity_id != entity_id]
        return initial_count - len(self.renderables)

    def clear(self) -> None:
        """Remove all renderables."""
        self.renderables.clear()
        self._needs_sort = False

    def clear_layer(self, layer: int) -> None:
        """
        Remove all renderables from a specific layer.

        Args:
            layer: Layer to clear
        """
        self.renderables = [r for r in self.renderables if r.layer != layer]

    def set_layer_enabled(self, layer: int, enabled: bool) -> None:
        """
        Enable or disable rendering of a specific layer.

        Args:
            layer: Layer to enable/disable
            enabled: Whether the layer should be rendered
        """
        self.layers_enabled[layer] = enabled

    def is_layer_enabled(self, layer: int) -> bool:
        """
        Check if a layer is enabled for rendering.

        Args:
            layer: Layer to check

        Returns:
            True if enabled (default), False if disabled
        """
        return self.layers_enabled.get(layer, True)

    def render_all(self, camera_bounds: Optional[Tuple[float, float, float, float]] = None) -> None:
        """
        Render all objects in order.

        Args:
            camera_bounds: Optional (min_x, min_y, max_x, max_y) for culling
        """
        # Sort if needed
        if self._needs_sort:
            self.renderables.sort()
            self._needs_sort = False

        # Render each object
        for renderable in self.renderables:
            # Skip disabled layers
            if not self.is_layer_enabled(renderable.layer):
                continue

            # Optional frustum culling
            if camera_bounds:
                if not self._is_in_bounds(renderable.position, camera_bounds):
                    continue

            # Render the object
            renderable.render()

    def render_layer(self, layer: int, camera_bounds: Optional[Tuple[float, float, float, float]] = None) -> None:
        """
        Render only objects in a specific layer.

        Args:
            layer: Layer to render
            camera_bounds: Optional (min_x, min_y, max_x, max_y) for culling
        """
        # Sort if needed
        if self._needs_sort:
            self.renderables.sort()
            self._needs_sort = False

        # Skip if layer is disabled
        if not self.is_layer_enabled(layer):
            return

        # Render objects in the specified layer
        for renderable in self.renderables:
            if renderable.layer != layer:
                continue

            # Optional frustum culling
            if camera_bounds:
                if not self._is_in_bounds(renderable.position, camera_bounds):
                    continue

            # Render the object
            renderable.render()

    def render_layers(self, layers: List[int], camera_bounds: Optional[Tuple[float, float, float, float]] = None) -> None:
        """
        Render only objects in the specified layers.

        Args:
            layers: List of layers to render
            camera_bounds: Optional (min_x, min_y, max_x, max_y) for culling
        """
        # Sort if needed
        if self._needs_sort:
            self.renderables.sort()
            self._needs_sort = False

        layer_set = set(layers)

        # Render objects in the specified layers
        for renderable in self.renderables:
            if renderable.layer not in layer_set:
                continue

            # Skip disabled layers
            if not self.is_layer_enabled(renderable.layer):
                continue

            # Optional frustum culling
            if camera_bounds:
                if not self._is_in_bounds(renderable.position, camera_bounds):
                    continue

            # Render the object
            renderable.render()

    def update_depth(self, renderable: Renderable, new_depth: float) -> None:
        """
        Update the depth of a renderable object.

        Args:
            renderable: The Renderable to update
            new_depth: New depth value
        """
        renderable.depth = new_depth
        self._needs_sort = True

    def update_layer(self, renderable: Renderable, new_layer: int) -> None:
        """
        Move a renderable to a different layer.

        Args:
            renderable: The Renderable to update
            new_layer: New layer value
        """
        renderable.layer = new_layer
        self._needs_sort = True

    def update_position(self, renderable: Renderable, position: Tuple[float, float]) -> None:
        """
        Update the position of a renderable (for culling).

        Args:
            renderable: The Renderable to update
            position: New position
        """
        renderable.position = position

    def get_renderable_count(self) -> int:
        """
        Get the total number of renderables.

        Returns:
            Number of renderables
        """
        return len(self.renderables)

    def get_layer_count(self, layer: int) -> int:
        """
        Get the number of renderables in a specific layer.

        Args:
            layer: Layer to count

        Returns:
            Number of renderables in the layer
        """
        return sum(1 for r in self.renderables if r.layer == layer)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the layer manager.

        Returns:
            Dictionary with statistics
        """
        layer_counts: Dict[int, int] = {}
        for renderable in self.renderables:
            layer_counts[renderable.layer] = layer_counts.get(renderable.layer, 0) + 1

        return {
            "total_renderables": len(self.renderables),
            "needs_sort": self._needs_sort,
            "layer_counts": layer_counts,
            "enabled_layers": [layer for layer, enabled in self.layers_enabled.items() if enabled],
            "disabled_layers": [layer for layer, enabled in self.layers_enabled.items() if not enabled]
        }

    @staticmethod
    def _is_in_bounds(position: Tuple[float, float], bounds: Tuple[float, float, float, float]) -> bool:
        """
        Check if a position is within the given bounds.

        Args:
            position: (x, y) position
            bounds: (min_x, min_y, max_x, max_y)

        Returns:
            True if position is within bounds
        """
        return (
            bounds[0] <= position[0] <= bounds[2] and
            bounds[1] <= position[1] <= bounds[3]
        )
