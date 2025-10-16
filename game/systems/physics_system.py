"""
Physics System - Updates entity positions based on velocity.
"""

from engine.ecs import System, World, Transform, Velocity


class PhysicsSystem(System):
    """
    Handles basic physics simulation (velocity, friction).

    Priority: 20
    """

    def __init__(self):
        super().__init__(priority=20)

    def update(self, world: World, dt: float) -> None:
        """Update entity positions based on velocity."""
        for entity_id, (transform, velocity) in world.query(Transform, Velocity):
            # Apply velocity to position
            transform.x += velocity.vx * dt
            transform.y += velocity.vy * dt

            # Apply friction
            velocity.vx *= velocity.friction
            velocity.vy *= velocity.friction

            # Stop if velocity is very small
            if abs(velocity.vx) < 0.1:
                velocity.vx = 0.0
            if abs(velocity.vy) < 0.1:
                velocity.vy = 0.0
