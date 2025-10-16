"""
Rendering System - Handles all rendering and drawing.
"""

from engine.ecs import System, World, Transform, Renderable
from engine.subsystems.rendering import PygameRenderer


class RenderingSystem(System):
    """
    Handles rendering all entities with Transform and Renderable components.

    Priority: 90 (runs late, after all logic updates)
    """

    def __init__(self, renderer: PygameRenderer):
        super().__init__(priority=90)
        self.renderer = renderer
        self.frame_count = 0

    def update(self, world: World, dt: float) -> None:
        """Render all visible entities."""
        if not self.renderer or not self.renderer.initialized:
            return

        # Sort entities by layer for proper draw order
        entities_to_draw = []
        for entity_id, (transform, renderable) in world.query(Transform, Renderable):
            if renderable.visible:
                entities_to_draw.append((entity_id, transform, renderable))

        # Sort by layer (lower layers draw first)
        entities_to_draw.sort(key=lambda x: x[2].layer)

        # Draw all entities
        for entity_id, transform, renderable in entities_to_draw:
            # If no sprite or sprite not found, draw primitive shape
            if not renderable.sprite_path:
                self.renderer.draw_primitive_shape(
                    shape=renderable.shape,
                    position=(transform.x, transform.y),
                    size=renderable.size,
                    color=renderable.color,
                    rotation=transform.rotation,
                    shape_parts=renderable.shape_parts if hasattr(renderable, 'shape_parts') else []
                )
            else:
                self.renderer.draw_sprite(
                    sprite_name=renderable.sprite_path,
                    position=(transform.x, transform.y),
                    rotation=transform.rotation,
                    scale=(transform.scale_x, transform.scale_y),
                    tint=renderable.color,
                    flip_x=renderable.flip_x,
                    flip_y=renderable.flip_y
                )
