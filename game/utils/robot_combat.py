"""
Robot combat utilities for Robot Rumble game.
Provides robot weapons, arena hazards, and power cores.
"""

import math
import random
from typing import List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class WeaponType(Enum):
    """Types of robot weapons."""
    LASER = "laser"
    MISSILE = "missile"
    MELEE = "melee"
    PLASMA = "plasma"


@dataclass
class Projectile:
    """A weapon projectile."""
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    size: float
    color: Tuple[int, int, int]
    lifetime: float = 3.0
    age: float = 0.0
    owner_id: int = 0  # 0 = player, >0 = AI robot
    weapon_type: WeaponType = WeaponType.LASER

    def update(self, dt: float):
        """Update projectile position."""
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def is_alive(self) -> bool:
        """Check if projectile is still alive."""
        return self.age < self.lifetime


class RobotWeapon:
    """Base class for robot weapons."""

    def __init__(
        self,
        weapon_type: WeaponType,
        fire_rate: float,
        damage: int,
        projectile_speed: float,
        color: Tuple[int, int, int]
    ):
        """Initialize weapon."""
        self.weapon_type = weapon_type
        self.fire_rate = fire_rate
        self.damage = damage
        self.projectile_speed = projectile_speed
        self.color = color
        self.cooldown = 0.0

    def update(self, dt: float):
        """Update weapon cooldown."""
        if self.cooldown > 0:
            self.cooldown -= dt

    def can_fire(self) -> bool:
        """Check if weapon can fire."""
        return self.cooldown <= 0

    def fire(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        owner_id: int
    ) -> List[Projectile]:
        """Fire weapon at target."""
        if not self.can_fire():
            return []

        self.cooldown = self.fire_rate
        return self._create_projectiles(x, y, target_x, target_y, owner_id)

    def _create_projectiles(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        owner_id: int
    ) -> List[Projectile]:
        """Create projectiles (override in subclasses)."""
        raise NotImplementedError


class LaserWeapon(RobotWeapon):
    """Fast, low damage laser weapon."""

    def __init__(self):
        super().__init__(
            weapon_type=WeaponType.LASER,
            fire_rate=0.15,
            damage=10,
            projectile_speed=800.0,
            color=(0, 255, 255)  # Cyan
        )

    def _create_projectiles(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        owner_id: int
    ) -> List[Projectile]:
        """Create laser projectile."""
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            vx = (dx / dist) * self.projectile_speed
            vy = (dy / dist) * self.projectile_speed
        else:
            vx = self.projectile_speed
            vy = 0

        return [Projectile(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=self.damage,
            size=3.0,
            color=self.color,
            owner_id=owner_id,
            weapon_type=self.weapon_type
        )]


class MissileWeapon(RobotWeapon):
    """Slow, high damage missile weapon."""

    def __init__(self):
        super().__init__(
            weapon_type=WeaponType.MISSILE,
            fire_rate=1.0,
            damage=40,
            projectile_speed=300.0,
            color=(255, 100, 0)  # Orange
        )

    def _create_projectiles(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        owner_id: int
    ) -> List[Projectile]:
        """Create missile projectile."""
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            vx = (dx / dist) * self.projectile_speed
            vy = (dy / dist) * self.projectile_speed
        else:
            vx = self.projectile_speed
            vy = 0

        return [Projectile(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=self.damage,
            size=6.0,
            color=self.color,
            lifetime=4.0,
            owner_id=owner_id,
            weapon_type=self.weapon_type
        )]


class PlasmaWeapon(RobotWeapon):
    """Medium damage, area effect plasma weapon."""

    def __init__(self):
        super().__init__(
            weapon_type=WeaponType.PLASMA,
            fire_rate=0.5,
            damage=25,
            projectile_speed=500.0,
            color=(0, 255, 0)  # Green
        )

    def _create_projectiles(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        owner_id: int
    ) -> List[Projectile]:
        """Create plasma projectile."""
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            vx = (dx / dist) * self.projectile_speed
            vy = (dy / dist) * self.projectile_speed
        else:
            vx = self.projectile_speed
            vy = 0

        return [Projectile(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=self.damage,
            size=8.0,
            color=self.color,
            lifetime=2.5,
            owner_id=owner_id,
            weapon_type=self.weapon_type
        )]


@dataclass
class ArenaHazard:
    """Arena hazard (electrified wall, pit, etc.)."""
    x: float
    y: float
    width: float
    height: float
    damage: int
    type: str  # "electric_wall", "pit", "laser_grid"
    active: bool = True
    timer: float = 0.0

    def update(self, dt: float):
        """Update hazard state."""
        self.timer += dt


@dataclass
class PowerCore:
    """Collectible power core for energy restoration."""
    x: float
    y: float
    size: float
    energy_restore: int
    collected: bool = False
    pulse_timer: float = 0.0

    def update(self, dt: float):
        """Update power core animation."""
        self.pulse_timer += dt * 3.0


