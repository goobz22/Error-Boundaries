"""
Twin-stick shooter utilities for Neon Bullet Storm
Provides bullet patterns, enemy spawning, and controls
"""

import math
import random
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class Bullet:
    """A bullet in the game"""
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    size: float
    color: Tuple[int, int, int]
    is_player: bool
    lifetime: float = 5.0
    age: float = 0.0


@dataclass
class Enemy:
    """An enemy entity"""
    x: float
    y: float
    vx: float
    vy: float
    health: int
    max_health: int
    size: float
    color: Tuple[int, int, int]
    speed: float
    shoot_timer: float = 0.0
    shoot_cooldown: float = 2.0
    enemy_type: str = "basic"
    points: int = 10


@dataclass
class PowerUp:
    """A power-up collectible"""
    x: float
    y: float
    type: str  # "rapid_fire", "shield", "triple_shot"
    size: float = 20
    lifetime: float = 10.0
    age: float = 0.0
    color: Tuple[int, int, int] = (255, 255, 100)


class BulletPatterns:
    """Collection of bullet hell patterns"""

    @staticmethod
    def single_shot(x: float, y: float, angle: float, speed: float = 400,
                   color: Tuple[int, int, int] = (0, 255, 255),
                   is_player: bool = True) -> List[Bullet]:
        """Fire a single bullet in a direction"""
        rad = math.radians(angle)
        return [Bullet(
            x=x,
            y=y,
            vx=math.cos(rad) * speed,
            vy=math.sin(rad) * speed,
            damage=1,
            size=6,
            color=color,
            is_player=is_player
        )]

    @staticmethod
    def triple_shot(x: float, y: float, angle: float, spread: float = 15,
                   speed: float = 400,
                   color: Tuple[int, int, int] = (0, 255, 255),
                   is_player: bool = True) -> List[Bullet]:
        """Fire three bullets in a spread pattern"""
        bullets = []
        for offset in [-spread, 0, spread]:
            rad = math.radians(angle + offset)
            bullets.append(Bullet(
                x=x,
                y=y,
                vx=math.cos(rad) * speed,
                vy=math.sin(rad) * speed,
                damage=1,
                size=5,
                color=color,
                is_player=is_player
            ))
        return bullets

    @staticmethod
    def circle_burst(x: float, y: float, count: int = 12, speed: float = 300,
                    color: Tuple[int, int, int] = (255, 100, 255),
                    is_player: bool = False) -> List[Bullet]:
        """Fire bullets in a circular pattern"""
        bullets = []
        angle_step = 360 / count
        for i in range(count):
            angle = angle_step * i
            rad = math.radians(angle)
            bullets.append(Bullet(
                x=x,
                y=y,
                vx=math.cos(rad) * speed,
                vy=math.sin(rad) * speed,
                damage=1,
                size=5,
                color=color,
                is_player=is_player
            ))
        return bullets

    @staticmethod
    def spiral_burst(x: float, y: float, count: int = 8, rotation: float = 0,
                    speed: float = 250,
                    color: Tuple[int, int, int] = (255, 50, 150),
                    is_player: bool = False) -> List[Bullet]:
        """Fire bullets in a rotating spiral pattern"""
        bullets = []
        angle_step = 360 / count
        for i in range(count):
            angle = angle_step * i + rotation
            rad = math.radians(angle)
            bullets.append(Bullet(
                x=x,
                y=y,
                vx=math.cos(rad) * speed,
                vy=math.sin(rad) * speed,
                damage=1,
                size=4,
                color=color,
                is_player=is_player
            ))
        return bullets

    @staticmethod
    def aimed_shot(x: float, y: float, target_x: float, target_y: float,
                  speed: float = 200,
                  color: Tuple[int, int, int] = (255, 150, 0),
                  is_player: bool = False) -> List[Bullet]:
        """Fire a bullet aimed at a target"""
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < 0.001:
            return []

        vx = (dx / dist) * speed
        vy = (dy / dist) * speed

        return [Bullet(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=1,
            size=6,
            color=color,
            is_player=is_player
        )]


