"""
Test/Demo script for the Error Boundaries ECS System.

This script demonstrates all the core features:
- Entity creation and component management
- Query system
- Event bus with various events
- State management with save/load
- Time management with timers
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, r'C:\Users\Matt-PC\Documents\Error Boundaries')

# Import directly from module files to avoid __init__ dependencies
import importlib.util

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

# Load modules directly
base_path = r'C:\Users\Matt-PC\Documents\Error Boundaries\engine\core'
ecs_module = load_module('ecs', os.path.join(base_path, 'ecs.py'))
event_module = load_module('event_bus', os.path.join(base_path, 'event_bus.py'))
state_module = load_module('state_manager', os.path.join(base_path, 'state_manager.py'))
time_module = load_module('time_manager', os.path.join(base_path, 'time_manager.py'))

# Import what we need
World = ecs_module.World
Entity = ecs_module.Entity
System = ecs_module.System
Transform = ecs_module.Transform
Renderable = ecs_module.Renderable
PhysicsBody = ecs_module.PhysicsBody
Health = ecs_module.Health
Inventory = ecs_module.Inventory
Quest = ecs_module.Quest
AIBehavior = ecs_module.AIBehavior
AIState = ecs_module.AIState
ErrorEntity = ecs_module.ErrorEntity
Collider = ecs_module.Collider

EventBus = event_module.EventBus
DamageEvent = event_module.DamageEvent
QuestStartedEvent = event_module.QuestStartedEvent
ItemPickedUpEvent = event_module.ItemPickedUpEvent
CorruptionSpreadEvent = event_module.CorruptionSpreadEvent

StateManager = state_module.StateManager
SaveMetadata = state_module.SaveMetadata

TimeManager = time_module.TimeManager

from datetime import datetime
import json


def test_ecs_system():
    """Test the ECS system."""
    print("=" * 70)
    print("TESTING ECS SYSTEM")
    print("=" * 70)

    # Create world
    world = World()

    # Create player entity
    player = world.create_entity()
    world.add_component(player, Transform(x=100, y=100, layer=1))
    world.add_component(player, Renderable(sprite="player.png", width=32, height=32))
    world.add_component(player, Health(current=100, maximum=100))
    world.add_component(player, PhysicsBody(mass=1.0))
    world.add_component(player, Inventory(max_slots=20))
    world.add_component(player, Quest())

    print(f"\nCreated player: {player}")

    # Create enemy entity
    enemy = world.create_entity()
    world.add_component(enemy, Transform(x=200, y=150, layer=1))
    world.add_component(enemy, Renderable(sprite="enemy.png", color=(255, 0, 0, 255)))
    world.add_component(enemy, Health(current=50, maximum=50))
    world.add_component(enemy, AIBehavior(state=AIState.PATROL, detection_range=150))
    world.add_component(enemy, ErrorEntity(error_type="runtime", corruption_level=25.0))

    print(f"Created enemy: {enemy}")

    # Create item entity
    item = world.create_entity()
    world.add_component(item, Transform(x=150, y=120))
    world.add_component(item, Renderable(sprite="health_potion.png", width=16, height=16))
    item.tags.add("item")
    item.tags.add("collectible")

    print(f"Created item: {item}")

    # Query entities
    print("\n--- Query: Entities with Transform and Health ---")
    entities = world.get_entities_with(Transform, Health)
    print(f"Found {len(entities)} entities:")
    for entity in entities:
        transform = world.get_component(entity, Transform)
        health = world.get_component(entity, Health)
        print(f"  {entity.id}: pos=({transform.x}, {transform.y}), hp={health.current}/{health.maximum}")

    # Test component operations
    print("\n--- Testing Component Operations ---")
    player_health = world.get_component(player, Health)
    print(f"Player health before damage: {player_health.current}")
    player_health.damage(25.0, source=enemy.id, time=1.0)
    print(f"Player health after 25 damage: {player_health.current}")
    player_health.heal(10.0)
    print(f"Player health after 10 healing: {player_health.current}")

    # Test inventory
    print("\n--- Testing Inventory ---")
    player_inv = world.get_component(player, Inventory)
    player_inv.add_item("health_potion", 3)
    player_inv.add_item("sword", 1)
    player_inv.currency = 100
    print(f"Inventory: {player_inv.items}")
    print(f"Currency: {player_inv.currency}")
    print(f"Has 2 health potions: {player_inv.has_item('health_potion', 2)}")

    # Test quest system
    print("\n--- Testing Quest System ---")
    player_quest = world.get_component(player, Quest)
    player_quest.start_quest("main_quest_1", ["find_item", "defeat_boss"])
    player_quest.update_progress("main_quest_1", "enemies_killed", 5)
    print(f"Active quests: {player_quest.active_quests}")
    print(f"Quest progress: {player_quest.quest_progress}")

    # Test AI behavior
    print("\n--- Testing AI Behavior ---")
    enemy_ai = world.get_component(enemy, AIBehavior)
    print(f"AI state: {enemy_ai.state.value}")
    enemy_ai.set_target(player.id)
    enemy_ai.change_state(AIState.CHASE, time=1.0)
    print(f"AI state after spotting player: {enemy_ai.state.value}")
    print(f"Target: {enemy_ai.target_entity}")

    # Test error entity
    print("\n--- Testing Error/Corruption System ---")
    error_comp = world.get_component(enemy, ErrorEntity)
    print(f"Corruption level: {error_comp.corruption_level}")
    error_comp.increase_corruption(30.0)
    print(f"Corruption after spread: {error_comp.corruption_level}")
    print(f"Is corrupted: {error_comp.is_corrupted}")

    # Test serialization
    print("\n--- Testing Serialization ---")
    world_data = world.to_dict()
    print(f"Serialized {len(world_data['entities'])} entities")

    # Create new world and deserialize
    world2 = World()
    world2.from_dict(world_data)
    print(f"Deserialized into new world: {len(world2.entities)} entities")

    return world


def test_event_bus():
    """Test the event bus system."""
    print("\n" + "=" * 70)
    print("TESTING EVENT BUS")
    print("=" * 70)

    event_bus = EventBus()

    # Event counters
    events_received = {
        'damage': 0,
        'quest': 0,
        'item': 0,
        'corruption': 0
    }

    # Subscribe to events
    def on_damage(event: DamageEvent):
        events_received['damage'] += 1
        print(f"  DAMAGE EVENT: {event.damage_amount} damage to entity {event.target_id}")

    def on_quest_start(event: QuestStartedEvent):
        events_received['quest'] += 1
        print(f"  QUEST EVENT: Started '{event.quest_name}'")

    def on_item_pickup(event: ItemPickedUpEvent):
        events_received['item'] += 1
        print(f"  ITEM EVENT: Picked up {event.quantity}x {event.item_id}")

    def on_corruption(event: CorruptionSpreadEvent):
        events_received['corruption'] += 1
        print(f"  CORRUPTION EVENT: Spread {event.corruption_amount} from {event.source_id} to {event.target_id}")

    event_bus.subscribe(DamageEvent, on_damage)
    event_bus.subscribe(QuestStartedEvent, on_quest_start)
    event_bus.subscribe(ItemPickedUpEvent, on_item_pickup)
    event_bus.subscribe(CorruptionSpreadEvent, on_corruption)

    print("\n--- Publishing Events ---")

    # Publish events
    damage_event = DamageEvent()
    damage_event.target_id = 1
    damage_event.source_id = 2
    damage_event.damage_amount = 25.0
    event_bus.publish(damage_event)

    quest_event = QuestStartedEvent()
    quest_event.entity_id = 1
    quest_event.quest_id = "main_quest"
    quest_event.quest_name = "Debug the System"
    event_bus.publish(quest_event)

    item_event = ItemPickedUpEvent()
    item_event.entity_id = 1
    item_event.item_id = "health_potion"
    item_event.quantity = 3
    event_bus.publish(item_event)

    corruption_event = CorruptionSpreadEvent()
    corruption_event.source_id = 2
    corruption_event.target_id = 3
    corruption_event.corruption_amount = 15.0
    event_bus.publish(corruption_event)

    # Process events
    print("\n--- Processing Events ---")
    processed = event_bus.process_events()
    print(f"\nProcessed {processed} events")

    # Stats
    print("\n--- Event Bus Stats ---")
    stats = event_bus.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # Event history
    print("\n--- Event History ---")
    history = event_bus.get_history(limit=5)
    print(f"Last {len(history)} events:")
    for event in history:
        print(f"  - {type(event).__name__}")

    return event_bus


def test_state_manager():
    """Test the state manager."""
    print("\n" + "=" * 70)
    print("TESTING STATE MANAGER")
    print("=" * 70)

    # Use temporary database
    state_mgr = StateManager("test_game_state.db")

    # Create test state
    game_state = {
        'player': {
            'position': {'x': 100, 'y': 100},
            'health': 75,
            'inventory': ['sword', 'shield', 'potion']
        },
        'level': {
            'name': 'Tutorial',
            'enemies_defeated': 5,
            'time_elapsed': 123.45
        },
        'progress': {
            'quests_completed': ['tutorial_1', 'tutorial_2'],
            'achievements': ['first_blood', 'explorer']
        }
    }

    print("\n--- Saving State ---")
    metadata = SaveMetadata(
        save_id="save_001",
        save_name="Test Save",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        play_time=123.45,
        level_name="Tutorial",
        player_level=5,
        checkpoint="checkpoint_1"
    )

    success = state_mgr.save_state("save_001", game_state, metadata)
    print(f"Save successful: {success}")

    # List saves
    print("\n--- Listing Saves ---")
    saves = state_mgr.list_saves()
    for save in saves:
        print(f"  {save.save_id}: {save.save_name}")
        print(f"    Level: {save.level_name} (Player Lv. {save.player_level})")
        print(f"    Play time: {save.play_time:.1f}s")
        print(f"    Last updated: {save.updated_at}")

    # Create additional versions
    print("\n--- Creating Version History ---")
    game_state['player']['health'] = 50
    game_state['level']['enemies_defeated'] = 10
    state_mgr.save_state("save_001", game_state)

    game_state['player']['health'] = 25
    game_state['level']['enemies_defeated'] = 15
    state_mgr.save_state("save_001", game_state)

    # Get version history
    versions = state_mgr.get_version_history("save_001")
    print(f"Created {len(versions)} versions")
    for version in versions:
        print(f"  Version {version.version_id}: {version.timestamp}")

    # Load state
    print("\n--- Loading State ---")
    loaded_state = state_mgr.load_state("save_001")
    if loaded_state:
        print("Loaded state:")
        print(json.dumps(loaded_state, indent=2))

    # Rollback
    print("\n--- Testing Rollback ---")
    print(f"Current player health: {loaded_state['player']['health']}")
    rollback_state = state_mgr.rollback("save_001", 1)
    if rollback_state:
        print(f"After rollback to version 1: {rollback_state['player']['health']}")

    # Snapshots
    print("\n--- Testing Snapshots ---")
    state_mgr.set_current_state(game_state)
    snapshot_idx = state_mgr.create_snapshot()
    print(f"Created snapshot {snapshot_idx}")

    game_state['player']['health'] = 100
    state_mgr.set_current_state(game_state)
    print(f"Current health: {state_mgr.get_current_state()['player']['health']}")

    restored = state_mgr.restore_snapshot()
    if restored:
        print(f"Restored health from snapshot: {restored['player']['health']}")

    # Database stats
    print("\n--- Database Stats ---")
    size = state_mgr.get_database_size()
    print(f"Database size: {size} bytes ({size/1024:.2f} KB)")

    return state_mgr


def test_time_manager():
    """Test the time manager."""
    print("\n" + "=" * 70)
    print("TESTING TIME MANAGER")
    print("=" * 70)

    time_mgr = TimeManager(target_fps=60.0)

    print("\n--- Basic Time Update ---")
    # Simulate a few frames
    import time as pytime
    for i in range(5):
        time_mgr.update()
        pytime.sleep(0.016)  # ~60 FPS
        print(f"Frame {i+1}: dt={time_mgr.delta_time:.4f}s, fps={time_mgr.current_fps:.1f}")

    print("\n--- Time Stats ---")
    stats = time_mgr.get_stats()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")

    print("\n--- Testing Pause ---")
    print(f"Before pause - Game time: {time_mgr.game_time:.3f}")
    time_mgr.pause()
    for i in range(3):
        time_mgr.update()
        pytime.sleep(0.016)
    print(f"After 3 paused frames - Game time: {time_mgr.game_time:.3f}")
    print(f"Real time still advances: {time_mgr.real_time:.3f}")

    time_mgr.resume()
    time_mgr.update()
    print(f"Resumed - Game time: {time_mgr.game_time:.3f}")

    print("\n--- Testing Time Scale ---")
    time_mgr.set_time_scale(2.0)  # Double speed
    old_time = time_mgr.game_time
    time_mgr.update()
    pytime.sleep(0.016)
    time_mgr.update()
    print(f"Time scale 2.0x: Delta game_time = {time_mgr.game_time - old_time:.4f}")

    time_mgr.set_time_scale(0.5)  # Half speed
    old_time = time_mgr.game_time
    time_mgr.update()
    pytime.sleep(0.016)
    time_mgr.update()
    print(f"Time scale 0.5x: Delta game_time = {time_mgr.game_time - old_time:.4f}")

    time_mgr.set_time_scale(1.0)  # Reset

    print("\n--- Testing Timers ---")
    timer_fired = {'count': 0}

    def on_timer_complete():
        timer_fired['count'] += 1
        print(f"  Timer fired! (count: {timer_fired['count']})")

    # Create one-shot timer
    timer1 = time_mgr.create_timer("test_timer", 0.05, on_timer_complete)
    print(f"Created timer with {timer1.duration}s duration")

    # Create repeating timer
    timer2 = time_mgr.create_timer("repeat_timer", 0.03, on_timer_complete, repeat=True, max_repeats=3)

    # Update until timers complete
    for i in range(10):
        time_mgr.update()
        pytime.sleep(0.016)

    print(f"\nTotal timer callbacks: {timer_fired['count']}")
    print(f"Timers remaining: {len(time_mgr.timers)}")

    print("\n--- Testing Time Channels ---")
    ui_channel = time_mgr.get_channel('ui')
    gameplay_channel = time_mgr.get_channel('gameplay')

    # Pause gameplay but not UI
    gameplay_channel.pause()

    for i in range(3):
        time_mgr.update()
        pytime.sleep(0.016)

    print(f"UI channel time (not paused): {ui_channel.time:.3f}")
    print(f"Gameplay channel time (paused): {gameplay_channel.time:.3f}")

    return time_mgr


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("ERROR BOUNDARIES - ECS SYSTEM TEST SUITE")
    print("=" * 70)

    # Run tests
    world = test_ecs_system()
    event_bus = test_event_bus()
    state_mgr = test_state_manager()
    time_mgr = test_time_manager()

    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 70)

    print("\n--- Summary ---")
    print(f"Entities created: {len(world.entities)}")
    print(f"Events processed: {event_bus.get_stats()['total_processed']}")
    print(f"Saves created: {len(state_mgr.list_saves())}")
    print(f"Frames simulated: {time_mgr.frame_count}")
    print(f"Total game time: {time_mgr.game_time:.3f}s")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
