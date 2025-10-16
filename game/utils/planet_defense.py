"""
Planet defense utilities for Void Defenders game.
Handles planet health, damage, and defensive mechanics.
"""

from typing import Tuple, Optional
import math


class Planet:
    """Represents a planet to defend."""

    def __init__(self, x: float, y: float, radius: float, max_health: int = 100):
        """
        Initialize planet.

        Args:
            x: X coordinate
            y: Y coordinate
            radius: Planet radius
            max_health: Maximum health
        """
        self.x = x
        self.y = y
        self.radius = radius
        self.max_health = max_health
        self.health = max_health
        self.is_destroyed = False

    def take_damage(self, damage: int) -> None:
        """
        Apply damage to planet.

        Args:
            damage: Damage amount
        """
        self.health -= damage
        if self.health <= 0:
            self.health = 0
            self.is_destroyed = True

    def heal(self, amount: int) -> None:
        """
        Heal the planet.

        Args:
            amount: Healing amount
        """
        self.health = min(self.max_health, self.health + amount)

    def get_health_percentage(self) -> float:
        """Get health as percentage (0.0 to 1.0)."""
        return self.health / self.max_health if self.max_health > 0 else 0.0

    def contains_point(self, x: float, y: float) -> bool:
        """Check if point is inside planet."""
        dx = x - self.x
        dy = y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.radius


class Shield:
    """Represents a defensive shield around the planet."""

    def __init__(self, planet: Planet, capacity: int = 50):
        """
        Initialize shield.

        Args:
            planet: Planet to protect
            capacity: Shield capacity
        """
        self.planet = planet
        self.max_capacity = capacity
        self.capacity = capacity
        self.recharge_rate = 5.0  # Per second
        self.active = True
        self.recharge_delay = 2.0  # Delay after hit before recharging
        self.recharge_timer = 0.0

    def absorb_damage(self, damage: int) -> int:
        """
        Absorb damage with shield.

        Args:
            damage: Incoming damage

        Returns:
            Damage that passed through shield
        """
        if not self.active or self.capacity <= 0:
            return damage

        absorbed = min(damage, self.capacity)
        self.capacity -= absorbed
        remaining_damage = damage - absorbed

        # Reset recharge timer
        self.recharge_timer = self.recharge_delay

        if self.capacity <= 0:
            self.active = False

        return remaining_damage

    def update(self, dt: float) -> None:
        """
        Update shield recharge.

        Args:
            dt: Delta time in seconds
        """
        if self.recharge_timer > 0:
            self.recharge_timer -= dt
            return

        # Recharge shield
        if self.capacity < self.max_capacity:
            self.capacity = min(
                self.max_capacity,
                self.capacity + self.recharge_rate * dt
            )

            if self.capacity > 0:
                self.active = True

    def get_capacity_percentage(self) -> float:
        """Get shield capacity as percentage (0.0 to 1.0)."""
        return self.capacity / self.max_capacity if self.max_capacity > 0 else 0.0


def calculate_interception_point(
    target_x: float,
    target_y: float,
    target_vx: float,
    target_vy: float,
    shooter_x: float,
    shooter_y: float,
    projectile_speed: float
) -> Optional[Tuple[float, float]]:
    """
    Calculate where to aim to intercept a moving target.

    Args:
        target_x: Target X position
        target_y: Target Y position
        target_vx: Target X velocity
        target_vy: Target Y velocity
        shooter_x: Shooter X position
        shooter_y: Shooter Y position
        projectile_speed: Projectile speed

    Returns:
        (x, y) aim position or None if no solution
    """
    # Relative position
    dx = target_x - shooter_x
    dy = target_y - shooter_y

    # Quadratic equation coefficients for intercept
    # |target_pos + target_vel * t - shooter_pos| = projectile_speed * t
    a = target_vx * target_vx + target_vy * target_vy - projectile_speed * projectile_speed
    b = 2 * (dx * target_vx + dy * target_vy)
    c = dx * dx + dy * dy

    # Solve quadratic equation
    discriminant = b * b - 4 * a * c

    if discriminant < 0:
        # No solution - just aim at current position
        return (target_x, target_y)

    # Take the smaller positive root
    if abs(a) < 0.001:
        # Linear case
        if abs(b) < 0.001:
            return (target_x, target_y)
        t = -c / b
    else:
        sqrt_disc = math.sqrt(discriminant)
        t1 = (-b + sqrt_disc) / (2 * a)
        t2 = (-b - sqrt_disc) / (2 * a)

        # Choose smallest positive time
        if t1 >= 0 and t2 >= 0:
            t = min(t1, t2)
        elif t1 >= 0:
            t = t1
        elif t2 >= 0:
            t = t2
        else:
            return (target_x, target_y)

    # Calculate intercept point
    intercept_x = target_x + target_vx * t
    intercept_y = target_y + target_vy * t

    return (intercept_x, intercept_y)
