"""
Inventory System - Manages item storage and manipulation.

Handles adding/removing items, item stacking, capacity management,
and item usage.
"""

from typing import Optional
from engine.ecs import System, World, Inventory, Item, Health, Stats
from engine.core import get_event_bus, GameEvent


class InventorySystem(System):
    """
    System for managing inventories.

    Handles:
    - Adding/removing items
    - Item stacking
    - Capacity limits
    - Item usage
    """

    def __init__(self):
        super().__init__(priority=30)
        self.event_bus = get_event_bus()

    def update(self, world: World, dt: float) -> None:
        """Update inventory system."""
        if not self.enabled:
            return

        # Inventory system is mostly event-driven
        # Could add passive effects here (item decay, etc.)
        pass

    def add_item(self, world: World, entity_id: str, item_id: str, quantity: int = 1) -> bool:
        """
        Add an item to an entity's inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            item_id: Item identifier
            quantity: Number of items to add

        Returns:
            True if item was added successfully
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            print(f"Entity {entity_id} has no inventory")
            return False

        # Check capacity
        if inventory.is_full and item_id not in inventory.items:
            self.event_bus.publish(GameEvent.INVENTORY_FULL, {
                "entity_id": entity_id
            })
            print(f"Inventory full for entity {entity_id}")
            return False

        # Add item
        if item_id in inventory.items:
            inventory.items[item_id] += quantity
        else:
            # Check if we have space for a new item type
            if inventory.is_full:
                self.event_bus.publish(GameEvent.INVENTORY_FULL, {
                    "entity_id": entity_id
                })
                return False
            inventory.items[item_id] = quantity

        # Publish event
        self.event_bus.publish(GameEvent.ITEM_ADDED, {
            "entity_id": entity_id,
            "item_id": item_id,
            "quantity": quantity
        })

        return True

    def remove_item(self, world: World, entity_id: str, item_id: str, quantity: int = 1) -> bool:
        """
        Remove an item from an entity's inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            item_id: Item identifier
            quantity: Number of items to remove

        Returns:
            True if item was removed successfully
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        if item_id not in inventory.items:
            return False

        if inventory.items[item_id] < quantity:
            return False

        # Remove item
        inventory.items[item_id] -= quantity

        # Remove from dict if quantity is 0
        if inventory.items[item_id] <= 0:
            del inventory.items[item_id]

        # Publish event
        self.event_bus.publish(GameEvent.ITEM_REMOVED, {
            "entity_id": entity_id,
            "item_id": item_id,
            "quantity": quantity
        })

        return True

    def has_item(self, world: World, entity_id: str, item_id: str, quantity: int = 1) -> bool:
        """
        Check if an entity has an item.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            item_id: Item identifier
            quantity: Number of items to check for

        Returns:
            True if entity has at least the specified quantity
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        return inventory.items.get(item_id, 0) >= quantity

    def get_item_count(self, world: World, entity_id: str, item_id: str) -> int:
        """
        Get the quantity of an item in an inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            item_id: Item identifier

        Returns:
            Quantity of the item (0 if not found)
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return 0

        return inventory.items.get(item_id, 0)

    def use_item(self, world: World, entity_id: str, item_id: str,
                item_data: dict = None) -> bool:
        """
        Use an item from inventory.

        Args:
            world: ECS world
            entity_id: Entity using the item
            item_id: Item identifier
            item_data: Item data (effects, etc.)

        Returns:
            True if item was used successfully
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        if not self.has_item(world, entity_id, item_id):
            return False

        # Apply item effects if provided
        if item_data and "effects" in item_data:
            self._apply_item_effects(world, entity_id, item_data["effects"])

        # Remove item from inventory (consumables)
        item_type = item_data.get("item_type", "consumable") if item_data else "consumable"
        if item_type == "consumable":
            self.remove_item(world, entity_id, item_id, 1)

        # Publish event
        self.event_bus.publish(GameEvent.ITEM_USED, {
            "entity_id": entity_id,
            "item_id": item_id
        })

        return True

    def _apply_item_effects(self, world: World, entity_id: str, effects: dict) -> None:
        """
        Apply item effects to an entity.

        Args:
            world: ECS world
            entity_id: Entity to apply effects to
            effects: Dictionary of effects
        """
        # Health restoration
        if "heal" in effects:
            health = world.get_component(entity_id, Health)
            if health:
                heal_amount = effects["heal"]
                health.current = min(health.current + heal_amount, health.maximum)
                self.event_bus.publish(GameEvent.ENTITY_HEALED, {
                    "entity_id": entity_id,
                    "amount": heal_amount,
                    "source": "item"
                })

        # Stat boosts (temporary or permanent)
        if "stat_boost" in effects:
            stats = world.get_component(entity_id, Stats)
            if stats:
                for stat_name, boost_amount in effects["stat_boost"].items():
                    if hasattr(stats, stat_name):
                        current = getattr(stats, stat_name)
                        setattr(stats, stat_name, current + boost_amount)

        # Max health increase
        if "max_health" in effects:
            health = world.get_component(entity_id, Health)
            if health:
                health.maximum += effects["max_health"]
                health.current += effects["max_health"]

    def transfer_item(self, world: World, from_entity_id: str, to_entity_id: str,
                     item_id: str, quantity: int = 1) -> bool:
        """
        Transfer an item between inventories.

        Args:
            world: ECS world
            from_entity_id: Source entity
            to_entity_id: Destination entity
            item_id: Item identifier
            quantity: Number of items to transfer

        Returns:
            True if transfer was successful
        """
        # Check if source has the item
        if not self.has_item(world, from_entity_id, item_id, quantity):
            return False

        # Try to add to destination
        if not self.add_item(world, to_entity_id, item_id, quantity):
            return False

        # Remove from source
        self.remove_item(world, from_entity_id, item_id, quantity)

        return True

    def add_gold(self, world: World, entity_id: str, amount: int) -> bool:
        """
        Add gold to an entity's inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            amount: Amount of gold to add

        Returns:
            True if gold was added
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        inventory.gold += amount
        return True

    def remove_gold(self, world: World, entity_id: str, amount: int) -> bool:
        """
        Remove gold from an entity's inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            amount: Amount of gold to remove

        Returns:
            True if gold was removed (entity had enough)
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        if inventory.gold < amount:
            return False

        inventory.gold -= amount
        return True

    def has_gold(self, world: World, entity_id: str, amount: int) -> bool:
        """
        Check if an entity has enough gold.

        Args:
            world: ECS world
            entity_id: Entity with inventory
            amount: Amount of gold to check for

        Returns:
            True if entity has at least the specified amount
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        return inventory.gold >= amount

    def clear_inventory(self, world: World, entity_id: str) -> bool:
        """
        Clear all items from an inventory.

        Args:
            world: ECS world
            entity_id: Entity with inventory

        Returns:
            True if inventory was cleared
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return False

        inventory.items.clear()
        return True

    def get_inventory_contents(self, world: World, entity_id: str) -> Optional[dict]:
        """
        Get the full inventory contents.

        Args:
            world: ECS world
            entity_id: Entity with inventory

        Returns:
            Dictionary with items and gold, or None
        """
        inventory = world.get_component(entity_id, Inventory)
        if not inventory:
            return None

        return {
            "items": inventory.items.copy(),
            "gold": inventory.gold,
            "capacity": inventory.capacity,
            "total_items": inventory.total_items,
            "is_full": inventory.is_full
        }