class WaveSpawner:
    """Manages enemy wave spawning"""

    def __init__(self, arena_width: float, arena_height: float):
        self.arena_width = arena_width
        self.arena_height = arena_height
        self.wave = 1
        self.enemies_spawned = 0
        self.enemies_per_wave = 5
        self.spawn_timer = 0.0
        self.spawn_interval = 2.0
        self.wave_complete = False

    def update(self, dt: float, active_enemies: int):
        """Update spawn timer and wave state"""
        self.spawn_timer += dt

        # Check wave completion
        if self.enemies_spawned >= self.enemies_per_wave and active_enemies == 0:
            self.wave_complete = True

    def should_spawn(self) -> bool:
        """Check if it's time to spawn an enemy"""
        if self.wave_complete:
            return False

        if self.enemies_spawned >= self.enemies_per_wave:
            return False

        if self.spawn_timer >= self.spawn_interval:
            return True

        return False

    def spawn_enemy(self) -> Enemy:
        """Create and return a new enemy"""
        self.spawn_timer = 0.0
        self.enemies_spawned += 1

        # Choose spawn position (from edges)
        edge = random.choice(['top', 'bottom', 'left', 'right'])

        if edge == 'top':
            x = random.uniform(50, self.arena_width - 50)
            y = -30
        elif edge == 'bottom':
            x = random.uniform(50, self.arena_width - 50)
            y = self.arena_height + 30
        elif edge == 'left':
            x = -30
            y = random.uniform(50, self.arena_height - 50)
        else:  # right
            x = self.arena_width + 30
            y = random.uniform(50, self.arena_height - 50)

        # Determine enemy type based on wave
        if self.wave >= 5 and random.random() < 0.3:
            # Elite enemy
            return Enemy(
                x=x, y=y, vx=0, vy=0,
                health=5, max_health=5,
                size=40, speed=120,
                color=(255, 50, 255),
                shoot_cooldown=1.5,
                enemy_type="elite",
                points=50
            )
        elif self.wave >= 3 and random.random() < 0.4:
            # Fast enemy
            return Enemy(
                x=x, y=y, vx=0, vy=0,
                health=2, max_health=2,
                size=25, speed=200,
                color=(255, 150, 0),
                shoot_cooldown=3.0,
                enemy_type="fast",
                points=20
            )
        else:
            # Basic enemy
            return Enemy(
                x=x, y=y, vx=0, vy=0,
                health=3, max_health=3,
                size=30, speed=100,
                color=(255, 50, 50),
                shoot_cooldown=2.5,
                enemy_type="basic",
                points=10
            )

    def next_wave(self):
        """Advance to the next wave"""
        self.wave += 1
        self.enemies_spawned = 0
        self.wave_complete = False
        self.enemies_per_wave = 5 + (self.wave - 1) * 2
        self.spawn_interval = max(0.5, 2.0 - (self.wave - 1) * 0.1)


def check_circle_collision(x1: float, y1: float, r1: float,
                          x2: float, y2: float, r2: float) -> bool:
    """Check collision between two circles"""
    dx = x2 - x1
    dy = y2 - y1
    dist_sq = dx * dx + dy * dy
    radius_sum = r1 + r2
    return dist_sq < radius_sum * radius_sum


def normalize_vector(x: float, y: float) -> Tuple[float, float]:
    """Normalize a 2D vector"""
    length = math.sqrt(x * x + y * y)
    if length < 0.001:
        return 0.0, 0.0
    return x / length, y / length


def angle_to_target(x: float, y: float, target_x: float, target_y: float) -> float:
    """Calculate angle from position to target in degrees"""
    dx = target_x - x
    dy = target_y - y
    return math.degrees(math.atan2(dy, dx))


def move_towards(x: float, y: float, target_x: float, target_y: float,
                speed: float, dt: float) -> Tuple[float, float]:
    """Move a position towards a target at a given speed"""
    dx = target_x - x
    dy = target_y - y
    dist = math.sqrt(dx * dx + dy * dy)

    if dist < 0.001:
        return x, y

    # Normalize and scale by speed
    move_dist = speed * dt
    if move_dist >= dist:
        return target_x, target_y

    factor = move_dist / dist
    return x + dx * factor, y + dy * factor


def create_neon_glow(base_color: Tuple[int, int, int], intensity: float = 0.5) -> List[Tuple[Tuple[int, int, int], float]]:
    """Create neon glow effect layers (color, alpha pairs)"""
    r, g, b = base_color
    return [
        (base_color, 1.0),
        ((min(255, r + 50), min(255, g + 50), min(255, b + 50)), intensity * 0.7),
        ((min(255, r + 100), min(255, g + 100), min(255, b + 100)), intensity * 0.4),
    ]
