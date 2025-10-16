"""
Advanced laser weapon systems for Laser Guardian.
Includes continuous beams, spread shots, and special laser effects.
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import math


class LaserType(Enum):
    """Types of laser weapons."""
    BASIC = "basic"
    SPREAD = "spread"
    BEAM = "beam"
    PULSE = "pulse"
    WAVE = "wave"


@dataclass
class Laser:
    """A laser projectile."""
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    width: float
    height: float
    color: Tuple[int, int, int]
    glow_color: Tuple[int, int, int]
    lifetime: float = 3.0
    age: float = 0.0
    owner: str = "player"
    pierce_count: int = 0  # How many enemies it can pierce
    max_pierce: int = 0

    def update(self, dt: float):
        """Update laser position."""
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def is_alive(self) -> bool:
        """Check if laser is still alive."""
        return self.age < self.lifetime and self.pierce_count < self.max_pierce

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get laser bounding box."""
        return (self.x - self.width / 2, self.y - self.height / 2,
                self.width, self.height)


@dataclass
class LaserBeam:
    """Continuous laser beam."""
    x: float
    y: float
    angle: float  # Degrees
    length: float
    width: float
    damage_per_sec: int
    color: Tuple[int, int, int]
    glow_color: Tuple[int, int, int]
    lifetime: float = 1.0
    age: float = 0.0
    owner: str = "player"

    def update(self, dt: float):
        """Update beam."""
        self.age += dt

    def is_alive(self) -> bool:
        """Check if beam is active."""
        return self.age < self.lifetime

    def get_end_point(self) -> Tuple[float, float]:
        """Get beam endpoint."""
        angle_rad = math.radians(self.angle)
        end_x = self.x + self.length * math.cos(angle_rad)
        end_y = self.y - self.length * math.sin(angle_rad)
        return (end_x, end_y)

    def intersects_rect(self, rect_x: float, rect_y: float,
                       rect_w: float, rect_h: float) -> bool:
        """Check if beam intersects a rectangle."""
        # Simple line-rect intersection
        end_x, end_y = self.get_end_point()

        # Check if any rect corner is within beam radius
        corners = [
            (rect_x, rect_y),
            (rect_x + rect_w, rect_y),
            (rect_x + rect_w, rect_y + rect_h),
            (rect_x, rect_y + rect_h)
        ]

        for cx, cy in corners:
            dist = self._point_to_segment_distance(cx, cy, self.x, self.y, end_x, end_y)
            if dist < self.width / 2 + max(rect_w, rect_h) / 2:
                return True

        return False

    def _point_to_segment_distance(self, px: float, py: float,
                                   x1: float, y1: float,
                                   x2: float, y2: float) -> float:
        """Calculate distance from point to line segment."""
        dx = x2 - x1
        dy = y2 - y1

        if dx == 0 and dy == 0:
            return math.sqrt((px - x1) ** 2 + (py - y1) ** 2)

        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))

        proj_x = x1 + t * dx
        proj_y = y1 + t * dy

        return math.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)


class LaserWeapon:
    """Base laser weapon class."""

    def __init__(
        self,
        fire_rate: float = 0.15,
        laser_speed: float = 600.0,
        damage: int = 15,
        color: Tuple[int, int, int] = (0, 255, 255),
        glow_color: Tuple[int, int, int] = (100, 255, 255)
    ):
        """Initialize laser weapon."""
        self.fire_rate = fire_rate
        self.laser_speed = laser_speed
        self.damage = damage
        self.color = color
        self.glow_color = glow_color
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
        angle: float = 0.0,
        owner: str = "player"
    ) -> List[Laser]:
        """Fire the weapon."""
        if not self.can_fire():
            return []

        self.cooldown = self.fire_rate
        return self._create_lasers(x, y, angle, owner)

    def _create_lasers(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Laser]:
        """Create lasers (override in subclasses)."""
        raise NotImplementedError


class BasicLaser(LaserWeapon):
    """Basic single laser shot."""

    def _create_lasers(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Laser]:
        """Create single laser."""
        angle_rad = math.radians(angle)
        vx = math.cos(angle_rad) * self.laser_speed
        vy = -math.sin(angle_rad) * self.laser_speed

        return [Laser(
            x=x, y=y,
            vx=vx, vy=vy,
            damage=self.damage,
            width=15, height=4,
            color=self.color,
            glow_color=self.glow_color,
            owner=owner
        )]


class SpreadLaser(LaserWeapon):
    """Spread laser - fires 5 lasers in a spread pattern."""

    def __init__(self, spread_angle: float = 30.0, **kwargs):
        """Initialize spread laser."""
        super().__init__(**kwargs)
        self.spread_angle = spread_angle
        self.shot_count = 5

    def _create_lasers(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Laser]:
        """Create spread of lasers."""
        lasers = []
        step = self.spread_angle / (self.shot_count - 1)
        start = angle - self.spread_angle / 2

        for i in range(self.shot_count):
            shot_angle = start + i * step
            angle_rad = math.radians(shot_angle)
            vx = math.cos(angle_rad) * self.laser_speed
            vy = -math.sin(angle_rad) * self.laser_speed

            lasers.append(Laser(
                x=x, y=y,
                vx=vx, vy=vy,
                damage=self.damage,
                width=12, height=3,
                color=self.color,
                glow_color=self.glow_color,
                owner=owner
            ))

        return lasers


