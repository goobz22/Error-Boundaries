# Gameplay Mechanics Systems

This directory contains all production-ready gameplay systems for the Error Boundaries game engine.

## Overview

The gameplay systems are built on top of the ECS (Entity Component System) architecture and provide core game mechanics including:

- **Entity Factory** - Creates entities from JSON templates
- **Quest System** - Tracks quests, objectives, and rewards
- **Inventory System** - Manages items, gold, and capacity
- **Combat System** - Handles damage, health, and death
- **Progression System** - XP, leveling, and programming-themed skills
- **Dialogue System** - Manages NPC conversations and dialogue trees

## Architecture

All systems follow the ECS pattern:
- **Components** - Pure data structures (defined in `engine/ecs/component.py`)
- **Systems** - Logic that operates on components (extend `engine/ecs/system.py`)
- **World** - Container for all entities and components (defined in `engine/ecs/world.py`)

Systems communicate through the **Event Bus** for decoupled architecture.

---

## Entity Factory

**File:** `entity_factory.py`

### Purpose
Creates entities from JSON templates, enabling data-driven game design.

### Key Features
- Load entity templates from JSON files
- Support for component overrides at creation time
- Built-in helpers for common entity types (player, enemies, NPCs, items)
- Error portal creation for the debugging gameplay mechanic

### Usage Example

```python
from engine.gameplay import EntityFactory
from engine.ecs import World

# Initialize factory with template directory
factory = EntityFactory(template_dir="game/entities")

# Create player at position (100, 200)
player_id = factory.create_from_template("player", world,
                                        Transform__x=100,
                                        Transform__y=200)

# Create enemy
enemy_id = factory.create_enemy(world, "goblin", x=300, y=150)

# Create item
item_id = factory.create_item(world, "health_potion", x=250, y=100)

# Create error portal for debugging gameplay
portal_id = factory.create_error_portal(world, x=400, y=300,
    boundary_name="rendering",
    error_data={
        "error_type": "NullReferenceError",
        "error_message": "Sprite not found",
        "code_snippet": "sprite = load_sprite(None)",
        "difficulty": 2,
        "xp_reward": 150
    }
)
```

### Template Format

See `game/entities/*.json` for examples. Basic structure:

```json
{
  "template_name": "enemy_goblin",
  "description": "A corrupted goblin creature",
  "components": {
    "Transform": {
      "x": 0,
      "y": 0
    },
    "Health": {
      "current": 50,
      "maximum": 50
    }
  }
}
```

---

## Quest System

**File:** `quest_system.py`

### Purpose
Manages quests, tracks objectives, and distributes rewards.

### Quest Types
- **collect_item** - Collect N items
- **defeat_enemy** - Defeat N enemies
- **reach_location** - Reach a specific location
- **talk_to_npc** - Talk to a specific NPC

### Key Features
- Automatic quest progress tracking via events
- Level requirements
- Multiple reward types (XP, gold, items, skill points)
- Quest state management (not_started, active, completed, failed)

### Usage Example

```python
from engine.gameplay import QuestSystem

quest_system = QuestSystem()

# Start a quest
quest_system.start_quest(world, quest_entity_id, player_entity_id)

# Update objective progress manually
quest_system.update_objective(world, "defeat_goblins", "goblin", 1)

# Get active quests
active_quests = quest_system.get_active_quests(world)

# Check quest progress
progress = quest_system.get_quest_progress("defeat_goblins")
# Returns: {"quest_id": "...", "progress": {...}, "completion_percentage": 60.0}
```

### Quest Component Structure

```python
Quest(
    quest_id="defeat_goblins",
    title="Defeat the Corrupted",
    description="Defeat 5 corrupted goblins",
    quest_type="defeat_enemy",
    objectives={"goblin": 5},
    progress={"goblin": 0},
    rewards={"xp": 100, "gold": 50, "skill_points": 1},
    state="not_started",
    required_level=1
)
```

