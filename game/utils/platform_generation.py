"""
Procedural platform generation for vertical tower climbing
"""

import random
from typing import List, Tuple


class Platform:
    """Represents a single platform"""

    def __init__(self, x: float, y: float, width: float, has_enemy: bool = False):
        self.x = x
        self.y = y
        self.width = width
        self.has_enemy = has_enemy


class PlatformGenerator:
    """Generates platforms procedurally as the player climbs"""

    def __init__(self, screen_width: int, min_gap: int = 80, max_gap: int = 150):
        self.screen_width = screen_width
        self.min_gap = min_gap
        self.max_gap = max_gap
        self.platforms: List[Platform] = []
        self.highest_y = 0
        self.platform_height = 20
        self.min_width = 80
        self.max_width = 200
        self.enemy_chance = 0.3  # 30% chance of enemy on platform

    def generate_initial_platforms(self, count: int = 10):
        """Generate initial platforms at the bottom"""
        # Start with ground platform
        self.platforms.append(Platform(0, 0, self.screen_width, False))
        self.highest_y = 0

        for i in range(count):
            self.generate_next_platform()

    def generate_next_platform(self):
        """Generate the next platform above the current highest"""
        # Random vertical gap
        gap = random.randint(self.min_gap, self.max_gap)
        new_y = self.highest_y - gap

        # Random width and position
        width = random.randint(self.min_width, self.max_width)
        x = random.randint(0, max(0, self.screen_width - int(width)))

        # Decide if platform has enemy (not on every platform)
        has_enemy = random.random() < self.enemy_chance

        platform = Platform(x, new_y, width, has_enemy)
        self.platforms.append(platform)
        self.highest_y = new_y

    def get_platforms_in_range(self, min_y: float, max_y: float) -> List[Platform]:
        """Get all platforms within a Y range"""
        return [p for p in self.platforms if min_y <= p.y <= max_y]

    def update(self, camera_top: float):
        """Generate new platforms as camera moves up"""
        # Generate platforms ahead of camera
        buffer = 600  # Generate platforms this far above camera
        while self.highest_y > camera_top - buffer:
            self.generate_next_platform()

        # Clean up platforms far below camera
        cleanup_threshold = camera_top + 1000
        self.platforms = [p for p in self.platforms if p.y < cleanup_threshold]

    def get_platform_at(self, x: float, y: float, tolerance: float = 5) -> Platform:
        """Check if there's a platform at the given position (for collision)"""
        for platform in self.platforms:
            if (platform.x <= x <= platform.x + platform.width and
                abs(platform.y - y) <= tolerance):
                return platform
        return None
