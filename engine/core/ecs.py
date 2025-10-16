"""
Entity Component System (ECS) Implementation for Error Boundaries Game Engine.

This module provides a complete ECS architecture with:
- Entity management with unique IDs
- Component-based composition
- Efficient query system using sets and dictionaries
- System base class for game logic
- Common game components (Transform, Renderable, PhysicsBody, etc.)
"""

from __future__ import annotations
from typing import Dict, Set, List, Type, Optional, Any, Tuple, Iterator
from dataclasses import dataclass, field, asdict
from abc import ABC, abstractmethod
import json
from enum import Enum


class EntityState(Enum):
    """Entity lifecycle states."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_DESTROY = "pending_destroy"


class Entity:
    """
    Represents a game entity with a unique ID and active state.

    Entities are simple containers for components and don't contain game logic.
    """

    _next_id: int = 1

    def __init__(self, entity_id: Optional[int] = None) -> None:
        """
        Initialize an entity.

        Args:
            entity_id: Optional entity ID. If None, auto-generates a unique ID.
        """
        if entity_id is not None:
            self.id = entity_id
            Entity._next_id = max(Entity._next_id, entity_id + 1)
        else:
            self.id = Entity._next_id
            Entity._next_id += 1

        self.active: bool = True
        self.state: EntityState = EntityState.ACTIVE
        self.tags: Set[str] = set()

    def __eq__(self, other: object) -> bool:
        """Check equality based on entity ID."""
        if not isinstance(other, Entity):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        """Hash based on entity ID for use in sets and dicts."""
        return hash(self.id)

    def __repr__(self) -> str:
        """String representation of the entity."""
        return f"Entity(id={self.id}, active={self.active}, state={self.state.value})"

    @staticmethod
    def reset_id_counter() -> None:
        """Reset the entity ID counter (useful for testing)."""
        Entity._next_id = 1


class Component(ABC):
    """
    Base class for all components.

    Components are pure data containers that define entity properties.
    They should not contain game logic.
    """

    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize component to dictionary.

        Returns:
            Dictionary representation of the component.
        """
        if hasattr(self, '__dataclass_fields__'):
            return asdict(self)
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Component:
        """
        Deserialize component from dictionary.

        Args:
            data: Dictionary containing component data.

        Returns:
            Component instance.
        """
        return cls(**data)


# ============================================================================
# COMMON COMPONENTS
# ============================================================================

@dataclass
class Transform(Component):
    """
    Position, rotation, and scale in 2D space.
    """
    x: float = 0.0
    y: float = 0.0
    rotation: float = 0.0  # Degrees
    scale_x: float = 1.0
    scale_y: float = 1.0
    layer: int = 0  # Z-order for rendering

    def set_position(self, x: float, y: float) -> None:
        """Set the position."""
        self.x = x
        self.y = y

    def translate(self, dx: float, dy: float) -> None:
        """Move by a delta."""
        self.x += dx
        self.y += dy

    def distance_to(self, other: Transform) -> float:
        """Calculate distance to another transform."""
        import math
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)


@dataclass
class Renderable(Component):
    """
    Visual representation of an entity.
    """
    sprite: str = ""
    color: Tuple[int, int, int, int] = (255, 255, 255, 255)  # RGBA
    visible: bool = True
    width: int = 32
    height: int = 32
    flip_x: bool = False
    flip_y: bool = False
    animation_state: str = "idle"
    animation_frame: int = 0
    animation_speed: float = 1.0


@dataclass
class PhysicsBody(Component):
    """
    Physics properties for an entity.
    """
    velocity_x: float = 0.0
    velocity_y: float = 0.0
    acceleration_x: float = 0.0
    acceleration_y: float = 0.0
    mass: float = 1.0
    friction: float = 0.0
    restitution: float = 0.0  # Bounciness
    is_kinematic: bool = False  # If True, not affected by forces
    is_static: bool = False  # If True, doesn't move at all
    gravity_scale: float = 1.0
    max_velocity_x: float = 500.0
    max_velocity_y: float = 1000.0

    def apply_force(self, fx: float, fy: float) -> None:
        """Apply a force (F = ma)."""
        if not self.is_static and not self.is_kinematic:
            self.acceleration_x += fx / self.mass
            self.acceleration_y += fy / self.mass

    def apply_impulse(self, ix: float, iy: float) -> None:
        """Apply an impulse (immediate velocity change)."""
        if not self.is_static:
            self.velocity_x += ix / self.mass
            self.velocity_y += iy / self.mass