### Events
- `QUEST_STARTED` - Quest begins
- `QUEST_COMPLETED` - Quest finished successfully
- `QUEST_FAILED` - Quest failed
- `QUEST_OBJECTIVE_UPDATED` - Objective progress changed

---

## Inventory System

**File:** `inventory_system.py`

### Purpose
Manages item storage, usage, and gold for entities.

### Key Features
- Item stacking
- Capacity limits
- Item usage with effects
- Gold management
- Item transfers between inventories

### Usage Example

```python
from engine.gameplay import InventorySystem

inv_system = InventorySystem()

# Add item to inventory
inv_system.add_item(world, player_id, "health_potion", quantity=3)

# Check if entity has item
has_potion = inv_system.has_item(world, player_id, "health_potion")

# Use item with effects
item_data = {
    "item_type": "consumable",
    "effects": {"heal": 50}
}
inv_system.use_item(world, player_id, "health_potion", item_data)

# Gold management
inv_system.add_gold(world, player_id, 100)
can_afford = inv_system.has_gold(world, player_id, 50)

# Transfer items between entities
inv_system.transfer_item(world, from_id, to_id, "health_potion", 1)

# Get full inventory
contents = inv_system.get_inventory_contents(world, player_id)
```

### Item Effects
Supported effects in items:
- `heal` - Restore health
- `stat_boost` - Increase stats (temporary or permanent)
- `max_health` - Increase maximum health

### Events
- `ITEM_ADDED` - Item added to inventory
- `ITEM_REMOVED` - Item removed from inventory
- `ITEM_USED` - Item was used
- `INVENTORY_FULL` - Inventory at capacity

---

## Combat System

**File:** `combat_system.py`

### Purpose
Handles combat mechanics, damage calculation, and death.

### Key Features
- Stat-based damage calculation
- Critical hits based on luck stat
- Attack cooldowns and range checking
- Faction-based targeting (player, enemy, neutral)
- Death handling and entity cleanup

### Usage Example

```python
from engine.gameplay import CombatSystem

combat_system = CombatSystem()

# Deal damage to entity
combat_system.deal_damage(world, target_id, damage=25,
                         attacker_id=player_id,
                         damage_type="physical")

# Heal entity
combat_system.heal(world, player_id, amount=50, source="potion")

# Set combat target
combat_system.set_target(world, player_id, enemy_id)

# Check if entity can attack
can_attack = combat_system.can_attack(world, player_id)

# Find nearest enemy
nearest = combat_system.get_nearest_enemy(world, player_id, max_range=300)

# Get all entities in range
entities = combat_system.get_entities_in_range(world, x=100, y=200,
                                               range_distance=150,
                                               faction="enemy")
```

### Damage Calculation

```python
# Base damage from Combat component
damage = combat.attack_power

# Add stat bonuses
if stats:
    damage += stats.physical_damage  # strength * 1.5

# Apply defense
if target_stats:
    damage -= target_stats.defense * 0.1

# Critical hit chance
crit_chance = stats.critical_chance  # (luck / 100) * 0.5, max 50%
if critical_hit:
    damage *= 2.0
```

### Events
- `ATTACK_PERFORMED` - Entity attacked
- `ENTITY_DAMAGED` - Entity took damage
- `DAMAGE_DEALT` - Damage was dealt
- `CRITICAL_HIT` - Critical hit occurred
- `ENTITY_HEALED` - Entity was healed
- `ENTITY_DIED` - Entity died

---

## Progression System

**File:** `progression_system.py`

### Purpose
Manages character progression, leveling, and skills.

### Programming-Themed Skills
- **Syntax Mastery** - Spot and fix syntax errors (+Intelligence)
- **Logic Guru** - Enhance logical thinking (+Intelligence)
- **Performance Wizard** - Optimize combat performance (+Agility)
- **Debugger** - Master of finding bugs (+Vitality)

