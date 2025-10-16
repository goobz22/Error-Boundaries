"""
Progression System - Manages XP, leveling, and skill progression.

Handles experience points, level-ups, skill points, and programming-themed skills.
"""

from engine.ecs import System, World, Experience, Skills, Stats, Health, PlayerTag
from engine.core import get_event_bus, GameEvent, Event


class ProgressionSystem(System):
    """
    System for managing player progression.

    Features:
    - XP tracking and leveling
    - Skill points allocation
    - Programming-themed skills
    - Stat increases on level up
    """

    # Skill definitions
    SKILLS = {
        "syntax_mastery": {
            "name": "Syntax Mastery",
            "description": "Improves ability to spot and fix syntax errors",
            "stat_bonus": "intelligence",
            "bonus_per_level": 1
        },
        "logic_guru": {
            "name": "Logic Guru",
            "description": "Enhances logical thinking and problem-solving",
            "stat_bonus": "intelligence",
            "bonus_per_level": 1
        },
        "performance_wizard": {
            "name": "Performance Wizard",
            "description": "Optimizes combat performance and efficiency",
            "stat_bonus": "agility",
            "bonus_per_level": 1
        },
        "debugger": {
            "name": "Debugger",
            "description": "Master of finding and fixing bugs",
            "stat_bonus": "vitality",
            "bonus_per_level": 1
        }
    }

    def __init__(self):
        super().__init__(priority=20)
        self.event_bus = get_event_bus()

        # Subscribe to XP gain events
        self.event_bus.subscribe(GameEvent.XP_GAINED, self._on_xp_gained)

    def update(self, world: World, dt: float) -> None:
        """Update progression system."""
        if not self.enabled:
            return

        # Check for level-ups
        for entity_id, (experience,) in world.query(Experience):
            if experience.can_level_up():
                self._process_level_up(world, entity_id, experience)

    def grant_xp(self, world: World, entity_id: str, amount: int, source: str = "unknown") -> bool:
        """
        Grant experience points to an entity.

        Args:
            world: ECS world
            entity_id: Entity to grant XP to
            amount: Amount of XP to grant
            source: Source of XP (combat, quest, error_fix, etc.)

        Returns:
            True if XP was granted
        """
        experience = world.get_component(entity_id, Experience)
        if not experience:
            return False

        experience.current_xp += amount
        experience.total_xp += amount

        # Publish XP gained event
        self.event_bus.publish(GameEvent.XP_GAINED, {
            "entity_id": entity_id,
            "amount": amount,
            "source": source,
            "total_xp": experience.total_xp,
            "current_level": experience.level
        })

        return True

    def level_up(self, world: World, entity_id: str) -> bool:
        """
        Manually trigger a level up.

        Args:
            world: ECS world
            entity_id: Entity to level up

        Returns:
            True if level up was successful
        """
        experience = world.get_component(entity_id, Experience)
        if not experience:
            return False

        if not experience.can_level_up():
            return False

        self._process_level_up(world, entity_id, experience)
        return True

    def _process_level_up(self, world: World, entity_id: str, experience: Experience) -> None:
        """Process a level up."""
        # Calculate XP to next level before leveling
        xp_required = experience.xp_to_next_level()

        # Level up
        old_level = experience.level
        experience.level += 1
        experience.current_xp -= xp_required

        # Grant skill points (1 per level)
        experience.skill_points += 1

        # Increase stats
        stats = world.get_component(entity_id, Stats)
        if stats:
            # Base stat increases per level
            stats.strength += 2
            stats.agility += 2
            stats.intelligence += 2
            stats.vitality += 2
            stats.luck += 1

        # Increase max health
        health = world.get_component(entity_id, Health)
        if health:
            health_increase = 20
            health.maximum += health_increase
            health.current += health_increase  # Also heal on level up

        # Publish level up event
        self.event_bus.publish(GameEvent.LEVEL_UP, {
            "entity_id": entity_id,
            "old_level": old_level,
            "new_level": experience.level,
            "skill_points_gained": 1
        })

        print(f"Level up! Now level {experience.level}")

        # Check if can level up again (in case of massive XP gain)
        if experience.can_level_up():
            self._process_level_up(world, entity_id, experience)

    def improve_skill(self, world: World, entity_id: str, skill_name: str, points: int = 1) -> bool:
        """
        Improve a skill using skill points.

        Args:
            world: ECS world
            entity_id: Entity to improve skill for
            skill_name: Name of skill to improve
            points: Number of points to invest

        Returns:
            True if skill was improved
        """
        experience = world.get_component(entity_id, Experience)
        skills = world.get_component(entity_id, Skills)

        if not experience or not skills:
            return False

        # Check if enough skill points
        if experience.skill_points < points:
            print(f"Not enough skill points (have {experience.skill_points}, need {points})")
            return False

        # Check if skill exists
        if not hasattr(skills, skill_name):
            print(f"Unknown skill: {skill_name}")
            return False

        # Check max skill level
        current_level = getattr(skills, skill_name)
        if current_level + points > skills.max_skill_level:
            print(f"Skill {skill_name} is already at max level")
            return False

        # Improve skill
        setattr(skills, skill_name, current_level + points)
        experience.skill_points -= points

        # Apply stat bonuses
        if skill_name in self.SKILLS:
            skill_info = self.SKILLS[skill_name]
            if "stat_bonus" in skill_info:
                stats = world.get_component(entity_id, Stats)
                if stats:
                    stat_name = skill_info["stat_bonus"]
                    bonus = skill_info["bonus_per_level"] * points
                    current_stat = getattr(stats, stat_name)
                    setattr(stats, stat_name, current_stat + bonus)

        # Publish skill improved event
        self.event_bus.publish(GameEvent.SKILL_IMPROVED, {
            "entity_id": entity_id,
            "skill_name": skill_name,
            "old_level": current_level,
            "new_level": current_level + points,
            "points_spent": points
        })

        print(f"Improved {skill_name} to level {current_level + points}")
        return True

    def grant_skill_points(self, world: World, entity_id: str, points: int) -> bool:
        """
        Grant skill points to an entity.

        Args:
            world: ECS world
            entity_id: Entity to grant points to
            points: Number of skill points

        Returns:
            True if points were granted
        """
        experience = world.get_component(entity_id, Experience)
        if not experience:
            return False

        experience.skill_points += points

        self.event_bus.publish(GameEvent.SKILL_POINT_GAINED, {
            "entity_id": entity_id,
            "amount": points
        })

        return True

    def get_skill_level(self, world: World, entity_id: str, skill_name: str) -> int:
        """
        Get the level of a specific skill.

        Args:
            world: ECS world
            entity_id: Entity to check
            skill_name: Name of skill

        Returns:
            Skill level (0 if not found)
        """
        skills = world.get_component(entity_id, Skills)
        if not skills:
            return 0

        if not hasattr(skills, skill_name):
            return 0

        return getattr(skills, skill_name)

    def get_skill_info(self, skill_name: str) -> dict:
        """
        Get information about a skill.

        Args:
            skill_name: Name of skill

        Returns:
            Skill information dictionary
        """
        return self.SKILLS.get(skill_name, {})

    def get_all_skills(self) -> dict:
        """Get all available skills."""
        return self.SKILLS.copy()

    def reset_skills(self, world: World, entity_id: str) -> bool:
        """
        Reset all skills and refund skill points.

        Args:
            world: ECS world
            entity_id: Entity to reset skills for

        Returns:
            True if skills were reset
        """
        skills = world.get_component(entity_id, Skills)
        experience = world.get_component(entity_id, Experience)

        if not skills or not experience:
            return False

        # Calculate total skill points invested
        total_invested = (
            skills.syntax_mastery +
            skills.logic_guru +
            skills.performance_wizard +
            skills.debugger
        )

        # Reset skills
        skills.syntax_mastery = 0
        skills.logic_guru = 0
        skills.performance_wizard = 0
        skills.debugger = 0

        # Refund skill points
        experience.skill_points += total_invested

        print(f"Skills reset! Refunded {total_invested} skill points")
        return True

    def get_progression_summary(self, world: World, entity_id: str) -> dict:
        """
        Get a summary of an entity's progression.

        Args:
            world: ECS world
            entity_id: Entity to get summary for

        Returns:
            Dictionary with progression information
        """
        experience = world.get_component(entity_id, Experience)
        skills = world.get_component(entity_id, Skills)
        stats = world.get_component(entity_id, Stats)

        if not experience:
            return {}

        result = {
            "level": experience.level,
            "current_xp": experience.current_xp,
            "total_xp": experience.total_xp,
            "xp_to_next_level": experience.xp_to_next_level(),
            "xp_progress_percent": (experience.current_xp / experience.xp_to_next_level()) * 100,
            "skill_points": experience.skill_points,
        }

        if skills:
            result["skills"] = {
                "syntax_mastery": skills.syntax_mastery,
                "logic_guru": skills.logic_guru,
                "performance_wizard": skills.performance_wizard,
                "debugger": skills.debugger,
            }

        if stats:
            result["stats"] = {
                "strength": stats.strength,
                "agility": stats.agility,
                "intelligence": stats.intelligence,
                "vitality": stats.vitality,
                "luck": stats.luck,
            }

        return result

    def _on_xp_gained(self, event: Event) -> None:
        """Handle XP gained events (for logging, achievements, etc.)."""
        # This is a hook for future features like achievements
        pass

    def shutdown(self) -> None:
        """Clean up event subscriptions."""
        self.event_bus.unsubscribe(GameEvent.XP_GAINED, self._on_xp_gained)
