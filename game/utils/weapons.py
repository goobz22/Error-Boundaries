"""
Weapon systems for space shooter games.
"""

from typing import List, Tuple, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import math


class WeaponType(Enum):
    """Types of weapons."""
    SINGLE = "single"
    DOUBLE = "double"
    TRIPLE = "triple"
    SPREAD = "spread"
    LASER = "laser"
    MISSILE = "missile"


@dataclass
class Projectile:
    """A single projectile."""
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    size: float
    color: Tuple[int, int, int]
    lifetime: float = 5.0
    age: float = 0.0
    owner: str = "player"  # "player" or "enemy"
    homing_target: Optional[Tuple[float, float]] = None
    homing_strength: float = 0.0

    def update(self, dt: float):
        """Update projectile position."""
        self.age += dt

        # Apply homing
        if self.homing_target and self.homing_strength > 0:
            dx = self.homing_target[0] - self.x
            dy = self.homing_target[1] - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 0:
                self.vx += (dx / dist) * self.homing_strength * dt
                self.vy += (dy / dist) * self.homing_strength * dt

        self.x += self.vx * dt
        self.y += self.vy * dt

    def is_alive(self) -> bool:
        """Check if projectile is still alive."""
        return self.age < self.lifetime


class Weapon:
    """Base weapon class."""

    def __init__(
        self,
        fire_rate: float = 0.2,
        projectile_speed: float = 500.0,
        damage: int = 10,
        color: Tuple[int, int, int] = (255, 255, 0)
    ):
        """
        Initialize weapon.

        Args:
            fire_rate: Seconds between shots
            projectile_speed: Speed of projectiles
            damage: Damage per projectile
            color: Projectile color
        """
        self.fire_rate = fire_rate
        self.projectile_speed = projectile_speed
        self.damage = damage
        self.color = color
        self.cooldown = 0.0

    def update(self, dt: float):
        """Update weapon cooldown."""
        if self.cooldown > 0:
            self.cooldown -= dt
            if self.cooldown < 0:
                self.cooldown = 0

    def can_fire(self) -> bool:
        """Check if weapon can fire."""
        return self.cooldown <= 0

    def fire(
        self,
        x: float,
        y: float,
        angle: float = 0.0,
        owner: str = "player"
    ) -> List[Projectile]:
        """
        Fire the weapon.

        Args:
            x: Spawn X position
            y: Spawn Y position
            angle: Fire angle in degrees (0 = right, 90 = up)
            owner: Who fired ("player" or "enemy")

        Returns:
            List of created projectiles
        """
        if not self.can_fire():
            return []

        self.cooldown = self.fire_rate
        return self._create_projectiles(x, y, angle, owner)

    def _create_projectiles(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Projectile]:
        """Create projectiles (override in subclasses)."""
        raise NotImplementedError


class SingleWeapon(Weapon):
    """Single shot weapon."""

    def _create_projectiles(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Projectile]:
        """Create single projectile."""
        angle_rad = math.radians(angle)
        vx = math.cos(angle_rad) * self.projectile_speed
        vy = -math.sin(angle_rad) * self.projectile_speed

        return [Projectile(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=self.damage,
            size=4.0,
            color=self.color,
            owner=owner
        )]


class DoubleWeapon(Weapon):
    """Dual parallel shots."""

    def __init__(self, spread: float = 10.0, **kwargs):
        """
        Initialize double weapon.

        Args:
            spread: Vertical spread between shots
        """
        super().__init__(**kwargs)
        self.spread = spread

    def _create_projectiles(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Projectile]:
        """Create two parallel projectiles."""
        angle_rad = math.radians(angle)
        vx = math.cos(angle_rad) * self.projectile_speed
        vy = -math.sin(angle_rad) * self.projectile_speed

        # Perpendicular offset
        offset_x = -math.sin(angle_rad) * self.spread
        offset_y = -math.cos(angle_rad) * self.spread

        return [
            Projectile(
                x=x + offset_x,
                y=y + offset_y,
                vx=vx,
                vy=vy,
                damage=self.damage,
                size=4.0,
                color=self.color,
                owner=owner
            ),
            Projectile(
                x=x - offset_x,
                y=y - offset_y,
                vx=vx,
                vy=vy,
                damage=self.damage,
                size=4.0,
                color=self.color,
                owner=owner
            )
        ]