### Key Features
- XP tracking and automatic leveling
- Skill points allocation
- Stat increases on level up
- Health increase on level up
- Skill reset capability

### Usage Example

```python
from engine.gameplay import ProgressionSystem

prog_system = ProgressionSystem()

# Grant XP
prog_system.grant_xp(world, player_id, amount=100, source="combat")

# Manual level up (automatic when XP threshold reached)
prog_system.level_up(world, player_id)

# Improve skill
prog_system.improve_skill(world, player_id, "debugger", points=5)

# Grant skill points
prog_system.grant_skill_points(world, player_id, 3)

# Get skill level
level = prog_system.get_skill_level(world, player_id, "syntax_mastery")

# Get full progression summary
summary = prog_system.get_progression_summary(world, player_id)
# Returns: {"level": 5, "current_xp": 250, "skills": {...}, "stats": {...}}

# Reset all skills
prog_system.reset_skills(world, player_id)
```

### Level Up Bonuses
Per level:
- +2 Strength
- +2 Agility
- +2 Intelligence
- +2 Vitality
- +1 Luck
- +20 Max Health
- +1 Skill Point

### XP Formula
```python
xp_to_next_level = 100 * (1.5 ** (level - 1))
```

### Events
- `XP_GAINED` - XP awarded
- `LEVEL_UP` - Level increased
- `SKILL_IMPROVED` - Skill upgraded
- `SKILL_POINT_GAINED` - Skill points awarded

---

## Dialogue System

**File:** `dialogue_system.py`

### Purpose
Manages NPC conversations with branching dialogue trees.

### Key Features
- JSON-based dialogue trees
- Branching conversations with choices
- Conditional dialogue (based on quests, level, items)
- Actions triggered by dialogue (give quest, give item, set variable)
- Linear and choice-based dialogue

### Usage Example

```python
from engine.gameplay import DialogueSystem

dialogue_system = DialogueSystem(dialogue_dir="game/dialogue")

# Start dialogue with NPC
dialogue_system.start_dialogue(world, player_id, npc_id)

# Get current dialogue state
state = dialogue_system.get_dialogue_state(world, player_id)
# Returns: {
#   "npc_id": "...",
#   "tree_id": "quest_giver_main",
#   "speaker": "Quest Giver",
#   "text": "Will you help us?",
#   "choices": [{"text": "Yes", "next": "accept"}, ...],
#   "has_choices": True
# }

# Select a choice
dialogue_system.select_choice(world, player_id, choice_index=0)

# Advance linear dialogue (no choices)
dialogue_system.advance_dialogue(world, player_id)

# End dialogue
dialogue_system.end_dialogue(world, player_id)

# Check if dialogue is active
is_active = dialogue_system.is_dialogue_active(player_id)
```

### Dialogue Tree Format

```json
{
  "tree_id": "quest_giver_main",
  "root_node_id": "root",
  "nodes": [
    {
      "node_id": "root",
      "text": "Greetings, brave debugger!",
      "speaker": "Quest Giver",
      "choices": [
        {"text": "Tell me more", "next": "explain"},
        {"text": "Goodbye", "next": null}
      ],
      "conditions": {},
      "actions": []
    }
  ]
}
```

### Dialogue Actions
- `give_quest` - Start a quest
- `give_item` - Give item to player
- `set_variable` - Set dialogue variable

### Events
- `DIALOGUE_STARTED` - Dialogue began
- `DIALOGUE_ENDED` - Dialogue ended
- `DIALOGUE_CHOICE_MADE` - Choice selected

---

## Component Reference

All components are defined in `engine/ecs/component.py`. Key components:

### Core Components
- `Transform` - Position, rotation, scale
- `Renderable` - Sprite, layer, color, visibility
- `Tags` - Set of string tags

