"""
Swimming Physics - Underwater movement and buoyancy
For Pixel Dive game
"""

import math
from typing import Tuple


class SwimmingPhysics:
    """Handles underwater swimming physics with buoyancy and water resistance"""

    def __init__(self, x: float, y: float):
        """Initialize swimming physics"""
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0

        # Swimming parameters
        self.swim_speed = 200.0
        self.swim_acceleration = 800.0
        self.water_resistance = 0.92  # Drag coefficient
        self.buoyancy_force = 50.0  # Upward force

        # Diving depth
        self.max_dive_depth = 2000.0
        self.surface_y = 100.0  # Water surface level

        # State
        self.is_underwater = False
        self.facing_right = True

    def update(self, dt: float, keys: dict):
        """Update swimming physics"""
        # Check if underwater
        self.is_underwater = self.y > self.surface_y

        if self.is_underwater:
            # Swimming controls - 8-directional movement
            target_vx = 0.0
            target_vy = 0.0

            if keys.get('left'):
                target_vx = -self.swim_speed
                self.facing_right = False
            elif keys.get('right'):
                target_vx = self.swim_speed
                self.facing_right = True

            if keys.get('up'):
                target_vy = -self.swim_speed
            elif keys.get('down'):
                target_vy = self.swim_speed

            # Accelerate towards target velocity
            self.vx += (target_vx - self.vx) * min(1.0, self.swim_acceleration * dt / self.swim_speed)
            self.vy += (target_vy - self.vy) * min(1.0, self.swim_acceleration * dt / self.swim_speed)

            # Apply water resistance (drag)
            self.vx *= self.water_resistance
            self.vy *= self.water_resistance

            # Apply buoyancy (upward force)
            self.vy -= self.buoyancy_force * dt

            # Limit depth
            if self.y >= self.max_dive_depth:
                self.y = self.max_dive_depth
                self.vy = min(0, self.vy)

        else:
            # Above water - basic gravity
            self.vy += 500.0 * dt

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Keep at surface if going up
        if self.y < self.surface_y:
            self.y = self.surface_y
            self.vy = max(0, self.vy)

    def get_depth(self) -> float:
        """Get current depth below surface"""
        return max(0, self.y - self.surface_y)

    def get_depth_percentage(self) -> float:
        """Get depth as percentage of max depth"""
        return min(100, (self.get_depth() / self.max_dive_depth) * 100)