class TripleWeapon(Weapon):
    """Three shots in spread pattern."""

    def __init__(self, spread_angle: float = 15.0, **kwargs):
        """
        Initialize triple weapon.

        Args:
            spread_angle: Angle spread between shots
        """
        super().__init__(**kwargs)
        self.spread_angle = spread_angle

    def _create_projectiles(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Projectile]:
        """Create three projectiles in spread."""
        projectiles = []

        for offset in [-self.spread_angle, 0, self.spread_angle]:
            angle_rad = math.radians(angle + offset)
            vx = math.cos(angle_rad) * self.projectile_speed
            vy = -math.sin(angle_rad) * self.projectile_speed

            projectiles.append(Projectile(
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                damage=self.damage,
                size=4.0,
                color=self.color,
                owner=owner
            ))

        return projectiles


class SpreadWeapon(Weapon):
    """Multiple shots in wide spread."""

    def __init__(
        self,
        shot_count: int = 5,
        spread_angle: float = 45.0,
        **kwargs
    ):
        """
        Initialize spread weapon.

        Args:
            shot_count: Number of projectiles
            spread_angle: Total spread angle
        """
        super().__init__(**kwargs)
        self.shot_count = shot_count
        self.spread_angle = spread_angle

    def _create_projectiles(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Projectile]:
        """Create spread of projectiles."""
        projectiles = []
        step = self.spread_angle / (self.shot_count - 1) if self.shot_count > 1 else 0
        start = angle - self.spread_angle / 2

        for i in range(self.shot_count):
            shot_angle = start + i * step
            angle_rad = math.radians(shot_angle)
            vx = math.cos(angle_rad) * self.projectile_speed
            vy = -math.sin(angle_rad) * self.projectile_speed

            projectiles.append(Projectile(
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                damage=self.damage,
                size=3.0,
                color=self.color,
                owner=owner
            ))

        return projectiles


class WeaponSystem:
    """Manages multiple weapons and projectiles."""

    def __init__(self):
        """Initialize weapon system."""
        self.weapons = {
            WeaponType.SINGLE: SingleWeapon(),
            WeaponType.DOUBLE: DoubleWeapon(),
            WeaponType.TRIPLE: TripleWeapon(),
            WeaponType.SPREAD: SpreadWeapon()
        }
        self.current_weapon = WeaponType.SINGLE
        self.projectiles: List[Projectile] = []

    def set_weapon(self, weapon_type: WeaponType):
        """Set active weapon."""
        if weapon_type in self.weapons:
            self.current_weapon = weapon_type

    def upgrade_weapon(self):
        """Upgrade to next weapon tier."""
        upgrades = [
            WeaponType.SINGLE,
            WeaponType.DOUBLE,
            WeaponType.TRIPLE,
            WeaponType.SPREAD
        ]
        current_idx = upgrades.index(self.current_weapon)
        if current_idx < len(upgrades) - 1:
            self.current_weapon = upgrades[current_idx + 1]

    def fire(
        self,
        x: float,
        y: float,
        angle: float = 0.0,
        owner: str = "player"
    ):
        """Fire current weapon."""
        weapon = self.weapons[self.current_weapon]
        new_projectiles = weapon.fire(x, y, angle, owner)
        self.projectiles.extend(new_projectiles)

    def update(self, dt: float):
        """Update all weapons and projectiles."""
        # Update weapons
        for weapon in self.weapons.values():
            weapon.update(dt)

        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile.update(dt)
            if not projectile.is_alive():
                self.projectiles.remove(projectile)

    def remove_projectile(self, projectile: Projectile):
        """Remove a projectile."""
        if projectile in self.projectiles:
            self.projectiles.remove(projectile)

    def get_projectiles_by_owner(self, owner: str) -> List[Projectile]:
        """Get all projectiles from a specific owner."""
        return [p for p in self.projectiles if p.owner == owner]

    def clear(self):
        """Clear all projectiles."""
        self.projectiles.clear()
