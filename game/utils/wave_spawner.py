"""
Wave spawning utilities for Void Defenders game.
Manages enemy waves, spawning patterns, and difficulty progression.
"""

import random
import math
from typing import List, Tuple, Callable, Optional
from dataclasses import dataclass


@dataclass
class EnemySpawn:
    """Represents a single enemy spawn."""
    x: float
    y: float
    vx: float
    vy: float
    enemy_type: str
    health: int


class WaveSpawner:
    """Manages enemy wave spawning."""

    def __init__(
        self,
        center_x: float,
        center_y: float,
        spawn_distance: float = 500.0
    ):
        """
        Initialize wave spawner.

        Args:
            center_x: Center X coordinate (planet position)
            center_y: Center Y coordinate (planet position)
            spawn_distance: Distance from center to spawn enemies
        """
        self.center_x = center_x
        self.center_y = center_y
        self.spawn_distance = spawn_distance

        self.current_wave = 0
        self.wave_active = False
        self.enemies_in_wave = 0
        self.enemies_spawned = 0
        self.spawn_timer = 0.0
        self.spawn_interval = 1.0  # Seconds between spawns

        # Wave configuration
        self.base_enemies_per_wave = 5
        self.enemy_increase_per_wave = 2
        self.base_enemy_speed = 100.0
        self.speed_increase_per_wave = 10.0

        # Pending spawns
        self.spawn_queue: List[EnemySpawn] = []

    def start_wave(self, wave_number: Optional[int] = None) -> None:
        """
        Start a new wave.

        Args:
            wave_number: Specific wave number, or None to continue from current
        """
        if wave_number is not None:
            self.current_wave = wave_number
        else:
            self.current_wave += 1

        self.wave_active = True
        self.enemies_in_wave = self.base_enemies_per_wave + \
            (self.current_wave - 1) * self.enemy_increase_per_wave
        self.enemies_spawned = 0
        self.spawn_timer = 0.0
        self.spawn_queue.clear()

    def update(self, dt: float) -> List[EnemySpawn]:
        """
        Update spawner and return new spawns.

        Args:
            dt: Delta time in seconds

        Returns:
            List of new enemy spawns
        """
        spawns = []

        if not self.wave_active:
            return spawns

        # Update spawn timer
        self.spawn_timer += dt

        # Spawn enemies at intervals
        while self.spawn_timer >= self.spawn_interval and \
              self.enemies_spawned < self.enemies_in_wave:

            spawn = self._create_enemy_spawn()
            spawns.append(spawn)

            self.enemies_spawned += 1
            self.spawn_timer -= self.spawn_interval

        # Check if wave is complete
        if self.enemies_spawned >= self.enemies_in_wave:
            self.wave_active = False

        return spawns

    def _create_enemy_spawn(self) -> EnemySpawn:
        """
        Create a single enemy spawn.

        Returns:
            EnemySpawn instance
        """
        # Random angle around circle
        angle = random.uniform(0, 2 * math.pi)

        # Spawn position at distance from center
        spawn_x = self.center_x + math.cos(angle) * self.spawn_distance
        spawn_y = self.center_y + math.sin(angle) * self.spawn_distance

        # Velocity towards center with wave speed
        speed = self.base_enemy_speed + \
            (self.current_wave - 1) * self.speed_increase_per_wave

        # Direction vector (from spawn to center)
        dx = self.center_x - spawn_x
        dy = self.center_y - spawn_y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 0:
            vx = (dx / distance) * speed
            vy = (dy / distance) * speed
        else:
            vx = 0
            vy = 0

        # Add some random variation
        vx += random.uniform(-20, 20)
        vy += random.uniform(-20, 20)

        # Determine enemy type based on wave
        enemy_type = self._get_enemy_type()
        health = self._get_enemy_health(enemy_type)

        return EnemySpawn(
            x=spawn_x,
            y=spawn_y,
            vx=vx,
            vy=vy,
            enemy_type=enemy_type,
            health=health
        )

    def _get_enemy_type(self) -> str:
        """
        Determine enemy type for current wave.

        Returns:
            Enemy type string
        """
        # Simple progression: basic -> fast -> tank
        if self.current_wave < 3:
            return "basic"
        elif self.current_wave < 6:
            # Mix of basic and fast
            return random.choice(["basic", "basic", "fast"])
        else:
            # All types
            return random.choice(["basic", "fast", "tank"])

    def _get_enemy_health(self, enemy_type: str) -> int:
        """
        Get enemy health based on type.

        Args:
            enemy_type: Enemy type

        Returns:
            Health value
        """
        base_health = {
            "basic": 1,
            "fast": 1,
            "tank": 3
        }

        # Scale health with wave number
        health = base_health.get(enemy_type, 1)
        health += (self.current_wave - 1) // 3  # +1 health every 3 waves

        return health

    def is_wave_complete(self) -> bool:
        """Check if current wave is complete."""
        return not self.wave_active

    def get_wave_number(self) -> int:
        """Get current wave number."""
        return self.current_wave

    def spawn_circle_pattern(self, count: int, speed: float) -> List[EnemySpawn]:
        """
        Spawn enemies in a circle pattern.

        Args:
            count: Number of enemies
            speed: Enemy speed

        Returns:
            List of enemy spawns
        """
        spawns = []
        angle_step = (2 * math.pi) / count

        for i in range(count):
            angle = i * angle_step

            # Spawn position
            spawn_x = self.center_x + math.cos(angle) * self.spawn_distance
            spawn_y = self.center_y + math.sin(angle) * self.spawn_distance

            # Velocity towards center
            dx = self.center_x - spawn_x
            dy = self.center_y - spawn_y
            distance = math.sqrt(dx * dx + dy * dy)

            vx = (dx / distance) * speed if distance > 0 else 0
            vy = (dy / distance) * speed if distance > 0 else 0

            spawns.append(EnemySpawn(
                x=spawn_x,
                y=spawn_y,
                vx=vx,
                vy=vy,
                enemy_type="basic",
                health=1
            ))

        return spawns