@dataclass
class Collider(Component):
    """
    Collision detection shape.
    """
    shape: str = "rect"  # rect, circle, polygon
    width: float = 32.0
    height: float = 32.0
    radius: float = 16.0  # For circles
    offset_x: float = 0.0
    offset_y: float = 0.0
    is_trigger: bool = False  # If True, detects but doesn't collide
    collision_layer: int = 1
    collision_mask: int = 0xFFFFFFFF  # Which layers to collide with


@dataclass
class Health(Component):
    """
    Health and damage system.
    """
    current: float = 100.0
    maximum: float = 100.0
    regeneration_rate: float = 0.0  # HP per second
    invulnerable: bool = False
    damage_multiplier: float = 1.0
    last_damage_time: float = 0.0
    last_damage_source: Optional[int] = None  # Entity ID

    def is_alive(self) -> bool:
        """Check if health is above zero."""
        return self.current > 0

    def is_full(self) -> bool:
        """Check if health is at maximum."""
        return self.current >= self.maximum

    def damage(self, amount: float, source: Optional[int] = None, time: float = 0.0) -> float:
        """
        Apply damage.

        Args:
            amount: Damage amount.
            source: Entity ID that caused the damage.
            time: Current game time.

        Returns:
            Actual damage dealt after modifiers.
        """
        if self.invulnerable:
            return 0.0

        actual_damage = amount * self.damage_multiplier
        self.current = max(0.0, self.current - actual_damage)
        self.last_damage_time = time
        self.last_damage_source = source
        return actual_damage

    def heal(self, amount: float) -> float:
        """
        Restore health.

        Args:
            amount: Healing amount.

        Returns:
            Actual amount healed.
        """
        old_health = self.current
        self.current = min(self.maximum, self.current + amount)
        return self.current - old_health


@dataclass
class Inventory(Component):
    """
    Item storage and management.
    """
    items: Dict[str, int] = field(default_factory=dict)  # item_id -> quantity
    max_slots: int = 20
    max_stack_size: int = 99
    currency: int = 0
    equipped: Dict[str, str] = field(default_factory=dict)  # slot -> item_id

    def add_item(self, item_id: str, quantity: int = 1) -> bool:
        """
        Add items to inventory.

        Args:
            item_id: Item identifier.
            quantity: Number of items to add.

        Returns:
            True if items were added successfully.
        """
        if len(self.items) >= self.max_slots and item_id not in self.items:
            return False

        current_quantity = self.items.get(item_id, 0)
        new_quantity = min(current_quantity + quantity, self.max_stack_size)

        if new_quantity > current_quantity:
            self.items[item_id] = new_quantity
            return True
        return False

    def remove_item(self, item_id: str, quantity: int = 1) -> bool:
        """
        Remove items from inventory.

        Args:
            item_id: Item identifier.
            quantity: Number of items to remove.

        Returns:
            True if items were removed successfully.
        """
        if item_id not in self.items:
            return False

        current_quantity = self.items[item_id]
        if current_quantity < quantity:
            return False

        new_quantity = current_quantity - quantity
        if new_quantity <= 0:
            del self.items[item_id]
        else:
            self.items[item_id] = new_quantity

        return True

    def has_item(self, item_id: str, quantity: int = 1) -> bool:
        """Check if inventory contains item(s)."""
        return self.items.get(item_id, 0) >= quantity

    def get_quantity(self, item_id: str) -> int:
        """Get quantity of an item."""
        return self.items.get(item_id, 0)


@dataclass
class Quest(Component):
    """
    Quest tracking and management.
    """
    active_quests: Set[str] = field(default_factory=set)
    completed_quests: Set[str] = field(default_factory=set)
    failed_quests: Set[str] = field(default_factory=set)
    quest_progress: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    quest_objectives: Dict[str, List[str]] = field(default_factory=dict)

    def start_quest(self, quest_id: str, objectives: Optional[List[str]] = None) -> bool:
        """Start a new quest."""
        if quest_id in self.active_quests or quest_id in self.completed_quests:
            return False

        self.active_quests.add(quest_id)
        self.quest_progress[quest_id] = {}
        if objectives:
            self.quest_objectives[quest_id] = objectives
        return True

    def complete_quest(self, quest_id: str) -> bool:
        """Mark quest as completed."""
        if quest_id not in self.active_quests:
            return False

        self.active_quests.remove(quest_id)
        self.completed_quests.add(quest_id)
        return True

    def fail_quest(self, quest_id: str) -> bool:
        """Mark quest as failed."""
        if quest_id not in self.active_quests:
            return False

        self.active_quests.remove(quest_id)
        self.failed_quests.add(quest_id)
        return True

    def update_progress(self, quest_id: str, key: str, value: Any) -> bool:
        """Update quest progress data."""
        if quest_id not in self.active_quests:
            return False

        self.quest_progress[quest_id][key] = value
        return True

    def is_active(self, quest_id: str) -> bool:
        """Check if quest is active."""
        return quest_id in self.active_quests

    def is_completed(self, quest_id: str) -> bool:
        """Check if quest is completed."""
        return quest_id in self.completed_quests