class PulseLaser(LaserWeapon):
    """Pulse laser - fires powerful piercing shots."""

    def __init__(self, pierce_count: int = 3, **kwargs):
        """Initialize pulse laser."""
        super().__init__(fire_rate=0.3, **kwargs)
        self.pierce_count = pierce_count

    def _create_lasers(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Laser]:
        """Create piercing pulse laser."""
        angle_rad = math.radians(angle)
        vx = math.cos(angle_rad) * self.laser_speed
        vy = -math.sin(angle_rad) * self.laser_speed

        return [Laser(
            x=x, y=y,
            vx=vx, vy=vy,
            damage=self.damage * 2,
            width=20, height=8,
            color=(255, 100, 255),
            glow_color=(255, 150, 255),
            owner=owner,
            max_pierce=self.pierce_count
        )]


class WaveLaser(LaserWeapon):
    """Wave laser - fires lasers that move in a wave pattern."""

    def __init__(self, **kwargs):
        """Initialize wave laser."""
        super().__init__(fire_rate=0.2, **kwargs)

    def _create_lasers(
        self,
        x: float,
        y: float,
        angle: float,
        owner: str
    ) -> List[Laser]:
        """Create wave laser."""
        lasers = []

        # Create 3 lasers with slight angle offsets
        for offset in [-10, 0, 10]:
            shot_angle = angle + offset
            angle_rad = math.radians(shot_angle)
            vx = math.cos(angle_rad) * self.laser_speed
            vy = -math.sin(angle_rad) * self.laser_speed

            lasers.append(Laser(
                x=x, y=y,
                vx=vx, vy=vy,
                damage=self.damage,
                width=10, height=5,
                color=(100, 255, 100),
                glow_color=(150, 255, 150),
                owner=owner
            ))

        return lasers


class LaserSystem:
    """Manages laser weapons and projectiles."""

    def __init__(self):
        """Initialize laser system."""
        self.weapons = {
            LaserType.BASIC: BasicLaser(),
            LaserType.SPREAD: SpreadLaser(),
            LaserType.BEAM: BasicLaser(color=(255, 50, 50),
                                      glow_color=(255, 100, 100)),
            LaserType.PULSE: PulseLaser(),
            LaserType.WAVE: WaveLaser()
        }
        self.current_weapon = LaserType.BASIC
        self.lasers: List[Laser] = []
        self.beams: List[LaserBeam] = []

    def set_weapon(self, weapon_type: LaserType):
        """Set active weapon."""
        if weapon_type in self.weapons:
            self.current_weapon = weapon_type

    def fire(
        self,
        x: float,
        y: float,
        angle: float = 0.0,
        owner: str = "player"
    ):
        """Fire current weapon."""
        weapon = self.weapons[self.current_weapon]
        new_lasers = weapon.fire(x, y, angle, owner)
        self.lasers.extend(new_lasers)

    def fire_beam(
        self,
        x: float,
        y: float,
        angle: float = 0.0,
        length: float = 400.0,
        duration: float = 1.0,
        owner: str = "player"
    ):
        """Fire a continuous laser beam."""
        beam = LaserBeam(
            x=x, y=y,
            angle=angle,
            length=length,
            width=10,
            damage_per_sec=50,
            color=(255, 50, 50),
            glow_color=(255, 150, 100),
            lifetime=duration,
            owner=owner
        )
        self.beams.append(beam)

    def update(self, dt: float):
        """Update all weapons and lasers."""
        # Update weapons
        for weapon in self.weapons.values():
            weapon.update(dt)

        # Update lasers
        for laser in self.lasers[:]:
            laser.update(dt)
            if not laser.is_alive():
                self.lasers.remove(laser)

        # Update beams
        for beam in self.beams[:]:
            beam.update(dt)
            if not beam.is_alive():
                self.beams.remove(beam)

    def remove_laser(self, laser: Laser):
        """Remove a laser."""
        if laser in self.lasers:
            self.lasers.remove(laser)

    def get_lasers_by_owner(self, owner: str) -> List[Laser]:
        """Get all lasers from a specific owner."""
        return [l for l in self.lasers if l.owner == owner]

    def get_beams_by_owner(self, owner: str) -> List[LaserBeam]:
        """Get all beams from a specific owner."""
        return [b for b in self.beams if b.owner == owner]

    def clear(self):
        """Clear all projectiles."""
        self.lasers.clear()
        self.beams.clear()
