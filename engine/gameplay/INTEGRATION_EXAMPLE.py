"""
Integration Example - How to use all gameplay systems together.

This example demonstrates how to initialize and use all gameplay mechanics
systems in a complete game setup.
"""

from engine.ecs import World
from engine.core import get_event_bus, GameEvent
from engine.gameplay import (
    EntityFactory,
    QuestSystem,
    InventorySystem,
    CombatSystem,
    ProgressionSystem,
    DialogueSystem
)


def setup_game_systems():
    """
    Initialize the game with all systems.

    Returns:
        Tuple of (world, systems_dict, entity_factory)
    """
    # Create ECS world
    world = World()

    # Get global event bus
    event_bus = get_event_bus()

    # Initialize entity factory
    entity_factory = EntityFactory(template_dir="game/entities")

    # Initialize gameplay systems
    quest_system = QuestSystem()
    inventory_system = InventorySystem()
    combat_system = CombatSystem()
    progression_system = ProgressionSystem()
    dialogue_system = DialogueSystem(dialogue_dir="game/dialogue")

    # Store systems in a dict for easy access
    systems = {
        "quest": quest_system,
        "inventory": inventory_system,
        "combat": combat_system,
        "progression": progression_system,
        "dialogue": dialogue_system
    }

    # Initialize all systems with the world
    for system in systems.values():
        system.initialize(world)

    print("✓ All gameplay systems initialized")

    return world, systems, entity_factory


def spawn_game_entities(world, factory):
    """
    Spawn initial game entities.

    Args:
        world: ECS world
        factory: EntityFactory instance

    Returns:
        Dictionary of entity IDs
    """
    entities = {}

    # Spawn player at starting position
    entities["player"] = factory.create_player(world, x=100, y=100)
    print(f"✓ Player spawned: {entities['player']}")

    # Spawn some enemies
    entities["goblin_1"] = factory.create_enemy(world, "goblin", x=300, y=200)
    entities["goblin_2"] = factory.create_enemy(world, "goblin", x=400, y=150)
    entities["goblin_3"] = factory.create_enemy(world, "goblin", x=350, y=300)
    print(f"✓ Spawned 3 goblins")

    # Spawn quest giver NPC
    entities["quest_giver"] = factory.create_npc(world, "quest_giver", x=150, y=250)
    print(f"✓ Quest giver spawned: {entities['quest_giver']}")

    # Spawn some items
    entities["potion_1"] = factory.create_item(world, "health_potion", x=250, y=180)
    entities["potion_2"] = factory.create_item(world, "health_potion", x=380, y=220)
    print(f"✓ Spawned 2 health potions")

    # Spawn an error portal for debugging gameplay
    entities["error_portal"] = factory.create_error_portal(
        world, x=500, y=150,
        boundary_name="rendering",
        error_data={
            "error_type": "NullReferenceError",
            "error_message": "Attempted to render null sprite",
            "code_snippet": "def render_sprite(sprite):\n    screen.blit(sprite, position)  # sprite is None!",
            "difficulty": 2,
            "xp_reward": 150,
            "skill_reward": "debugger",
            "skill_reward_amount": 15
        }
    )
    print(f"✓ Error portal spawned: {entities['error_portal']}")

    return entities