@dataclass
class Dialogue(Component):
    """
    Dialogue and conversation state.
    """
    current_dialogue: Optional[str] = None
    dialogue_history: List[str] = field(default_factory=list)
    conversation_state: Dict[str, Any] = field(default_factory=dict)
    available_responses: List[str] = field(default_factory=list)
    relationship_levels: Dict[str, int] = field(default_factory=dict)  # NPC_id -> level

    def start_dialogue(self, dialogue_id: str) -> None:
        """Start a dialogue sequence."""
        self.current_dialogue = dialogue_id
        self.dialogue_history.append(dialogue_id)

    def end_dialogue(self) -> None:
        """End current dialogue."""
        self.current_dialogue = None
        self.available_responses.clear()

    def modify_relationship(self, npc_id: str, delta: int) -> int:
        """
        Modify relationship level with an NPC.

        Args:
            npc_id: NPC identifier.
            delta: Amount to change relationship.

        Returns:
            New relationship level.
        """
        current = self.relationship_levels.get(npc_id, 0)
        new_level = current + delta
        self.relationship_levels[npc_id] = new_level
        return new_level


class AIState(Enum):
    """AI behavior states."""
    IDLE = "idle"
    PATROL = "patrol"
    CHASE = "chase"
    ATTACK = "attack"
    FLEE = "flee"
    SEARCH = "search"
    DEAD = "dead"


@dataclass
class AIBehavior(Component):
    """
    AI behavior and state machine.
    """
    state: AIState = AIState.IDLE
    target_entity: Optional[int] = None  # Entity ID
    patrol_points: List[Tuple[float, float]] = field(default_factory=list)
    current_patrol_index: int = 0
    detection_range: float = 200.0
    attack_range: float = 50.0
    flee_threshold: float = 20.0  # HP percentage
    aggression: float = 0.5  # 0-1
    speed: float = 100.0
    last_state_change: float = 0.0
    state_data: Dict[str, Any] = field(default_factory=dict)

    def change_state(self, new_state: AIState, time: float) -> None:
        """Change AI state."""
        self.state = new_state
        self.last_state_change = time
        self.state_data.clear()

    def set_target(self, entity_id: Optional[int]) -> None:
        """Set target entity."""
        self.target_entity = entity_id

    def has_target(self) -> bool:
        """Check if AI has a target."""
        return self.target_entity is not None


@dataclass
class ErrorEntity(Component):
    """
    Error/corruption properties for the game's theme.
    """
    error_type: str = "none"  # syntax, runtime, logic, memory, etc.
    corruption_level: float = 0.0  # 0-100
    is_corrupted: bool = False
    corruption_spread_rate: float = 0.0
    error_effects: List[str] = field(default_factory=list)
    can_be_debugged: bool = True
    debug_difficulty: int = 1  # 1-10

    def increase_corruption(self, amount: float) -> None:
        """Increase corruption level."""
        self.corruption_level = min(100.0, self.corruption_level + amount)
        if self.corruption_level > 0:
            self.is_corrupted = True

    def decrease_corruption(self, amount: float) -> None:
        """Decrease corruption level (debugging)."""
        self.corruption_level = max(0.0, self.corruption_level - amount)
        if self.corruption_level <= 0:
            self.is_corrupted = False
            self.corruption_level = 0.0


@dataclass
class Stats(Component):
    """
    General entity statistics.
    """
    level: int = 1
    experience: int = 0
    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    vitality: int = 10
    luck: int = 10
    stat_modifiers: Dict[str, float] = field(default_factory=dict)

    def get_stat(self, stat_name: str) -> float:
        """Get stat value with modifiers applied."""
        base_value = getattr(self, stat_name, 0)
        modifier = self.stat_modifiers.get(stat_name, 0.0)
        return base_value + modifier


@dataclass
class Lifetime(Component):
    """
    Automatic entity destruction after a duration.
    """
    duration: float = 1.0  # Seconds
    elapsed: float = 0.0
    destroy_on_complete: bool = True

    def is_expired(self) -> bool:
        """Check if lifetime has expired."""
        return self.elapsed >= self.duration


