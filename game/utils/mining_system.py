"""
Mining mechanics utility for asteroid-based games.
Handles asteroid generation, resource extraction, and mining laser mechanics.
"""

import math
import random
from typing import Tuple, List, Optional, Dict
from dataclasses import dataclass


@dataclass
class Resource:
    """A resource that can be extracted from asteroids."""
    name: str
    color: Tuple[int, int, int]
    value: int  # Sell value per unit
    rarity: float  # 0.0 to 1.0, lower = more common


# Common resource types
RESOURCES = {
    "iron": Resource("Iron", (150, 150, 150), 10, 0.6),
    "copper": Resource("Copper", (200, 120, 60), 15, 0.5),
    "silver": Resource("Silver", (220, 220, 230), 25, 0.3),
    "gold": Resource("Gold", (255, 215, 0), 50, 0.15),
    "platinum": Resource("Platinum", (200, 230, 255), 100, 0.08),
    "titanium": Resource("Titanium", (180, 200, 210), 75, 0.12),
}


class Asteroid:
    """An asteroid with resources that can be mined."""

    def __init__(self, x: float, y: float, size: float, resource_type: str = "iron"):
        """
        Initialize asteroid.

        Args:
            x: X position
            y: Y position
            size: Asteroid size/radius
            resource_type: Type of resource in this asteroid
        """
        self.x = x
        self.y = y
        self.size = size
        self.original_size = size
        self.resource_type = resource_type
        self.resource = RESOURCES.get(resource_type, RESOURCES["iron"])

        # Mining state
        self.resources_remaining = int(size * 2)  # Resources based on size
        self.is_depleted = False
        self.is_active = True

        # Physics (optional)
        self.vx = 0.0
        self.vy = 0.0
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-20, 20)

        # Visual variety
        self.vertices = self._generate_vertices()

    def _generate_vertices(self) -> List[Tuple[float, float]]:
        """Generate irregular asteroid shape."""
        vertices = []
        num_points = random.randint(8, 12)

        for i in range(num_points):
            angle = (i / num_points) * 2 * math.pi
            # Add some randomness to radius
            radius = self.size * random.uniform(0.7, 1.0)
            x = math.cos(angle) * radius
            y = math.sin(angle) * radius
            vertices.append((x, y))

        return vertices

    def update(self, dt: float) -> None:
        """Update asteroid position and rotation."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rotation += self.rotation_speed * dt

    def mine(self, mining_power: float, dt: float) -> int:
        """
        Mine the asteroid.

        Args:
            mining_power: Mining power per second
            dt: Delta time

        Returns:
            Amount of resources extracted
        """
        if self.is_depleted:
            return 0

        # Calculate resources extracted this frame
        extracted = int(mining_power * dt)
        extracted = min(extracted, self.resources_remaining)

        self.resources_remaining -= extracted

        # Update size based on remaining resources
        if self.original_size > 0:
            progress = self.resources_remaining / (self.original_size * 2)
            self.size = max(5, self.original_size * progress)

        # Check if depleted
        if self.resources_remaining <= 0:
            self.is_depleted = True
            self.is_active = False

        return extracted

    def contains_point(self, x: float, y: float) -> bool:
        """Check if a point is inside the asteroid."""
        dx = x - self.x
        dy = y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.size

    def get_distance_to(self, x: float, y: float) -> float:
        """Get distance from point to asteroid surface."""
        dx = x - self.x
        dy = y - self.y
        center_distance = math.sqrt(dx * dx + dy * dy)
        return max(0, center_distance - self.size)


class MiningLaser:
    """A mining laser that extracts resources from asteroids."""

    def __init__(self, x: float, y: float, target_x: float, target_y: float,
                 mining_power: float = 10.0, max_range: float = 200.0):
        """
        Initialize mining laser.

        Args:
            x: Start X position
            y: Start Y position
            target_x: Target X position
            target_y: Target Y position
            mining_power: Resources extracted per second
            max_range: Maximum laser range
        """
        self.start_x = x
        self.start_y = y
        self.target_x = target_x
        self.target_y = target_y
        self.mining_power = mining_power
        self.max_range = max_range
        self.is_active = True

        # Visual properties
        self.color = (100, 255, 100)
        self.width = 3
        self.pulse_timer = 0.0

        # Calculate actual end point based on range
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > max_range:
            # Clamp to max range
            ratio = max_range / distance
            self.end_x = x + dx * ratio
            self.end_y = y + dy * ratio
        else:
            self.end_x = target_x
            self.end_y = target_y

    def update(self, dt: float, start_x: float, start_y: float,
               target_x: float, target_y: float) -> None:
        """
        Update laser position.

        Args:
            dt: Delta time
            start_x: New start X position
            start_y: New start Y position
            target_x: New target X position
            target_y: New target Y position
        """
        self.start_x = start_x
        self.start_y = start_y
        self.target_x = target_x
        self.target_y = target_y

        # Calculate end point
        dx = target_x - start_x
        dy = target_y - start_y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > self.max_range:
            ratio = self.max_range / distance
            self.end_x = start_x + dx * ratio
            self.end_y = start_y + dy * ratio
        else:
            self.end_x = target_x
            self.end_y = target_y

        # Update pulse effect
        self.pulse_timer += dt * 10

    def get_color_with_pulse(self) -> Tuple[int, int, int]:
        """Get laser color with pulsing effect."""
        pulse = abs(math.sin(self.pulse_timer))
        r = int(self.color[0] + (255 - self.color[0]) * pulse * 0.3)
        g = int(self.color[1])
        b = int(self.color[2] + (255 - self.color[2]) * pulse * 0.3)
        return (r, g, b)


class AsteroidField:
    """Manages a field of asteroids."""

    def __init__(self, width: float, height: float, asteroid_count: int = 30):
        """
        Initialize asteroid field.

        Args:
            width: Field width
            height: Field height
            asteroid_count: Number of asteroids to generate
        """
        self.width = width
        self.height = height
        self.asteroids: List[Asteroid] = []

        self._generate_asteroids(asteroid_count)

    def _generate_asteroids(self, count: int) -> None:
        """Generate initial asteroids."""
        for _ in range(count):
            x = random.uniform(100, self.width - 100)
            y = random.uniform(100, self.height - 100)
            size = random.uniform(15, 40)

            # Select resource type based on rarity
            resource_type = self._select_resource_type()

            asteroid = Asteroid(x, y, size, resource_type)

            # Random velocity
            asteroid.vx = random.uniform(-20, 20)
            asteroid.vy = random.uniform(-20, 20)

            self.asteroids.append(asteroid)

    def _select_resource_type(self) -> str:
        """Select a resource type based on rarity."""
        roll = random.random()
        cumulative = 0.0

        # Sort by rarity (lower first)
        sorted_resources = sorted(RESOURCES.items(), key=lambda x: x[1].rarity)

        for name, resource in sorted_resources:
            cumulative += (1.0 - resource.rarity)
            if roll <= cumulative / 3.0:  # Normalize probabilities
                return name

        return "iron"  # Default

    def update(self, dt: float) -> None:
        """Update all asteroids."""
        for asteroid in self.asteroids[:]:
            asteroid.update(dt)

            # Wrap around screen edges
            if asteroid.x < -asteroid.size:
                asteroid.x = self.width + asteroid.size
            elif asteroid.x > self.width + asteroid.size:
                asteroid.x = -asteroid.size

            if asteroid.y < -asteroid.size:
                asteroid.y = self.height + asteroid.size
            elif asteroid.y > self.height + asteroid.size:
                asteroid.y = -asteroid.size

            # Remove depleted asteroids
            if asteroid.is_depleted:
                self.asteroids.remove(asteroid)

    def find_asteroid_at(self, x: float, y: float) -> Optional[Asteroid]:
        """Find asteroid at given position."""
        for asteroid in self.asteroids:
            if asteroid.contains_point(x, y):
                return asteroid
        return None

    def find_nearest_asteroid(self, x: float, y: float, max_distance: float = None) -> Optional[Asteroid]:
        """Find nearest asteroid to a point."""
        nearest = None
        nearest_dist = float('inf')

        for asteroid in self.asteroids:
            if asteroid.is_depleted:
                continue

            dx = asteroid.x - x
            dy = asteroid.y - y
            distance = math.sqrt(dx * dx + dy * dy)

            if distance < nearest_dist:
                if max_distance is None or distance <= max_distance:
                    nearest = asteroid
                    nearest_dist = distance

        return nearest

    def spawn_asteroid(self, x: float, y: float, size: float = None,
                      resource_type: str = None) -> Asteroid:
        """
        Spawn a new asteroid.

        Args:
            x: X position
            y: Y position
            size: Asteroid size (random if None)
            resource_type: Resource type (random if None)

        Returns:
            The spawned asteroid
        """
        if size is None:
            size = random.uniform(15, 40)

        if resource_type is None:
            resource_type = self._select_resource_type()

        asteroid = Asteroid(x, y, size, resource_type)
        asteroid.vx = random.uniform(-20, 20)
        asteroid.vy = random.uniform(-20, 20)

        self.asteroids.append(asteroid)
        return asteroid

    def get_asteroid_count(self) -> int:
        """Get number of active asteroids."""
        return len([a for a in self.asteroids if not a.is_depleted])

    def replenish_field(self, min_asteroids: int = 20) -> None:
        """Replenish asteroid field if below minimum."""
        current_count = self.get_asteroid_count()

        if current_count < min_asteroids:
            to_spawn = min_asteroids - current_count
            self._generate_asteroids(to_spawn)


def calculate_mining_efficiency(distance: float, max_range: float) -> float:
    """
    Calculate mining efficiency based on distance.

    Args:
        distance: Distance to target
        max_range: Maximum range

    Returns:
        Efficiency multiplier (0.0 to 1.0)
    """
    if distance > max_range:
        return 0.0

    # Efficiency decreases with distance
    return 1.0 - (distance / max_range) * 0.5


def create_mining_particles(x: float, y: float, resource: Resource, count: int = 5) -> List[Dict]:
    """
    Create particle data for mining effects.

    Args:
        x: Origin X
        y: Origin Y
        resource: Resource being mined
        count: Number of particles

    Returns:
        List of particle dictionaries
    """
    particles = []

    for _ in range(count):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(20, 60)

        particles.append({
            'x': x,
            'y': y,
            'vx': math.cos(angle) * speed,
            'vy': math.sin(angle) * speed,
            'color': resource.color,
            'lifetime': random.uniform(0.3, 0.8),
            'size': random.uniform(2, 4)
        })

    return particles
