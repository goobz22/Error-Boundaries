"""
Shield system for protecting entities from damage.
Features rechargeable shields, visual effects, and damage absorption.
"""

from typing import Optional, Tuple
from dataclasses import dataclass
import math


@dataclass
class Shield:
    """Energy shield that absorbs damage."""
    max_strength: int
    current_strength: int
    recharge_rate: float  # HP per second
    recharge_delay: float  # Seconds before recharging after hit
    damage_delay_timer: float = 0.0
    pulse_timer: float = 0.0
    hit_flash_timer: float = 0.0

    def take_damage(self, damage: int) -> int:
        """
        Absorb damage with the shield.

        Args:
            damage: Incoming damage

        Returns:
            Overflow damage (if shield breaks)
        """
        if self.current_strength <= 0:
            return damage  # Shield is down, no protection

        # Shield absorbs damage
        overflow = 0
        if damage > self.current_strength:
            overflow = damage - self.current_strength
            self.current_strength = 0
        else:
            self.current_strength -= damage

        # Reset recharge delay
        self.damage_delay_timer = self.recharge_delay
        self.hit_flash_timer = 0.2  # Flash for 0.2 seconds

        return overflow

    def update(self, dt: float):
        """Update shield state."""
        # Update timers
        self.pulse_timer += dt
        if self.pulse_timer > 2.0:
            self.pulse_timer = 0.0

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

        # Recharge shield
        if self.current_strength < self.max_strength:
            if self.damage_delay_timer > 0:
                self.damage_delay_timer -= dt
            else:
                # Recharge
                self.current_strength += self.recharge_rate * dt
                if self.current_strength > self.max_strength:
                    self.current_strength = self.max_strength

    def is_active(self) -> bool:
        """Check if shield is active."""
        return self.current_strength > 0

    def get_strength_ratio(self) -> float:
        """Get shield strength as a ratio (0-1)."""
        return self.current_strength / self.max_strength if self.max_strength > 0 else 0.0

    def is_hit_flashing(self) -> bool:
        """Check if shield should show hit flash."""
        return self.hit_flash_timer > 0

    def get_pulse_alpha(self) -> float:
        """Get pulse alpha for visual effect (0-1)."""
        # Sine wave pulse
        return 0.5 + 0.5 * math.sin(self.pulse_timer * math.pi)

    def recharge_instantly(self, amount: int):
        """Instantly recharge shield by amount."""
        self.current_strength = min(self.max_strength, self.current_strength + amount)


class ShieldManager:
    """Manages shields for multiple entities."""

    def __init__(self):
        """Initialize shield manager."""
        self.shields = {}  # entity_id -> Shield

    def add_shield(
        self,
        entity_id: int,
        max_strength: int,
        recharge_rate: float = 10.0,
        recharge_delay: float = 2.0
    ) -> Shield:
        """
        Add a shield to an entity.

        Args:
            entity_id: Entity identifier
            max_strength: Maximum shield HP
            recharge_rate: HP recharged per second
            recharge_delay: Delay before recharging after damage

        Returns:
            Created Shield instance
        """
        shield = Shield(
            max_strength=max_strength,
            current_strength=max_strength,
            recharge_rate=recharge_rate,
            recharge_delay=recharge_delay
        )
        self.shields[entity_id] = shield
        return shield

    def get_shield(self, entity_id: int) -> Optional[Shield]:
        """Get shield for entity."""
        return self.shields.get(entity_id)

    def has_shield(self, entity_id: int) -> bool:
        """Check if entity has a shield."""
        return entity_id in self.shields

    def remove_shield(self, entity_id: int):
        """Remove shield from entity."""
        if entity_id in self.shields:
            del self.shields[entity_id]

    def update(self, dt: float):
        """Update all shields."""
        for shield in self.shields.values():
            shield.update(dt)

    def apply_damage(self, entity_id: int, damage: int) -> int:
        """
        Apply damage to entity's shield.

        Args:
            entity_id: Entity to damage
            damage: Amount of damage

        Returns:
            Overflow damage after shield absorption
        """
        if entity_id not in self.shields:
            return damage

        return self.shields[entity_id].take_damage(damage)

    def clear(self):
        """Remove all shields."""
        self.shields.clear()


def create_standard_shield() -> Shield:
    """Create a standard player shield."""
    return Shield(
        max_strength=100,
        current_strength=100,
        recharge_rate=15.0,
        recharge_delay=3.0
    )


def create_heavy_shield() -> Shield:
    """Create a heavy shield (boss)."""
    return Shield(
        max_strength=300,
        current_strength=300,
        recharge_rate=5.0,
        recharge_delay=5.0
    )


def create_quick_shield() -> Shield:
    """Create a quick-recharge shield."""
    return Shield(
        max_strength=50,
        current_strength=50,
        recharge_rate=30.0,
        recharge_delay=1.5
    )