# ============================================================================
# WORLD - ECS CONTAINER
# ============================================================================

class World:
    """
    The ECS World manages all entities, components, and provides query functionality.

    Features:
    - Efficient component storage using dictionaries
    - Fast entity queries using component sets
    - Component addition/removal
    - Entity lifecycle management
    """

    def __init__(self) -> None:
        """Initialize the ECS World."""
        self.entities: Dict[int, Entity] = {}
        self.components: Dict[Type[Component], Dict[int, Component]] = {}
        self.component_sets: Dict[Type[Component], Set[int]] = {}
        self._entities_to_destroy: Set[int] = set()

    def create_entity(self, entity_id: Optional[int] = None) -> Entity:
        """
        Create a new entity.

        Args:
            entity_id: Optional specific entity ID.

        Returns:
            The created entity.
        """
        entity = Entity(entity_id)
        self.entities[entity.id] = entity
        return entity

    def destroy_entity(self, entity: Entity) -> None:
        """
        Mark an entity for destruction.

        Args:
            entity: Entity to destroy.
        """
        self._entities_to_destroy.add(entity.id)
        entity.state = EntityState.PENDING_DESTROY

    def _process_destroy_queue(self) -> None:
        """Process entities marked for destruction."""
        for entity_id in self._entities_to_destroy:
            if entity_id in self.entities:
                # Remove all components
                for component_type in list(self.components.keys()):
                    if entity_id in self.components[component_type]:
                        del self.components[component_type][entity_id]
                    if entity_id in self.component_sets[component_type]:
                        self.component_sets[component_type].remove(entity_id)

                # Remove entity
                del self.entities[entity_id]

        self._entities_to_destroy.clear()

    def add_component(self, entity: Entity, component: Component) -> None:
        """
        Add a component to an entity.

        Args:
            entity: Entity to add component to.
            component: Component instance to add.
        """
        component_type = type(component)

        if component_type not in self.components:
            self.components[component_type] = {}
            self.component_sets[component_type] = set()

        self.components[component_type][entity.id] = component
        self.component_sets[component_type].add(entity.id)

    def remove_component(self, entity: Entity, component_type: Type[Component]) -> None:
        """
        Remove a component from an entity.

        Args:
            entity: Entity to remove component from.
            component_type: Type of component to remove.
        """
        if component_type in self.components and entity.id in self.components[component_type]:
            del self.components[component_type][entity.id]
            self.component_sets[component_type].discard(entity.id)

    def get_component(self, entity: Entity, component_type: Type[Component]) -> Optional[Component]:
        """
        Get a component from an entity.

        Args:
            entity: Entity to get component from.
            component_type: Type of component to retrieve.

        Returns:
            Component instance or None if not found.
        """
        if component_type not in self.components:
            return None
        return self.components[component_type].get(entity.id)

    def has_component(self, entity: Entity, component_type: Type[Component]) -> bool:
        """
        Check if an entity has a component.

        Args:
            entity: Entity to check.
            component_type: Type of component to check for.

        Returns:
            True if entity has the component.
        """
        return component_type in self.component_sets and entity.id in self.component_sets[component_type]

    def get_entities_with(self, *component_types: Type[Component]) -> List[Entity]:
        """
        Query entities that have all specified components.

        Args:
            component_types: Component types to query for.

        Returns:
            List of entities matching the query.
        """
        if not component_types:
            return list(self.entities.values())

        # Start with the smallest set for efficiency
        sorted_types = sorted(component_types, key=lambda ct: len(self.component_sets.get(ct, set())))

        if sorted_types[0] not in self.component_sets:
            return []

        # Get intersection of all component sets
        result_set = self.component_sets[sorted_types[0]].copy()
        for component_type in sorted_types[1:]:
            if component_type not in self.component_sets:
                return []
            result_set &= self.component_sets[component_type]

        # Filter by active state and return entities
        return [self.entities[eid] for eid in result_set
                if eid in self.entities and self.entities[eid].active]

    def get_components(self, entity: Entity, *component_types: Type[Component]) -> Tuple[Optional[Component], ...]:
        """
        Get multiple components from an entity.

        Args:
            entity: Entity to get components from.
            component_types: Types of components to retrieve.

        Returns:
            Tuple of component instances (None for missing components).
        """
        return tuple(self.get_component(entity, ct) for ct in component_types)

    def query(self, *component_types: Type[Component]) -> Iterator[Tuple[Entity, Tuple[Component, ...]]]:
        """
        Query entities and their components.

        Args:
            component_types: Component types to query for.

        Yields:
            Tuples of (entity, components).
        """
        entities = self.get_entities_with(*component_types)
        for entity in entities:
            components = self.get_components(entity, *component_types)
            yield entity, components

    def clear(self) -> None:
        """Remove all entities and components."""
        self.entities.clear()
        self.components.clear()
        self.component_sets.clear()
        self._entities_to_destroy.clear()
        Entity.reset_id_counter()

    def update(self) -> None:
        """Process pending operations."""
        self._process_destroy_queue()

    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize world to dictionary.

        Returns:
            Dictionary representation of the world.
        """
        world_data = {
            'entities': {},
            'next_entity_id': Entity._next_id
        }

        for entity_id, entity in self.entities.items():
            entity_data = {
                'id': entity.id,
                'active': entity.active,
                'state': entity.state.value,
                'tags': list(entity.tags),
                'components': {}
            }

            for component_type, components_dict in self.components.items():
                if entity_id in components_dict:
                    component = components_dict[entity_id]
                    component_name = component_type.__name__
                    entity_data['components'][component_name] = component.to_dict()

            world_data['entities'][str(entity_id)] = entity_data

        return world_data

    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        Deserialize world from dictionary.

        Args:
            data: Dictionary containing world data.
        """
        self.clear()

        # Restore entity ID counter
        Entity._next_id = data.get('next_entity_id', 1)

        # Component type lookup
        component_types = {
            'Transform': Transform,
            'Renderable': Renderable,
            'PhysicsBody': PhysicsBody,
            'Collider': Collider,
            'Health': Health,
            'Inventory': Inventory,
            'Quest': Quest,
            'Dialogue': Dialogue,
            'AIBehavior': AIBehavior,
            'ErrorEntity': ErrorEntity,
            'Stats': Stats,
            'Lifetime': Lifetime,
        }

        # Restore entities
        for entity_id_str, entity_data in data.get('entities', {}).items():
            entity = self.create_entity(entity_data['id'])
            entity.active = entity_data.get('active', True)
            entity.state = EntityState(entity_data.get('state', 'active'))
            entity.tags = set(entity_data.get('tags', []))

            # Restore components
            for component_name, component_data in entity_data.get('components', {}).items():
                if component_name in component_types:
                    component_class = component_types[component_name]
                    component = component_class.from_dict(component_data)
                    self.add_component(entity, component)


