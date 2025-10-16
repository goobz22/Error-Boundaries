"""
Combat System - Manages combat, damage, and death.

Handles damage calculation, health management, death processing,
and combat timing.
"""

import random
from engine.ecs import System, World, Combat, Health, Stats, Transform, Tags
from engine.core import get_event_bus, GameEvent


class CombatSystem(System):
    """
    System for managing combat mechanics.

    Features:
    - Damage calculation with stats
    - Critical hits
    - Attack cooldowns
    - Faction-based targeting
    - Death handling
    """

    def __init__(self):
        super().__init__(priority=40)
        self.event_bus = get_event_bus()
        self.current_time = 0.0

    def update(self, world: World, dt: float) -> None:
        """Update combat system."""
        if not self.enabled:
            return

        self.current_time += dt

        # Process combat entities
        for entity_id, (combat, health) in world.query(Combat, Health):
            if not health.is_alive:
                continue

            # Check if entity wants to attack
            if combat.can_attack and combat.target_entity_id:
                self._process_attack(world, entity_id, combat, health)

        # Clean up dead entities
        self._process_deaths(world)

    def deal_damage(self, world: World, target_id: str, damage: float,
                   attacker_id: str = None, damage_type: str = "physical") -> bool:
        """
        Deal damage to an entity.

        Args:
            world: ECS world
            target_id: Entity to damage
            damage: Amount of damage
            attacker_id: Entity dealing damage (optional)
            damage_type: Type of damage (physical, magic, etc.)

        Returns:
            True if damage was dealt
        """
        health = world.get_component(target_id, Health)
        if not health:
            return False

        if health.invulnerable:
            return False

        # Calculate final damage with target's stats
        final_damage = damage
        stats = world.get_component(target_id, Stats)
        if stats:
            # Apply defense reduction
            defense_reduction = stats.defense * 0.1
            final_damage = max(1, damage - defense_reduction)

        # Apply damage
        old_health = health.current
        health.current = max(0, health.current - final_damage)

        # Check for critical hit
        is_critical = False
        if attacker_id:
            attacker_stats = world.get_component(attacker_id, Stats)
            if attacker_stats:
                is_critical = random.random() < attacker_stats.critical_chance

            if is_critical:
                final_damage *= 2.0
                health.current = max(0, old_health - final_damage)
                self.event_bus.publish(GameEvent.CRITICAL_HIT, {
                    "attacker_id": attacker_id,
                    "target_id": target_id,
                    "damage": final_damage
                })

        # Publish damage event
        self.event_bus.publish(GameEvent.ENTITY_DAMAGED, {
            "entity_id": target_id,
            "attacker_id": attacker_id,
            "damage": final_damage,
            "damage_type": damage_type,
            "is_critical": is_critical
        })

        self.event_bus.publish(GameEvent.DAMAGE_DEALT, {
            "attacker_id": attacker_id,
            "target_id": target_id,
            "damage": final_damage,
            "damage_type": damage_type
        })

        # Check for death
        if not health.is_alive:
            self._handle_death(world, target_id, attacker_id)

        return True

    def heal(self, world: World, target_id: str, amount: float,
            source: str = "unknown") -> bool:
        """
        Heal an entity.

        Args:
            world: ECS world
            target_id: Entity to heal
            amount: Amount of healing
            source: Source of healing

        Returns:
            True if healing was applied
        """
        health = world.get_component(target_id, Health)
        if not health:
            return False

        old_health = health.current
        health.current = min(health.current + amount, health.maximum)
        actual_heal = health.current - old_health

        if actual_heal > 0:
            self.event_bus.publish(GameEvent.ENTITY_HEALED, {
                "entity_id": target_id,
                "amount": actual_heal,
                "source": source
            })

        return True

    def set_target(self, world: World, attacker_id: str, target_id: str) -> bool:
        """
        Set a combat target.

        Args:
            world: ECS world
            attacker_id: Entity attacking
            target_id: Entity being targeted

        Returns:
            True if target was set
        """
        combat = world.get_component(attacker_id, Combat)
        if not combat:
            return False

        # Check if target is valid
        if not world.entity_exists(target_id):
            return False

        combat.target_entity_id = target_id
        return True

    def clear_target(self, world: World, attacker_id: str) -> bool:
        """
        Clear combat target.

        Args:
            world: ECS world
            attacker_id: Entity to clear target from

        Returns:
            True if target was cleared
        """
        combat = world.get_component(attacker_id, Combat)
        if not combat:
            return False

        combat.target_entity_id = ""
        return True

    def can_attack(self, world: World, attacker_id: str) -> bool:
        """
        Check if an entity can attack now.

        Args:
            world: ECS world
            attacker_id: Entity to check

        Returns:
            True if entity can attack
        """
        combat = world.get_component(attacker_id, Combat)
        if not combat or not combat.can_attack:
            return False

        # Check attack cooldown
        time_since_last_attack = self.current_time - combat.last_attack_time
        attack_cooldown = 1.0 / combat.attack_speed

        return time_since_last_attack >= attack_cooldown

    def _process_attack(self, world: World, attacker_id: str,
                       combat: Combat, attacker_health: Health) -> None:
        """Process an attack attempt."""
        # Check if target is valid
        if not world.entity_exists(combat.target_entity_id):
            combat.target_entity_id = ""
            return

        # Check attack cooldown
        if not self.can_attack(world, attacker_id):
            return

        # Check range
        attacker_transform = world.get_component(attacker_id, Transform)
        target_transform = world.get_component(combat.target_entity_id, Transform)

        if attacker_transform and target_transform:
            distance = self._calculate_distance(
                attacker_transform.x, attacker_transform.y,
                target_transform.x, target_transform.y
            )

            if distance > combat.attack_range:
                return  # Out of range

        # Calculate damage
        damage = combat.attack_power
        attacker_stats = world.get_component(attacker_id, Stats)
        if attacker_stats:
            damage += attacker_stats.physical_damage

        # Deal damage
        self.deal_damage(world, combat.target_entity_id, damage, attacker_id)

        # Update last attack time
        combat.last_attack_time = self.current_time

        # Publish attack event
        self.event_bus.publish(GameEvent.ATTACK_PERFORMED, {
            "attacker_id": attacker_id,
            "target_id": combat.target_entity_id,
            "damage": damage
        })

    def _handle_death(self, world: World, entity_id: str, killer_id: str = None) -> None:
        """Handle entity death."""
        # Get entity type for quest tracking
        entity_type = "unknown"
        tags = world.get_component(entity_id, Tags)
        if tags and tags.tags:
            entity_type = next(iter(tags.tags), "unknown")

        # Publish death event
        self.event_bus.publish(GameEvent.ENTITY_DIED, {
            "entity_id": entity_id,
            "killer_id": killer_id,
            "entity_type": entity_type
        })

        # Clear combat target for this entity
        combat = world.get_component(entity_id, Combat)
        if combat:
            combat.can_attack = False
            combat.target_entity_id = ""

    def _process_deaths(self, world: World) -> None:
        """Process and clean up dead entities."""
        # Find all dead entities
        dead_entities = []
        for entity_id, (health,) in world.query(Health):
            if not health.is_alive:
                dead_entities.append(entity_id)

        # Deactivate or destroy dead entities
        for entity_id in dead_entities:
            # For now, just deactivate (could add corpse handling, loot drops, etc.)
            world.deactivate_entity(entity_id)

    def _calculate_distance(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """Calculate distance between two points."""
        dx = x2 - x1
        dy = y2 - y1
        return (dx * dx + dy * dy) ** 0.5

    def get_entities_in_range(self, world: World, x: float, y: float,
                             range_distance: float, faction: str = None) -> list[str]:
        """
        Get all combat entities within range of a point.

        Args:
            world: ECS world
            x: X position
            y: Y position
            range_distance: Maximum distance
            faction: Filter by faction (optional)

        Returns:
            List of entity IDs
        """
        entities = []

        for entity_id, (transform, combat, health) in world.query(Transform, Combat, Health):
            if not health.is_alive:
                continue

            # Check faction
            if faction and combat.faction == faction:
                continue

            # Check distance
            distance = self._calculate_distance(x, y, transform.x, transform.y)
            if distance <= range_distance:
                entities.append(entity_id)

        return entities

    def get_nearest_enemy(self, world: World, entity_id: str, max_range: float = None) -> str:
        """
        Get the nearest enemy entity.

        Args:
            world: ECS world
            entity_id: Entity to find enemies for
            max_range: Maximum search range (optional)

        Returns:
            Entity ID of nearest enemy, or empty string
        """
        transform = world.get_component(entity_id, Transform)
        combat = world.get_component(entity_id, Combat)

        if not transform or not combat:
            return ""

        my_faction = combat.faction
        nearest_id = ""
        nearest_distance = float('inf')

        for target_id, (target_transform, target_combat, target_health) in world.query(
            Transform, Combat, Health
        ):
            if target_id == entity_id:
                continue

            if not target_health.is_alive:
                continue

            # Check if different faction
            if target_combat.faction == my_faction:
                continue

            # Skip neutral factions attacking neutral
            if my_faction == "neutral" and target_combat.faction == "neutral":
                continue

            # Calculate distance
            distance = self._calculate_distance(
                transform.x, transform.y,
                target_transform.x, target_transform.y
            )

            # Check max range
            if max_range and distance > max_range:
                continue

            # Update nearest
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_id = target_id

        return nearest_id
