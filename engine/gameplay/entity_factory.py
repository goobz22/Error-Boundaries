"""
Entity Factory - Creates entities from JSON templates.

This factory allows game designers to define entities in JSON files
and spawn them at runtime. It's the bridge between data and the ECS.
"""

import json
import os
from typing import Optional, Any
from pathlib import Path

from engine.ecs import (
    World, Component, Transform, Renderable, Health, Inventory,
    Stats, Experience, Skills, Quest, QuestGiver, Dialogue,
    Combat, AI, Item, PlayerTag, ErrorEntity, Velocity, Tags
)
from engine.core.event_bus import get_event_bus, EntityCreatedEvent


class EntityFactory:
    """
    Factory for creating entities from templates.

    Templates are JSON files that define component data.
    The factory loads templates and creates entities with the specified components.
    """

    def __init__(self, template_dir: str = None):
        """
        Initialize the entity factory.

        Args:
            template_dir: Directory containing entity template JSON files
        """
        self.template_dir = template_dir
        self.templates: dict[str, dict] = {}
        self.event_bus = get_event_bus()

        # Component type mapping
        self._component_types = {
            "Transform": Transform,
            "Renderable": Renderable,
            "Health": Health,
            "Inventory": Inventory,
            "Stats": Stats,
            "Experience": Experience,
            "Skills": Skills,
            "Quest": Quest,
            "QuestGiver": QuestGiver,
            "Dialogue": Dialogue,
            "Combat": Combat,
            "AI": AI,
            "Item": Item,
            "PlayerTag": PlayerTag,
            "ErrorEntity": ErrorEntity,
            "Velocity": Velocity,
            "Tags": Tags,
        }

        if template_dir:
            self.load_templates()

    def load_templates(self) -> None:
        """Load all entity templates from the template directory."""
        if not self.template_dir:
            return

        template_path = Path(self.template_dir)
        if not template_path.exists():
            print(f"Warning: Template directory {self.template_dir} does not exist")
            return

        for json_file in template_path.glob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    template = json.load(f)
                    template_name = json_file.stem
                    self.templates[template_name] = template
                    print(f"Loaded template: {template_name}")
            except Exception as e:
                print(f"Error loading template {json_file}: {e}")

    def load_template(self, template_name: str, file_path: str) -> None:
        """
        Load a single template from a file.

        Args:
            template_name: Name to register the template as
            file_path: Path to the JSON template file
        """
        try:
            with open(file_path, 'r') as f:
                template = json.load(f)
                self.templates[template_name] = template
                print(f"Loaded template: {template_name} from {file_path}")
        except Exception as e:
            print(f"Error loading template from {file_path}: {e}")

    def register_template(self, template_name: str, template_data: dict) -> None:
        """
        Register a template from a dictionary.

        Args:
            template_name: Name to register the template as
            template_data: Dictionary containing template definition
        """
        self.templates[template_name] = template_data

    def create_from_template(self, template_name: str, world: World,
                            entity_id: str = None, **overrides) -> Optional[str]:
        """
        Create an entity from a template.

        Args:
            template_name: Name of the template to use
            world: ECS world to create entity in
            entity_id: Optional custom entity ID
            **overrides: Component field overrides (e.g., Transform__x=100)

        Returns:
            Entity ID if successful, None otherwise

        Example:
            # Create entity at specific position
            factory.create_from_template("player", world, Transform__x=100, Transform__y=200)
        """
        if template_name not in self.templates:
            print(f"Error: Template '{template_name}' not found")
            return None

        template = self.templates[template_name]

        # Create entity
        entity = world.create_entity(entity_id)
        entity_id = entity.id

        # Add components from template
        if "components" in template:
            for component_name, component_data in template["components"].items():
                self._add_component_from_data(world, entity_id, component_name,
                                              component_data, overrides)

        # Publish entity created event
        event = EntityCreatedEvent(entity_id=int(entity_id) if entity_id.isdigit() else hash(entity_id))
        self.event_bus.publish(event)

        return entity_id

    def _add_component_from_data(self, world: World, entity_id: str,
                                 component_name: str, component_data: dict,
                                 overrides: dict) -> None:
        """
        Add a component to an entity from template data.

        Args:
            world: ECS world
            entity_id: Entity to add component to
            component_name: Name of component type
            component_data: Component data from template
            overrides: Override values
        """
        if component_name not in self._component_types:
            print(f"Warning: Unknown component type '{component_name}'")
            return

        component_class = self._component_types[component_name]

        # Merge template data with overrides
        merged_data = component_data.copy()
        override_prefix = f"{component_name}__"
        for key, value in overrides.items():
            if key.startswith(override_prefix):
                field_name = key[len(override_prefix):]
                merged_data[field_name] = value

        # Handle special cases for complex types
        merged_data = self._process_component_data(component_name, merged_data)

        try:
            # Create component instance
            component = component_class(**merged_data)
            world.add_component(entity_id, component)
        except Exception as e:
            print(f"Error creating component {component_name}: {e}")

    def _process_component_data(self, component_name: str, data: dict) -> dict:
        """
        Process component data to handle special types.

        Some fields need special handling (sets, lists, etc.)
        """
        processed = data.copy()

        # Tags component has a set field
        if component_name == "Tags" and "tags" in processed:
            if isinstance(processed["tags"], list):
                processed["tags"] = set(processed["tags"])

        # AI component has list of patrol points (tuples)
        if component_name == "AI" and "patrol_points" in processed:
            if isinstance(processed["patrol_points"], list):
                processed["patrol_points"] = [tuple(p) for p in processed["patrol_points"]]

        return processed

    def create_player(self, world: World, x: float = 0, y: float = 0) -> str:
        """
        Create a player entity.

        Args:
            world: ECS world
            x: Starting X position
            y: Starting Y position

        Returns:
            Entity ID
        """
        entity_id = self.create_from_template("player", world,
                                              Transform__x=x, Transform__y=y)
        if entity_id is None:
            # Fallback: create player manually if template doesn't exist
            entity = world.create_entity("player")
            world.add_component(entity.id, Transform(x=x, y=y))
            world.add_component(entity.id, Renderable(sprite_path="assets/sprites/player.png", layer=10))
            world.add_component(entity.id, Health(current=100, maximum=100))
            world.add_component(entity.id, Stats())
            world.add_component(entity.id, Experience())
            world.add_component(entity.id, Skills())
            world.add_component(entity.id, Inventory())
            world.add_component(entity.id, Combat(attack_power=15, faction="player"))
            world.add_component(entity.id, Velocity(max_speed=200))
            world.add_component(entity.id, PlayerTag())
            entity_id = entity.id

        return entity_id

    def create_enemy(self, world: World, enemy_type: str, x: float, y: float) -> Optional[str]:
        """
        Create an enemy entity.

        Args:
            world: ECS world
            enemy_type: Type of enemy (e.g., "goblin", "orc")
            x: X position
            y: Y position

        Returns:
            Entity ID if successful
        """
        template_name = f"enemy_{enemy_type}"
        return self.create_from_template(template_name, world,
                                        Transform__x=x, Transform__y=y)

    def create_npc(self, world: World, npc_type: str, x: float, y: float) -> Optional[str]:
        """
        Create an NPC entity.

        Args:
            world: ECS world
            npc_type: Type of NPC (e.g., "quest_giver", "merchant")
            x: X position
            y: Y position

        Returns:
            Entity ID if successful
        """
        template_name = f"npc_{npc_type}"
        return self.create_from_template(template_name, world,
                                        Transform__x=x, Transform__y=y)

    def create_item(self, world: World, item_type: str, x: float, y: float) -> Optional[str]:
        """
        Create an item entity.

        Args:
            world: ECS world
            item_type: Type of item (e.g., "health_potion", "sword")
            x: X position
            y: Y position

        Returns:
            Entity ID if successful
        """
        template_name = f"item_{item_type}"
        return self.create_from_template(template_name, world,
                                        Transform__x=x, Transform__y=y)

    def create_error_portal(self, world: World, x: float, y: float,
                          boundary_name: str, error_data: dict) -> str:
        """
        Create an error portal entity for player to debug.

        Args:
            world: ECS world
            x: X position
            y: Y position
            boundary_name: Which boundary has the error
            error_data: Error information

        Returns:
            Entity ID
        """
        entity = world.create_entity()
        world.add_component(entity.id, Transform(x=x, y=y))
        world.add_component(entity.id, Renderable(
            sprite_path="assets/sprites/error_portal.png",
            layer=15,
            color=(255, 50, 50, 255)
        ))
        world.add_component(entity.id, ErrorEntity(
            boundary_name=boundary_name,
            error_type=error_data.get("error_type", "RuntimeError"),
            error_message=error_data.get("error_message", "Unknown error"),
            code_snippet=error_data.get("code_snippet", ""),
            difficulty=error_data.get("difficulty", 1),
            xp_reward=error_data.get("xp_reward", 100),
            skill_reward=error_data.get("skill_reward", "debugger"),
            skill_reward_amount=error_data.get("skill_reward_amount", 10)
        ))
        world.add_component(entity.id, Tags(tags={"error_portal", "interactive"}))

        # Publish error spawned event
        # Note: Error spawned event not in new event system yet, skip for now
        # event = ErrorSpawnedEvent(entity_id=int(entity.id) if entity.id.isdigit() else hash(entity.id))
        # self.event_bus.publish(event)

        return entity.id

    def has_template(self, template_name: str) -> bool:
        """Check if a template exists."""
        return template_name in self.templates

    def get_template(self, template_name: str) -> Optional[dict]:
        """Get a template by name."""
        return self.templates.get(template_name)

    def list_templates(self) -> list[str]:
        """Get list of all loaded template names."""
        return list(self.templates.keys())
