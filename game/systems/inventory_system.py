"""
Inventory System - Manages item collection and usage.
"""

from engine.ecs import System, World, Inventory, Item, Transform, PlayerTag
from engine.core.event_bus import get_event_bus


class InventorySystem(System):
    """
    Handles inventory management and item usage.

    Priority: 60
    """

    def __init__(self):
        super().__init__(priority=60)
        self.event_bus = get_event_bus()

    def update(self, world: World, dt: float) -> None:
        """Update inventory logic."""
        # Stub implementation
        # TODO: Implement item pickup detection, auto-collect, etc.
        pass

    def add_item(self, world: World, entity_id: str, item_id: str, quantity: int = 1) -> bool:
        """
        Add an item to an entity's inventory.

        Returns:
            True if item was added successfully
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        if inventory.is_full and item_id not in inventory.items:
            # TODO: Publish inventory full event using new event system
            return False

        # Add item
        if item_id in inventory.items:
            inventory.items[item_id] += quantity
        else:
            inventory.items[item_id] = quantity

        # TODO: Publish item added event using new event system

        return True

    def remove_item(self, world: World, entity_id: str, item_id: str, quantity: int = 1) -> bool:
        """
        Remove an item from an entity's inventory.

        Returns:
            True if item was removed successfully
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory or item_id not in inventory.items:
            return False

        if inventory.items[item_id] < quantity:
            return False

        # Remove item
        inventory.items[item_id] -= quantity
        if inventory.items[item_id] <= 0:
            del inventory.items[item_id]

        # TODO: Publish item removed event using new event system

        return True

    def use_item(self, world: World, entity_id: str, item_id: str) -> bool:
        """
        Use an item from inventory.

        Returns:
            True if item was used successfully
        """
        # Stub
        # TODO: Implement item effects
        # TODO: Publish item used event using new event system
        return True
