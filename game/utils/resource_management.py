"""
Resource management utility for space mining games.
Handles inventory, cargo management, and resource trading.
"""

from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, field


@dataclass
class CargoHold:
    """Cargo hold for storing resources."""

    capacity: int = 100  # Maximum cargo units
    contents: Dict[str, int] = field(default_factory=dict)  # resource_type -> quantity

    def get_used_space(self) -> int:
        """Get total used cargo space."""
        return sum(self.contents.values())

    def get_free_space(self) -> int:
        """Get available cargo space."""
        return self.capacity - self.get_used_space()

    def is_full(self) -> bool:
        """Check if cargo is full."""
        return self.get_used_space() >= self.capacity

    def is_empty(self) -> bool:
        """Check if cargo is empty."""
        return self.get_used_space() == 0

    def add_resource(self, resource_type: str, amount: int) -> int:
        """
        Add resources to cargo.

        Args:
            resource_type: Type of resource
            amount: Amount to add

        Returns:
            Amount actually added (may be less if cargo is full)
        """
        free_space = self.get_free_space()
        amount_to_add = min(amount, free_space)

        if amount_to_add > 0:
            if resource_type in self.contents:
                self.contents[resource_type] += amount_to_add
            else:
                self.contents[resource_type] = amount_to_add

        return amount_to_add

    def remove_resource(self, resource_type: str, amount: int) -> int:
        """
        Remove resources from cargo.

        Args:
            resource_type: Type of resource
            amount: Amount to remove

        Returns:
            Amount actually removed
        """
        if resource_type not in self.contents:
            return 0

        current = self.contents[resource_type]
        amount_to_remove = min(amount, current)

        self.contents[resource_type] -= amount_to_remove

        # Clean up if empty
        if self.contents[resource_type] <= 0:
            del self.contents[resource_type]

        return amount_to_remove

    def get_resource_count(self, resource_type: str) -> int:
        """Get amount of a specific resource."""
        return self.contents.get(resource_type, 0)

    def clear(self) -> None:
        """Empty the cargo hold."""
        self.contents.clear()

    def get_fill_percentage(self) -> float:
        """Get cargo fill percentage (0.0 to 1.0)."""
        if self.capacity == 0:
            return 0.0
        return self.get_used_space() / self.capacity

    def get_resource_list(self) -> List[Tuple[str, int]]:
        """Get list of resources as (type, amount) tuples."""
        return list(self.contents.items())


@dataclass
class TradingStation:
    """A space station that buys/sells resources."""

    x: float
    y: float
    radius: float = 80.0
    name: str = "Trading Station"

    # Buy prices (what station pays for resources)
    buy_prices: Dict[str, int] = field(default_factory=dict)

    # Sell prices (what station charges for items)
    sell_prices: Dict[str, int] = field(default_factory=dict)

    # Station inventory (for selling to player)
    inventory: Dict[str, int] = field(default_factory=dict)

    # Credits available (for buying from player)
    credits: int = 10000

    def __post_init__(self):
        """Initialize default prices if not set."""
        if not self.buy_prices:
            self.buy_prices = {
                "iron": 10,
                "copper": 15,
                "silver": 25,
                "gold": 50,
                "platinum": 100,
                "titanium": 75,
            }

    def contains_point(self, x: float, y: float) -> bool:
        """Check if point is within station radius."""
        import math
        dx = x - self.x
        dy = y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.radius

    def sell_resource_to_station(self, resource_type: str, amount: int) -> int:
        """
        Sell resources to station.

        Args:
            resource_type: Type of resource
            amount: Amount to sell

        Returns:
            Credits earned
        """
        if resource_type not in self.buy_prices:
            return 0

        price_per_unit = self.buy_prices[resource_type]
        total_value = price_per_unit * amount

        # Station buys the resources (we don't track what it bought)
        return total_value

    def get_buy_price(self, resource_type: str, amount: int = 1) -> int:
        """Get price station pays for resources."""
        return self.buy_prices.get(resource_type, 0) * amount

    def get_sell_price(self, item_type: str, amount: int = 1) -> int:
        """Get price station charges for items."""
        return self.sell_prices.get(item_type, 0) * amount


class ResourceTracker:
    """Tracks total resources collected and statistics."""

    def __init__(self):
        """Initialize resource tracker."""
        self.total_collected: Dict[str, int] = {}
        self.total_sold: Dict[str, int] = {}
        self.total_credits_earned: int = 0

    def record_collection(self, resource_type: str, amount: int) -> None:
        """Record resources collected."""
        if resource_type in self.total_collected:
            self.total_collected[resource_type] += amount
        else:
            self.total_collected[resource_type] = amount

    def record_sale(self, resource_type: str, amount: int, credits: int) -> None:
        """Record resources sold."""
        if resource_type in self.total_sold:
            self.total_sold[resource_type] += amount
        else:
            self.total_sold[resource_type] = amount

        self.total_credits_earned += credits

    def get_total_collected(self, resource_type: str = None) -> int:
        """Get total resources collected."""
        if resource_type:
            return self.total_collected.get(resource_type, 0)
        return sum(self.total_collected.values())

    def get_total_sold(self, resource_type: str = None) -> int:
        """Get total resources sold."""
        if resource_type:
            return self.total_sold.get(resource_type, 0)
        return sum(self.total_sold.values())

    def get_total_credits(self) -> int:
        """Get total credits earned."""
        return self.total_credits_earned

    def get_statistics(self) -> Dict[str, any]:
        """Get detailed statistics."""
        return {
            'total_collected': self.get_total_collected(),
            'total_sold': self.get_total_sold(),
            'total_credits': self.total_credits_earned,
            'by_resource': {
                resource: {
                    'collected': self.total_collected.get(resource, 0),
                    'sold': self.total_sold.get(resource, 0)
                }
                for resource in set(list(self.total_collected.keys()) +
                                   list(self.total_sold.keys()))
            }
        }


def calculate_cargo_value(cargo: CargoHold, prices: Dict[str, int]) -> int:
    """
    Calculate total value of cargo.

    Args:
        cargo: Cargo hold
        prices: Price per unit for each resource type

    Returns:
        Total value in credits
    """
    total = 0
    for resource_type, amount in cargo.contents.items():
        price = prices.get(resource_type, 0)
        total += price * amount
    return total


def transfer_all_resources(from_cargo: CargoHold, to_cargo: CargoHold) -> int:
    """
    Transfer all resources from one cargo hold to another.

    Args:
        from_cargo: Source cargo hold
        to_cargo: Destination cargo hold

    Returns:
        Number of units transferred
    """
    transferred = 0

    for resource_type, amount in list(from_cargo.contents.items()):
        # Try to add to destination
        added = to_cargo.add_resource(resource_type, amount)

        # Remove from source
        from_cargo.remove_resource(resource_type, added)

        transferred += added

    return transferred
