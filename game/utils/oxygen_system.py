"""
Oxygen System - Manages underwater breathing and surfacing
For Pixel Dive game
"""


class OxygenSystem:
    """Manages oxygen meter and breathing mechanics"""

    def __init__(self):
        """Initialize oxygen system"""
        self.max_oxygen = 100.0
        self.oxygen = self.max_oxygen
        self.oxygen_drain_rate = 8.0  # Oxygen per second underwater
        self.oxygen_refill_rate = 30.0  # Oxygen per second at surface
        self.low_oxygen_threshold = 25.0
        self.running_out = False

    def update(self, dt: float, is_underwater: bool, depth: float):
        """
        Update oxygen level based on depth and position

        Args:
            dt: Delta time
            is_underwater: Whether player is underwater
            depth: Current depth below surface (0 at surface)
        """
        if is_underwater and depth > 0:
            # Drain oxygen underwater - faster at greater depths
            depth_multiplier = 1.0 + (depth / 1000.0) * 0.5  # Up to 1.5x drain at max depth
            self.oxygen -= self.oxygen_drain_rate * depth_multiplier * dt
            self.oxygen = max(0, self.oxygen)

            # Check if running low
            self.running_out = self.oxygen < self.low_oxygen_threshold
        else:
            # Refill oxygen at surface
            self.oxygen += self.oxygen_refill_rate * dt
            self.oxygen = min(self.max_oxygen, self.oxygen)
            self.running_out = False

    def is_empty(self) -> bool:
        """Check if oxygen is depleted"""
        return self.oxygen <= 0

    def get_percentage(self) -> float:
        """Get oxygen as percentage"""
        return (self.oxygen / self.max_oxygen) * 100

    def upgrade_capacity(self, amount: float):
        """Upgrade max oxygen capacity"""
        self.max_oxygen += amount
        self.oxygen = self.max_oxygen

    def upgrade_efficiency(self, reduction: float):
        """Reduce oxygen drain rate (better efficiency)"""
        self.oxygen_drain_rate = max(1.0, self.oxygen_drain_rate - reduction)
