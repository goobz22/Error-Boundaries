"""
Cosmic Siege Game Utilities
Sprite management, enemy waves, bullet patterns, and scrolling background for space shooter
"""

import pygame
import random
import math
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum


class EnemyType(Enum):
    """Types of alien enemies"""
    SCOUT = 1      # Fast, low health, basic pattern
    FIGHTER = 2    # Medium speed, medium health, shoots back
    BOMBER = 3     # Slow, high health, spiral pattern
    BOSS = 4       # Very slow, very high health, complex patterns


@dataclass
class Bullet:
    """Bullet projectile"""
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    color: Tuple[int, int, int]
    size: int
    is_player: bool  # True if fired by player, False if enemy


@dataclass
class Enemy:
    """Enemy alien ship"""
    x: float
    y: float
    enemy_type: EnemyType
    health: int
    max_health: int
    speed: float
    pattern: str  # Movement pattern: "straight", "sine", "zigzag"
    time: float  # Time alive for pattern calculations
    shoot_cooldown: float
    shoot_timer: float
    color: Tuple[int, int, int]
    size: int
    points: int  # Score value


@dataclass
class PowerUp:
    """Power-up collectible"""
    x: float
    y: float
    type: str  # "shield", "multi_shot", "rapid_fire"
    color: Tuple[int, int, int]
    size: int
    vy: float = 100  # Fall speed