### Combat Components
- `Health` - HP, max HP, regeneration, invulnerability
- `Combat` - Attack power, speed, range, faction
- `Stats` - Strength, agility, intelligence, vitality, luck

### Progression Components
- `Experience` - Level, XP, skill points
- `Skills` - Programming-themed skill levels

### Gameplay Components
- `Inventory` - Items, capacity, gold
- `Quest` - Quest data, objectives, progress
- `QuestGiver` - NPC quest data
- `Dialogue` - Dialogue tree state
- `AI` - AI behavior type and state

### Special Components
- `PlayerTag` - Marks the player entity
- `ErrorEntity` - Error portal for debugging gameplay
- `Item` - Item data and effects
- `Velocity` - Movement velocity

---

## Integration with Event Bus

All systems publish events to the global event bus for decoupled communication:

```python
from engine.core import get_event_bus, GameEvent

event_bus = get_event_bus()

# Subscribe to events
def on_entity_died(event):
    print(f"Entity {event.data['entity_id']} died!")

event_bus.subscribe(GameEvent.ENTITY_DIED, on_entity_died)

# Events are automatically published by systems
# For example, when CombatSystem deals fatal damage, it publishes ENTITY_DIED
```

---

## Entity Templates

Entity templates are JSON files in `game/entities/`. Examples provided:

1. **player.json** - Player character with all components
2. **enemy_goblin.json** - Basic enemy with AI and combat
3. **npc_quest_giver.json** - NPC with dialogue and quests
4. **item_health_potion.json** - Consumable item with healing effect

---

## System Integration

All systems are designed to work together:

```python
from engine.ecs import World
from engine.gameplay import (
    EntityFactory,
    QuestSystem,
    InventorySystem,
    CombatSystem,
    ProgressionSystem,
    DialogueSystem
)

# Create world
world = World()

# Create systems
entity_factory = EntityFactory(template_dir="game/entities")
quest_system = QuestSystem()
inventory_system = InventorySystem()
combat_system = CombatSystem()
progression_system = ProgressionSystem()
dialogue_system = DialogueSystem(dialogue_dir="game/dialogue")

# Initialize systems
systems = [quest_system, inventory_system, combat_system,
           progression_system, dialogue_system]

for system in systems:
    system.initialize(world)

# Game loop
while running:
    dt = get_delta_time()

    for system in systems:
        if system.enabled:
            system.update(world, dt)
```

---

## Best Practices

1. **Use Events** - Systems should communicate via events, not direct calls
2. **Pure Components** - Components contain only data, no methods
3. **System Logic** - All logic goes in systems, not components
4. **Template-Driven** - Define entities in JSON, not hardcoded
5. **Type Safety** - Use type hints for better code quality
6. **Error Handling** - Systems gracefully handle missing components

---

## Testing

Each system can be tested independently:

```python
from engine.ecs import World
from engine.gameplay import CombatSystem

def test_combat_damage():
    world = World()
    combat_system = CombatSystem()

    # Create test entities
    player = world.create_entity()
    world.add_component(player.id, Health(current=100, maximum=100))

    enemy = world.create_entity()
    world.add_component(enemy.id, Health(current=50, maximum=50))
    world.add_component(enemy.id, Combat(attack_power=20))

    # Test damage
    combat_system.deal_damage(world, player.id, 20, enemy.id)

    health = world.get_component(player.id, Health)
    assert health.current == 80
```

---

## Future Enhancements

Potential improvements:
- Status effects system (buffs/debuffs)
- Equipment system with slots
- Crafting system
- Trading system
- Procedural quest generation
- Dynamic difficulty adjustment
- Achievement system
- Multiplayer synchronization

---

## Support

For questions or issues:
1. Check the architecture document: `ARCHITECTURE.md`
2. Review component definitions: `engine/ecs/component.py`
3. Examine entity templates: `game/entities/*.json`
4. Test systems individually before integration

---

**Built for Error Boundaries - Where bugs become gameplay**
