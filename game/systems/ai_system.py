"""
AI System - Controls NPC and enemy behavior.
"""

from engine.ecs import System, World, AI, Transform, Velocity, Combat


class AISystem(System):
    """
    Handles AI behavior for NPCs and enemies.

    Priority: 10
    """

    def __init__(self):
        super().__init__(priority=10)

    def update(self, world: World, dt: float) -> None:
        """Update AI entities."""
        # Stub implementation for now
        # TODO: Implement AI behaviors (idle, patrol, chase, attack, flee)

        for entity_id, (ai, transform, velocity) in world.query(AI, Transform, Velocity):
            ai.state_timer += dt

            # Simple behavior based on type
            if ai.behavior_type == "idle":
                # Stay still
                velocity.vx = 0
                velocity.vy = 0

            elif ai.behavior_type == "patrol":
                # Simple patrol stub
                # TODO: Implement patrol path following
                pass

            elif ai.behavior_type == "chase":
                # Chase target entity
                # TODO: Implement chase behavior
                pass

            elif ai.behavior_type == "attack":
                # Attack target
                # TODO: Implement attack behavior
                pass

            elif ai.behavior_type == "flee":
                # Run away from target
                # TODO: Implement flee behavior
                pass