# ============================================================================
# SYSTEM BASE CLASS
# ============================================================================

class System(ABC):
    """
    Base class for all ECS systems.

    Systems contain game logic and operate on entities with specific components.
    """

    def __init__(self, world: World, priority: int = 0) -> None:
        """
        Initialize a system.

        Args:
            world: The ECS World instance.
            priority: System execution priority (lower = earlier).
        """
        self.world = world
        self.priority = priority
        self.enabled = True

    @abstractmethod
    def update(self, delta_time: float) -> None:
        """
        Update system logic.

        Args:
            delta_time: Time elapsed since last update in seconds.
        """
        pass

    def on_entity_added(self, entity: Entity) -> None:
        """
        Called when an entity matching this system's query is added.

        Args:
            entity: The added entity.
        """
        pass

    def on_entity_removed(self, entity: Entity) -> None:
        """
        Called when an entity matching this system's query is removed.

        Args:
            entity: The removed entity.
        """
        pass


class SystemManager:
    """
    Manages and updates all systems in priority order.
    """

    def __init__(self, world: World) -> None:
        """
        Initialize the system manager.

        Args:
            world: The ECS World instance.
        """
        self.world = world
        self.systems: List[System] = []

    def add_system(self, system: System) -> None:
        """
        Add a system to the manager.

        Args:
            system: System to add.
        """
        self.systems.append(system)
        self.systems.sort(key=lambda s: s.priority)

    def remove_system(self, system: System) -> None:
        """
        Remove a system from the manager.

        Args:
            system: System to remove.
        """
        if system in self.systems:
            self.systems.remove(system)

    def update(self, delta_time: float) -> None:
        """
        Update all enabled systems.

        Args:
            delta_time: Time elapsed since last update in seconds.
        """
        for system in self.systems:
            if system.enabled:
                system.update(delta_time)

        # Process world cleanup
        self.world.update()

    def get_system(self, system_type: Type[System]) -> Optional[System]:
        """
        Get a system by type.

        Args:
            system_type: Type of system to retrieve.

        Returns:
            System instance or None.
        """
        for system in self.systems:
            if isinstance(system, system_type):
                return system
        return None
