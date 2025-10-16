"""
Simple enemy AI for platform patrol
"""

from typing import Tuple


class PatrolEnemy:
    """Enemy that patrols back and forth on a platform"""

    def __init__(self, platform_x: float, platform_y: float, platform_width: float):
        self.x = platform_x + platform_width / 2  # Start in center
        self.y = platform_y - 30  # Above platform
        self.platform_x = platform_x
        self.platform_width = platform_width
        self.platform_y = platform_y
        self.speed = 50  # pixels per second
        self.direction = 1  # 1 = right, -1 = left
        self.width = 20
        self.height = 20
        self.patrol_margin = 10  # Don't go to very edge

    def update(self, dt: float):
        """Update enemy movement"""
        self.x += self.speed * self.direction * dt

        # Reverse direction at platform edges
        left_bound = self.platform_x + self.patrol_margin
        right_bound = self.platform_x + self.platform_width - self.patrol_margin

        if self.x <= left_bound:
            self.x = left_bound
            self.direction = 1
        elif self.x >= right_bound:
            self.x = right_bound
            self.direction = -1

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get enemy bounding box (x, y, width, height)"""
        return (self.x - self.width/2, self.y - self.height/2,
                self.width, self.height)

    def collides_with(self, x: float, y: float, width: float, height: float) -> bool:
        """Check collision with a rectangle"""
        ex, ey, ew, eh = self.get_bounds()
        return (ex < x + width and ex + ew > x and
                ey < y + height and ey + eh > y)
