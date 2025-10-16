"""
Progression System - Handles leveling, XP, and skill progression.
"""

from engine.ecs import System, World, Experience, Skills, Stats, PlayerTag
from engine.core.event_bus import get_event_bus


class ProgressionSystem(System):
    """
    Handles XP gain, leveling, and skill progression.

    Priority: 70
    """

    def __init__(self):
        super().__init__(priority=70)
        self.event_bus = get_event_bus()

    def update(self, world: World, dt: float) -> None:
        """Update progression logic."""
        # Check for level ups
        for entity_id, (exp,) in world.query(Experience):
            while exp.can_level_up():
                self._level_up(world, entity_id, exp)

    def _level_up(self, world: World, entity_id: str, exp: Experience) -> None:
        """Process a level up for an entity."""
        # Deduct XP
        xp_needed = exp.xp_to_next_level()
        exp.current_xp -= xp_needed
        exp.level += 1
        exp.skill_points += 3

        # Increase stats
        stats = world.get_component(entity_id, Stats)
        if stats:
            stats.strength += 1
            stats.agility += 1
            stats.intelligence += 1
            stats.vitality += 1
            stats.luck += 1

        # TODO: Publish level up event using new event system

    def grant_xp(self, world: World, entity_id: str, amount: int) -> None:
        """Grant XP to an entity."""
        exp = world.get_component(entity_id, Experience)
        if not exp:
            return

        exp.current_xp += amount
        exp.total_xp += amount

        # TODO: Publish XP gained event using new event system

    def improve_skill(self, world: World, entity_id: str, skill_name: str, amount: int) -> bool:
        """
        Improve a skill for an entity.

        Returns:
            True if skill was improved successfully
        """
        skills = world.get_component(entity_id, Skills)
        if not skills or not hasattr(skills, skill_name):
            return False

        current = getattr(skills, skill_name)
        if current >= skills.max_skill_level:
            return False

        new_value = min(skills.max_skill_level, current + amount)
        setattr(skills, skill_name, new_value)

        # TODO: Publish skill improved event using new event system

        return True