def demonstrate_gameplay_flow(world, systems, entities):
    """
    Demonstrate a complete gameplay flow using all systems.

    Args:
        world: ECS world
        systems: Dictionary of systems
        entities: Dictionary of entity IDs
    """
    player_id = entities["player"]
    quest_giver_id = entities["quest_giver"]
    goblin_id = entities["goblin_1"]

    print("\n" + "="*60)
    print("GAMEPLAY DEMONSTRATION")
    print("="*60)

    # 1. START DIALOGUE
    print("\n[1] Starting dialogue with quest giver...")
    systems["dialogue"].start_dialogue(world, player_id, quest_giver_id)

    dialogue_state = systems["dialogue"].get_dialogue_state(world, player_id)
    print(f"    Speaker: {dialogue_state['speaker']}")
    print(f"    Text: {dialogue_state['text']}")
    print(f"    Choices: {len(dialogue_state['choices'])} available")

    # Select choice to get quest
    systems["dialogue"].select_choice(world, player_id, choice_index=1)
    systems["dialogue"].end_dialogue(world, player_id)
    print("    ✓ Dialogue completed")

    # 2. INVENTORY MANAGEMENT
    print("\n[2] Adding items to inventory...")
    systems["inventory"].add_item(world, player_id, "health_potion", 3)
    systems["inventory"].add_gold(world, player_id, 50)

    inventory = systems["inventory"].get_inventory_contents(world, player_id)
    print(f"    Inventory: {inventory['items']}")
    print(f"    Gold: {inventory['gold']}")
    print(f"    Capacity: {inventory['total_items']}/{inventory['capacity']}")

    # 3. COMBAT
    print("\n[3] Engaging in combat...")
    # Set combat target
    systems["combat"].set_target(world, player_id, goblin_id)

    # Deal damage
    systems["combat"].deal_damage(world, goblin_id, damage=30,
                                 attacker_id=player_id,
                                 damage_type="physical")
    print("    ✓ Dealt 30 damage to goblin")

    # Check goblin health
    from engine.ecs import Health
    goblin_health = world.get_component(goblin_id, Health)
    print(f"    Goblin HP: {goblin_health.current}/{goblin_health.maximum}")

    # Deal fatal damage
    systems["combat"].deal_damage(world, goblin_id, damage=50,
                                 attacker_id=player_id)
    print("    ✓ Goblin defeated!")

    # 4. PROGRESSION
    print("\n[4] Gaining experience and leveling up...")
    # Grant XP for killing goblin
    systems["progression"].grant_xp(world, player_id, amount=250, source="combat")

    from engine.ecs import Experience
    exp = world.get_component(player_id, Experience)
    print(f"    Level: {exp.level}")
    print(f"    XP: {exp.current_xp}/{exp.xp_to_next_level()}")
    print(f"    Skill Points: {exp.skill_points}")

    # Improve skills
    if exp.skill_points > 0:
        systems["progression"].improve_skill(world, player_id, "debugger", points=1)
        print("    ✓ Improved Debugger skill")

    # Get progression summary
    summary = systems["progression"].get_progression_summary(world, player_id)
    print(f"    Skills: {summary['skills']}")

    # 5. ITEM USAGE
    print("\n[5] Using health potion...")
    item_data = {
        "item_type": "consumable",
        "effects": {"heal": 50}
    }
    systems["inventory"].use_item(world, player_id, "health_potion", item_data)
    print("    ✓ Used health potion, restored 50 HP")

    # 6. QUEST SYSTEM (if quest exists)
    print("\n[6] Quest system...")
    # Note: This would work if we had created a quest entity
    # For now, just show the system is ready
    active_quests = systems["quest"].get_active_quests(world)
    print(f"    Active quests: {len(active_quests)}")

    print("\n" + "="*60)
    print("GAMEPLAY DEMONSTRATION COMPLETE")
    print("="*60)


def game_loop_example(world, systems, delta_time=0.016):
    """
    Example of a single game loop iteration.

    Args:
        world: ECS world
        systems: Dictionary of systems
        delta_time: Time since last frame (default: 16ms = 60 FPS)
    """
    # Update all systems in order
    for system_name, system in systems.items():
        if system.enabled:
            system.update(world, delta_time)


def cleanup_systems(systems):
    """
    Clean up all systems before shutdown.

    Args:
        systems: Dictionary of systems
    """
    for system in systems.values():
        system.shutdown()

    print("✓ All systems shut down cleanly")


def main():
    """
    Main function demonstrating full gameplay system integration.
    """
    print("="*60)
    print("ERROR BOUNDARIES - GAMEPLAY SYSTEMS INTEGRATION")
    print("="*60)

    # Setup
    world, systems, entity_factory = setup_game_systems()

    # Spawn entities
    entities = spawn_game_entities(world, entity_factory)

    # Demonstrate gameplay
    demonstrate_gameplay_flow(world, systems, entities)

    # Simulate a few game loop iterations
    print("\n[GAME LOOP] Running 5 frames...")
    for i in range(5):
        game_loop_example(world, systems, delta_time=0.016)
    print("✓ Game loop executed successfully")

    # Cleanup
    print("\n[CLEANUP] Shutting down systems...")
    cleanup_systems(systems)

    print("\n✓ Integration example completed successfully!")


if __name__ == "__main__":
    main()