class WaveManager:
    """Manages enemy waves and spawning"""

    def __init__(self):
        self.wave_number = 1
        self.enemies_spawned = 0
        self.enemies_in_wave = 5
        self.spawn_timer = 0.0
        self.spawn_interval = 1.5  # Seconds between spawns
        self.wave_complete = False

    def update(self, dt: float):
        """Update wave spawning"""
        self.spawn_timer += dt

    def should_spawn(self) -> bool:
        """Check if we should spawn an enemy"""
        if self.enemies_spawned >= self.enemies_in_wave:
            return False

        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            return True

        return False

    def spawn_enemy(self, screen_width: int) -> Enemy:
        """Spawn an enemy based on current wave"""
        self.enemies_spawned += 1

        # Determine enemy type based on wave
        if self.wave_number >= 10:
            # Boss wave every 10 waves
            enemy_type = EnemyType.BOSS
        elif self.wave_number >= 5:
            # Mix of all types
            enemy_type = random.choice([EnemyType.SCOUT, EnemyType.FIGHTER, EnemyType.BOMBER])
        elif self.wave_number >= 3:
            # Add fighters
            enemy_type = random.choice([EnemyType.SCOUT, EnemyType.FIGHTER])
        else:
            # Early waves: scouts only
            enemy_type = EnemyType.SCOUT

        # Set stats based on type
        if enemy_type == EnemyType.SCOUT:
            health = 1 + (self.wave_number // 2)  # Scale with wave
            speed = 150 + (self.wave_number * 10)
            pattern = random.choice(["straight", "sine"])
            color = (0, 255, 100)
            size = 20
            points = 10
            shoot_cooldown = 3.0
        elif enemy_type == EnemyType.FIGHTER:
            health = 3 + self.wave_number
            speed = 100 + (self.wave_number * 5)
            pattern = random.choice(["straight", "zigzag"])
            color = (255, 100, 100)
            size = 25
            points = 25
            shoot_cooldown = 2.0
        elif enemy_type == EnemyType.BOMBER:
            health = 5 + (self.wave_number * 2)
            speed = 60 + (self.wave_number * 3)
            pattern = "sine"
            color = (150, 100, 255)
            size = 30
            points = 50
            shoot_cooldown = 1.5
        else:  # BOSS
            health = 50 + (self.wave_number * 5)
            speed = 40
            pattern = "sine"
            color = (255, 0, 0)
            size = 50
            points = 500
            shoot_cooldown = 0.8

        # Random x position at top of screen
        x = random.randint(size, screen_width - size)
        y = -size

        return Enemy(
            x=x,
            y=y,
            enemy_type=enemy_type,
            health=health,
            max_health=health,
            speed=speed,
            pattern=pattern,
            time=0.0,
            shoot_cooldown=shoot_cooldown,
            shoot_timer=shoot_cooldown,  # Start ready to shoot
            color=color,
            size=size,
            points=points
        )

    def is_wave_complete(self, active_enemies: int) -> bool:
        """Check if current wave is complete"""
        return self.enemies_spawned >= self.enemies_in_wave and active_enemies == 0

    def next_wave(self):
        """Progress to next wave"""
        self.wave_number += 1
        self.enemies_in_wave = 5 + (self.wave_number * 2)  # More enemies each wave
        self.enemies_spawned = 0
        self.spawn_timer = 0.0
        self.spawn_interval = max(0.5, 1.5 - (self.wave_number * 0.1))  # Faster spawns


class BulletPattern:
    """Bullet pattern generators"""

    @staticmethod
    def player_single(x: float, y: float) -> List[Bullet]:
        """Single upward bullet"""
        return [Bullet(
            x=x,
            y=y,
            vx=0,
            vy=-600,
            damage=1,
            color=(255, 255, 0),
            size=4,
            is_player=True
        )]

    @staticmethod
    def player_multi(x: float, y: float) -> List[Bullet]:
        """Three-way spread"""
        return [
            Bullet(x=x-10, y=y, vx=-100, vy=-600, damage=1, color=(255, 255, 0), size=4, is_player=True),
            Bullet(x=x, y=y, vx=0, vy=-600, damage=1, color=(255, 255, 0), size=4, is_player=True),
            Bullet(x=x+10, y=y, vx=100, vy=-600, damage=1, color=(255, 255, 0), size=4, is_player=True),
        ]

    @staticmethod
    def enemy_single(x: float, y: float, target_x: float, target_y: float) -> List[Bullet]:
        """Single bullet toward target"""
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist == 0:
            dist = 1
        speed = 300
        vx = (dx / dist) * speed
        vy = (dy / dist) * speed

        return [Bullet(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=1,
            color=(255, 100, 100),
            size=5,
            is_player=False
        )]

    @staticmethod
    def enemy_spread(x: float, y: float) -> List[Bullet]:
        """Downward spread pattern"""
        bullets = []
        angles = [-30, -15, 0, 15, 30]  # degrees
        speed = 250

        for angle_deg in angles:
            angle_rad = math.radians(90 + angle_deg)  # 90 = straight down
            vx = math.cos(angle_rad) * speed
            vy = math.sin(angle_rad) * speed

            bullets.append(Bullet(
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                damage=1,
                color=(255, 0, 255),
                size=5,
                is_player=False
            ))

        return bullets

    @staticmethod
    def enemy_circle(x: float, y: float, num_bullets: int = 8) -> List[Bullet]:
        """Circular bullet pattern"""
        bullets = []
        speed = 200

        for i in range(num_bullets):
            angle_rad = (2 * math.pi * i) / num_bullets
            vx = math.cos(angle_rad) * speed
            vy = math.sin(angle_rad) * speed

            bullets.append(Bullet(
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                damage=1,
                color=(100, 255, 255),
                size=5,
                is_player=False
            ))

        return bullets


class ScrollingBackground:
    """Parallax scrolling starfield background"""

    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Create multiple star layers for parallax
        self.star_layers = []

        # Layer 1: Far stars (slow)
        self.star_layers.append({
            'stars': [(random.randint(0, screen_width), random.randint(0, screen_height),
                      random.randint(1, 2)) for _ in range(50)],
            'speed': 30,
            'color': (100, 100, 150)
        })

        # Layer 2: Mid stars (medium)
        self.star_layers.append({
            'stars': [(random.randint(0, screen_width), random.randint(0, screen_height),
                      random.randint(2, 3)) for _ in range(30)],
            'speed': 60,
            'color': (150, 150, 200)
        })

        # Layer 3: Near stars (fast)
        self.star_layers.append({
            'stars': [(random.randint(0, screen_width), random.randint(0, screen_height),
                      random.randint(2, 4)) for _ in range(20)],
            'speed': 120,
            'color': (200, 200, 255)
        })

    def update(self, dt: float):
        """Update star positions"""
        for layer in self.star_layers:
            new_stars = []
            for x, y, size in layer['stars']:
                # Move star down
                y += layer['speed'] * dt

                # Wrap around when star goes off bottom
                if y > self.screen_height:
                    y = -size
                    x = random.randint(0, self.screen_width)

                new_stars.append((x, y, size))

            layer['stars'] = new_stars

    def render(self, screen: pygame.Surface):
        """Draw the starfield"""
        for layer in self.star_layers:
            for x, y, size in layer['stars']:
                pygame.draw.circle(screen, layer['color'], (int(x), int(y)), size)


def create_player_sprite(size: int = 30) -> pygame.Surface:
    """Create player ship sprite"""
    sprite = pygame.Surface((size, size), pygame.SRCALPHA)

    # Draw spaceship (triangle pointing up)
    points = [
        (size // 2, 0),           # Top point
        (0, size),                # Bottom left
        (size // 2, size * 0.8),  # Bottom center (indent)
        (size, size)              # Bottom right
    ]

    # Ship body
    pygame.draw.polygon(sprite, (100, 200, 255), points)
    # Ship outline
    pygame.draw.polygon(sprite, (255, 255, 255), points, 2)

    # Engine glow
    pygame.draw.circle(sprite, (255, 100, 100), (size // 2, int(size * 0.9)), 4)

    return sprite


def create_enemy_sprite(enemy_type: EnemyType, size: int) -> pygame.Surface:
    """Create enemy sprite based on type"""
    sprite = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2

    if enemy_type == EnemyType.SCOUT:
        # Small triangular scout
        points = [
            (center, size),        # Bottom point
            (0, 0),               # Top left
            (size, 0)             # Top right
        ]
        pygame.draw.polygon(sprite, (0, 255, 100), points)
        pygame.draw.polygon(sprite, (0, 200, 80), points, 2)

    elif enemy_type == EnemyType.FIGHTER:
        # Diamond shape fighter
        points = [
            (center, 0),           # Top
            (size, center),        # Right
            (center, size),        # Bottom
            (0, center)            # Left
        ]
        pygame.draw.polygon(sprite, (255, 100, 100), points)
        pygame.draw.polygon(sprite, (200, 80, 80), points, 2)

    elif enemy_type == EnemyType.BOMBER:
        # Hexagonal bomber
        points = []
        for i in range(6):
            angle = math.radians(60 * i)
            x = center + (size // 2 - 2) * math.cos(angle)
            y = center + (size // 2 - 2) * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(sprite, (150, 100, 255), points)
        pygame.draw.polygon(sprite, (120, 80, 200), points, 2)

    else:  # BOSS
        # Large octagonal boss
        points = []
        for i in range(8):
            angle = math.radians(45 * i)
            x = center + (size // 2 - 2) * math.cos(angle)
            y = center + (size // 2 - 2) * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(sprite, (255, 0, 0), points)
        pygame.draw.polygon(sprite, (200, 0, 0), points, 3)
        # Add center decoration
        pygame.draw.circle(sprite, (255, 255, 0), (center, center), size // 4)

    return sprite


def create_powerup_sprite(powerup_type: str, size: int = 20) -> pygame.Surface:
    """Create power-up sprite"""
    sprite = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2

    if powerup_type == "shield":
        # Shield icon - hexagon
        points = []
        for i in range(6):
            angle = math.radians(60 * i)
            x = center + (size // 2 - 2) * math.cos(angle)
            y = center + (size // 2 - 2) * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(sprite, (100, 200, 255), points)
        pygame.draw.polygon(sprite, (200, 255, 255), points, 2)

    elif powerup_type == "multi_shot":
        # Multi-shot icon - three arrows
        for offset in [-6, 0, 6]:
            points = [
                (center + offset, size - 4),
                (center + offset - 3, size),
                (center + offset + 3, size)
            ]
            pygame.draw.polygon(sprite, (255, 255, 100), points)
            pygame.draw.line(sprite, (255, 255, 100),
                           (center + offset, 4), (center + offset, size - 4), 2)

    elif powerup_type == "rapid_fire":
        # Rapid fire icon - lightning bolt
        points = [
            (center + 4, 2),
            (center - 2, center),
            (center + 2, center),
            (center - 4, size - 2)
        ]
        pygame.draw.lines(sprite, (255, 200, 50), False, points, 3)

    return sprite


def check_collision_rect(x1: float, y1: float, w1: int, h1: int,
                         x2: float, y2: float, w2: int, h2: int) -> bool:
    """Check AABB collision between two rectangles"""
    return (x1 < x2 + w2 and
            x1 + w1 > x2 and
            y1 < y2 + h2 and
            y1 + h1 > y2)


def check_collision_circle(x1: float, y1: float, r1: int,
                           x2: float, y2: float, r2: int) -> bool:
    """Check circular collision"""
    dx = x2 - x1
    dy = y2 - y1
    distance_sq = dx * dx + dy * dy
    radius_sum = r1 + r2
    return distance_sq < radius_sum * radius_sum
