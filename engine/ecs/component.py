"""
Component base classes for the ECS system.

Components are pure data containers with no logic.
All game data is stored in components attached to entities.
"""

from dataclasses import dataclass, field
from typing import Any
import uuid


@dataclass
class Component:
    """Base component class - pure data, no logic."""
    pass


@dataclass
class Transform(Component):
    """Position, rotation, and scale in 2D space."""
    x: float = 0.0
    y: float = 0.0
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0


@dataclass
class Renderable(Component):
    """Rendering information for visual entities."""
    sprite_path: str = ""
    layer: int = 0
    color: tuple[int, int, int, int] = (255, 255, 255, 255)
    visible: bool = True
    flip_x: bool = False
    flip_y: bool = False
    # Primitive shape rendering (used when sprite_path is empty or not found)
    shape: str = "rectangle"  # "circle", "rectangle", "rounded_rect", "composite"
    size: tuple[float, float] = (32.0, 32.0)  # width, height
    shape_parts: list = field(default_factory=list)  # For composite shapes


@dataclass
class Health(Component):
    """Health points for entities that can take damage."""
    current: float = 100.0
    maximum: float = 100.0
    regeneration: float = 0.0
    invulnerable: bool = False

    @property
    def is_alive(self) -> bool:
        return self.current > 0

    @property
    def percentage(self) -> float:
        return (self.current / self.maximum) * 100 if self.maximum > 0 else 0


@dataclass
class Inventory(Component):
    """Inventory storage for items."""
    items: dict[str, int] = field(default_factory=dict)  # item_id -> quantity
    capacity: int = 20
    gold: int = 0

    @property
    def total_items(self) -> int:
        return sum(self.items.values())

    @property
    def is_full(self) -> bool:
        return self.total_items >= self.capacity


@dataclass
class Stats(Component):
    """Character statistics for combat and progression."""
    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    vitality: int = 10
    luck: int = 10

    @property
    def physical_damage(self) -> float:
        return self.strength * 1.5

    @property
    def magic_damage(self) -> float:
        return self.intelligence * 2.0

    @property
    def defense(self) -> float:
        return self.vitality * 0.5

    @property
    def critical_chance(self) -> float:
        return min((self.luck / 100.0) * 0.5, 0.5)


@dataclass
class Experience(Component):
    """Experience points and leveling."""
    level: int = 1
    current_xp: int = 0
    total_xp: int = 0
    skill_points: int = 0

    def xp_to_next_level(self) -> int:
        """Calculate XP needed for next level."""
        return int(100 * (1.5 ** (self.level - 1)))

    def can_level_up(self) -> bool:
        """Check if entity has enough XP to level up."""
        return self.current_xp >= self.xp_to_next_level()


@dataclass
class Skills(Component):
    """Programming-themed skills."""
    syntax_mastery: int = 0
    logic_guru: int = 0
    performance_wizard: int = 0
    debugger: int = 0

    max_skill_level: int = 100


@dataclass
class Quest(Component):
    """Quest data attached to quest entities."""
    quest_id: str = ""
    title: str = ""
    description: str = ""
    quest_type: str = "collect_item"  # collect_item, defeat_enemy, reach_location, talk_to_npc
    objectives: dict[str, Any] = field(default_factory=dict)
    progress: dict[str, int] = field(default_factory=dict)
    rewards: dict[str, Any] = field(default_factory=dict)
    state: str = "not_started"  # not_started, active, completed, failed
    required_level: int = 1


@dataclass
class QuestGiver(Component):
    """NPC that gives quests."""
    quest_ids: list[str] = field(default_factory=list)
    dialogue_tree_id: str = ""
    greeting: str = "Hello, adventurer!"


@dataclass
class Dialogue(Component):
    """Dialogue tree for NPC interactions."""
    dialogue_tree_id: str = ""
    current_node_id: str = "root"
    variables: dict[str, Any] = field(default_factory=dict)


@dataclass
class Combat(Component):
    """Combat-related data."""
    attack_power: float = 10.0
    attack_speed: float = 1.0
    attack_range: float = 50.0
    last_attack_time: float = 0.0
    target_entity_id: str = ""
    can_attack: bool = True
    faction: str = "neutral"  # player, enemy, neutral


@dataclass
class AI(Component):
    """AI behavior for NPCs and enemies."""
    behavior_type: str = "idle"  # idle, patrol, chase, attack, flee
    detection_range: float = 200.0
    patrol_points: list[tuple[float, float]] = field(default_factory=list)
    current_patrol_index: int = 0
    target_entity_id: str = ""
    state_timer: float = 0.0


@dataclass
class Item(Component):
    """Item data for pickable objects."""
    item_id: str = ""
    item_name: str = ""
    item_type: str = "consumable"  # consumable, equipment, quest_item
    description: str = ""
    value: int = 10
    stackable: bool = True
    max_stack: int = 99
    effects: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlayerTag(Component):
    """Tag component to identify the player entity."""
    player_name: str = "Player"


@dataclass
class ErrorEntity(Component):
    """Error manifested as in-game entity for player to fix."""
    boundary_name: str = ""
    error_type: str = ""
    error_message: str = ""
    code_snippet: str = ""
    difficulty: int = 1
    xp_reward: int = 100
    skill_reward: str = "debugger"
    skill_reward_amount: int = 10


@dataclass
class Velocity(Component):
    """Movement velocity for physics."""
    vx: float = 0.0
    vy: float = 0.0
    max_speed: float = 200.0
    friction: float = 0.9


@dataclass
class Tags(Component):
    """Generic tags for entity categorization."""
    tags: set[str] = field(default_factory=set)

    def has_tag(self, tag: str) -> bool:
        return tag in self.tags

    def add_tag(self, tag: str) -> None:
        self.tags.add(tag)

    def remove_tag(self, tag: str) -> None:
        self.tags.discard(tag)