class Robot:
    """Robot entity with health, energy, and weapons."""

    def __init__(
        self,
        x: float,
        y: float,
        color: Tuple[int, int, int],
        is_player: bool = False,
        robot_id: int = 0
    ):
        """Initialize robot."""
        self.x = x
        self.y = y
        self.color = color
        self.is_player = is_player
        self.robot_id = robot_id

        # Stats
        self.max_health = 100
        self.health = 100
        self.max_energy = 100
        self.energy = 100
        self.speed = 200.0

        # Weapons
        self.weapons = [
            LaserWeapon(),
            MissileWeapon(),
            PlasmaWeapon()
        ]
        self.current_weapon = 0
        self.melee_cooldown = 0.0
        self.melee_damage = 30
        self.melee_range = 60.0

        # Movement
        self.vx = 0.0
        self.vy = 0.0
        self.size = 40.0

        # AI state
        self.ai_target: Optional[Tuple[float, float]] = None
        self.ai_timer = 0.0

        # Visual
        self.rotation = 0.0
        self.damaged_flash = 0.0

    def update(self, dt: float):
        """Update robot state."""
        # Update weapons
        for weapon in self.weapons:
            weapon.update(dt)

        # Update melee cooldown
        if self.melee_cooldown > 0:
            self.melee_cooldown -= dt

        # Update damaged flash
        if self.damaged_flash > 0:
            self.damaged_flash -= dt

        # Regenerate energy slowly
        if self.energy < self.max_energy:
            self.energy = min(self.max_energy, self.energy + 10 * dt)

    def move(self, dx: float, dy: float, dt: float):
        """Move robot."""
        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt

    def fire_weapon(self, target_x: float, target_y: float) -> List[Projectile]:
        """Fire current weapon."""
        weapon = self.weapons[self.current_weapon]

        # Check energy
        energy_cost = 5 if weapon.weapon_type == WeaponType.LASER else 15
        if self.energy < energy_cost:
            return []

        projectiles = weapon.fire(self.x, self.y, target_x, target_y, self.robot_id)
        if projectiles:
            self.energy -= energy_cost

        return projectiles

    def melee_attack(self) -> bool:
        """Attempt melee attack."""
        if self.melee_cooldown <= 0:
            self.melee_cooldown = 0.8
            return True
        return False

    def cycle_weapon(self, direction: int = 1):
        """Cycle to next/previous weapon."""
        self.current_weapon = (self.current_weapon + direction) % len(self.weapons)

    def take_damage(self, damage: int):
        """Take damage."""
        self.health = max(0, self.health - damage)
        self.damaged_flash = 0.2

    def restore_energy(self, amount: int):
        """Restore energy."""
        self.energy = min(self.max_energy, self.energy + amount)

    def is_alive(self) -> bool:
        """Check if robot is alive."""
        return self.health > 0

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get robot bounding box."""
        half_size = self.size / 2
        return (
            self.x - half_size,
            self.y - half_size,
            self.size,
            self.size
        )


def check_collision(
    x1: float, y1: float, size1: float,
    x2: float, y2: float, size2: float
) -> bool:
    """Check circular collision between two objects."""
    dx = x2 - x1
    dy = y2 - y1
    dist_sq = dx * dx + dy * dy
    radius_sum = (size1 + size2) / 2
    return dist_sq < radius_sum * radius_sum


def check_rect_collision(
    x1: float, y1: float, w1: float, h1: float,
    x2: float, y2: float, w2: float, h2: float
) -> bool:
    """Check rectangular collision."""
    return (x1 < x2 + w2 and
            x1 + w1 > x2 and
            y1 < y2 + h2 and
            y1 + h1 > y2)


def create_arena_hazards(arena_width: int, arena_height: int) -> List[ArenaHazard]:
    """Create arena hazards."""
    hazards = []

    # Electrified walls around perimeter
    wall_thickness = 10
    hazards.extend([
        # Top wall
        ArenaHazard(0, 0, arena_width, wall_thickness, 20, "electric_wall"),
        # Bottom wall
        ArenaHazard(0, arena_height - wall_thickness, arena_width, wall_thickness, 20, "electric_wall"),
        # Left wall
        ArenaHazard(0, 0, wall_thickness, arena_height, 20, "electric_wall"),
        # Right wall
        ArenaHazard(arena_width - wall_thickness, 0, wall_thickness, arena_height, 20, "electric_wall")
    ])

    # Central hazards
    center_x = arena_width // 2
    center_y = arena_height // 2

    # Corner pits
    pit_size = 80
    corners = [
        (100, 100),
        (arena_width - 100, 100),
        (100, arena_height - 100),
        (arena_width - 100, arena_height - 100)
    ]

    for cx, cy in corners:
        hazards.append(ArenaHazard(cx - pit_size//2, cy - pit_size//2, pit_size, pit_size, 15, "pit"))

    return hazards


def spawn_power_cores(arena_width: int, arena_height: int, count: int) -> List[PowerCore]:
    """Spawn power cores in arena."""
    cores = []

    for _ in range(count):
        x = random.randint(150, arena_width - 150)
        y = random.randint(150, arena_height - 150)
        cores.append(PowerCore(x, y, 20.0, 50))

    return cores
