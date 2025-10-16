"""
Bug Fixing System - Handles error entities and debug mechanics.
"""

from engine.ecs import System, World, ErrorEntity, Transform, PlayerTag, Skills, Experience
from engine.core.event_bus import get_event_bus


class BugFixingSystem(System):
    """
    Handles error entities and the debugging gameplay mechanic.

    Priority: 80
    """

    def __init__(self):
        super().__init__(priority=80)
        self.event_bus = get_event_bus()

    def update(self, world: World, dt: float) -> None:
        """Update bug fixing logic."""
        # Stub implementation
        # TODO: Implement error entity interaction, debugging minigames, rewards
        pass

    def attempt_fix(self, world: World, player_id: str, error_entity_id: str) -> bool:
        """
        Attempt to fix an error entity.

        Returns:
            True if fix was successful
        """
        # Stub
        # TODO: Implement debugging challenge
        # For now, just return success
        return True

    def fix_error(self, world: World, player_id: str, error_entity_id: str) -> None:
        """Fix an error and grant rewards."""
        error = world.get_component(error_entity_id, ErrorEntity)
        if not error:
            return

        # Grant rewards
        exp = world.get_component(player_id, Experience)
        if exp:
            exp.current_xp += error.xp_reward
            exp.total_xp += error.xp_reward

        skills = world.get_component(player_id, Skills)
        if skills and hasattr(skills, error.skill_reward):
            current = getattr(skills, error.skill_reward)
            new_value = min(skills.max_skill_level, current + error.skill_reward_amount)
            setattr(skills, error.skill_reward, new_value)

        # Remove error entity
        world.destroy_entity(error_entity_id)

        # Publish event (commented out as GameEvent enum doesn't have ERROR_FIXED)
        # self.event_bus.publish(GameEvent.ERROR_FIXED, {
        #     "player_id": player_id,
        #     "error_entity_id": error_entity_id,
        #     "xp_reward": error.xp_reward
        # })
