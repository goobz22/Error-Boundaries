"""
ECS World - manages all entities and components.

The World is the central data structure that holds all game state.
It provides efficient queries for systems to operate on entities.
"""

from typing import Type, Any, Optional, Iterator
from collections import defaultdict
import uuid
from .component import Component


class Entity:
    """Entity is just an ID with an active flag."""

    def __init__(self, entity_id: str = None):
        self.id = entity_id or str(uuid.uuid4())
        self.active = True

    def __repr__(self):
        return f"Entity(id={self.id}, active={self.active})"


class World:
    """
    ECS World that manages entities and components.

    Components are stored in a dict[ComponentType][entity_id] structure
    for efficient querying and cache-friendly iteration.
    """

    def __init__(self):
        self.entities: dict[str, Entity] = {}
        self.components: dict[Type[Component], dict[str, Component]] = defaultdict(dict)
        self._entity_components: dict[str, set[Type[Component]]] = defaultdict(set)

    def create_entity(self, entity_id: str = None) -> Entity:
        """Create a new entity and return it."""
        entity = Entity(entity_id)
        self.entities[entity.id] = entity
        return entity

    def destroy_entity(self, entity_id: str) -> None:
        """Remove an entity and all its components."""
        if entity_id in self.entities:
            # Remove all components
            for component_type in self._entity_components[entity_id].copy():
                self.remove_component(entity_id, component_type)

            # Remove entity
            del self.entities[entity_id]
            if entity_id in self._entity_components:
                del self._entity_components[entity_id]

    def add_component(self, entity_id: str, component: Component) -> None:
        """Add a component to an entity."""
        if entity_id not in self.entities:
            raise ValueError(f"Entity {entity_id} does not exist")

        component_type = type(component)
        self.components[component_type][entity_id] = component
        self._entity_components[entity_id].add(component_type)

    def remove_component(self, entity_id: str, component_type: Type[Component]) -> None:
        """Remove a component from an entity."""
        if component_type in self.components:
            if entity_id in self.components[component_type]:
                del self.components[component_type][entity_id]

        if entity_id in self._entity_components:
            self._entity_components[entity_id].discard(component_type)

    def get_component(self, entity_id: str, component_type: Type[Component]) -> Optional[Component]:
        """Get a component from an entity."""
        if component_type in self.components:
            return self.components[component_type].get(entity_id)
        return None

    def has_component(self, entity_id: str, component_type: Type[Component]) -> bool:
        """Check if an entity has a component."""
        return component_type in self.components and entity_id in self.components[component_type]

    def get_components(self, entity_id: str) -> dict[Type[Component], Component]:
        """Get all components for an entity."""
        result = {}
        if entity_id in self._entity_components:
            for component_type in self._entity_components[entity_id]:
                result[component_type] = self.components[component_type][entity_id]
        return result

    def query(self, *component_types: Type[Component]) -> Iterator[tuple[str, tuple[Component, ...]]]:
        """
        Query entities that have ALL specified component types.

        Returns an iterator of (entity_id, (component1, component2, ...)) tuples.

        Example:
            for entity_id, (transform, health) in world.query(Transform, Health):
                print(f"Entity {entity_id} at ({transform.x}, {transform.y}) has {health.current} HP")
        """
        if not component_types:
            return

        # Find the smallest component set to iterate over (optimization)
        smallest_type = min(component_types, key=lambda t: len(self.components.get(t, {})))

        # Iterate over entities with the smallest component set
        for entity_id in self.components.get(smallest_type, {}).keys():
            # Check if entity is active
            if entity_id not in self.entities or not self.entities[entity_id].active:
                continue

            # Check if entity has all required components
            components = []
            has_all = True
            for component_type in component_types:
                component = self.get_component(entity_id, component_type)
                if component is None:
                    has_all = False
                    break
                components.append(component)

            if has_all:
                yield entity_id, tuple(components)

    def query_single(self, component_type: Type[Component]) -> Iterator[tuple[str, Component]]:
        """
        Query entities that have a single component type.
        Optimized version for single-component queries.
        """
        for entity_id, component in self.components.get(component_type, {}).items():
            if entity_id in self.entities and self.entities[entity_id].active:
                yield entity_id, component

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Get an entity by ID."""
        return self.entities.get(entity_id)

    def entity_exists(self, entity_id: str) -> bool:
        """Check if an entity exists and is active."""
        entity = self.entities.get(entity_id)
        return entity is not None and entity.active

    def deactivate_entity(self, entity_id: str) -> None:
        """Deactivate an entity (won't appear in queries)."""
        if entity_id in self.entities:
            self.entities[entity_id].active = False

    def activate_entity(self, entity_id: str) -> None:
        """Activate an entity (will appear in queries)."""
        if entity_id in self.entities:
            self.entities[entity_id].active = True

    def clear(self) -> None:
        """Clear all entities and components."""
        self.entities.clear()
        self.components.clear()
        self._entity_components.clear()

    def get_entity_count(self) -> int:
        """Get the total number of active entities."""
        return sum(1 for e in self.entities.values() if e.active)

    def get_component_count(self, component_type: Type[Component]) -> int:
        """Get the number of entities with a specific component."""
        return len(self.components.get(component_type, {}))

    def to_dict(self) -> dict:
        """Serialize world to dictionary for saving."""
        result = {
            "entities": {},
            "components": {}
        }

        for entity_id, entity in self.entities.items():
            result["entities"][entity_id] = {
                "active": entity.active
            }

        for component_type, entity_components in self.components.items():
            component_type_name = f"{component_type.__module__}.{component_type.__name__}"
            result["components"][component_type_name] = {}
            for entity_id, component in entity_components.items():
                result["components"][component_type_name][entity_id] = component.__dict__

        return result

    def __repr__(self):
        return f"World(entities={len(self.entities)}, active={self.get_entity_count()})"
