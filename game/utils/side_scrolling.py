"""
Side-scrolling utilities for racing and platformer games
"""

from typing import List, Tuple, Optional
import random


class Track:
    """Side-scrolling track generator and manager"""

    def __init__(self, ground_y: float, chunk_width: int = 800):
        """
        Initialize track.

        Args:
            ground_y: Y position of ground level
            chunk_width: Width of each generated chunk
        """
        self.ground_y = ground_y
        self.chunk_width = chunk_width
        self.chunks = []
        self.scroll_offset = 0.0

    def generate_chunk(self, difficulty: float = 1.0) -> dict:
        """
        Generate a new track chunk.

        Args:
            difficulty: Difficulty multiplier (affects obstacle density)

        Returns:
            Chunk data with obstacles
        """
        chunk = {
            'obstacles': [],
            'boosts': [],
            'hazards': []
        }

        # Generate obstacles (barriers to jump over)
        num_obstacles = int(random.randint(1, 3) * difficulty)
        for _ in range(num_obstacles):
            x = random.randint(100, self.chunk_width - 100)
            width = random.randint(30, 60)
            height = random.randint(20, 50)
            chunk['obstacles'].append({
                'x': x,
                'y': self.ground_y - height,
                'width': width,
                'height': height
            })

        # Generate speed boosts
        num_boosts = random.randint(1, 2)
        for _ in range(num_boosts):
            x = random.randint(50, self.chunk_width - 50)
            chunk['boosts'].append({
                'x': x,
                'y': self.ground_y - 10,
                'width': 30,
                'height': 10,
                'collected': False
            })

        # Generate hazards (oil slicks)
        num_hazards = int(random.randint(0, 2) * difficulty)
        for _ in range(num_hazards):
            x = random.randint(50, self.chunk_width - 50)
            chunk['hazards'].append({
                'x': x,
                'y': self.ground_y - 5,
                'width': 40,
                'height': 5,
                'type': 'oil'
            })

        return chunk

    def update(self, scroll_speed: float, dt: float):
        """Update track scrolling"""
        self.scroll_offset += scroll_speed * dt

        # Remove chunks that are off-screen
        while self.chunks and self.chunks[0]['offset'] + self.chunk_width < self.scroll_offset - 800:
            self.chunks.pop(0)

        # Generate new chunks if needed
        if not self.chunks or self.chunks[-1]['offset'] < self.scroll_offset + 1600:
            offset = self.chunks[-1]['offset'] + self.chunk_width if self.chunks else 0
            chunk_data = self.generate_chunk()
            chunk_data['offset'] = offset
            self.chunks.append(chunk_data)

    def get_visible_elements(self, camera_x: float, screen_width: float) -> dict:
        """Get all elements visible on screen"""
        visible = {
            'obstacles': [],
            'boosts': [],
            'hazards': []
        }

        for chunk in self.chunks:
            chunk_x = chunk['offset'] - camera_x

            # Check if chunk is visible
            if chunk_x + self.chunk_width > 0 and chunk_x < screen_width:
                for obstacle in chunk['obstacles']:
                    visible['obstacles'].append({
                        **obstacle,
                        'x': obstacle['x'] + chunk_x
                    })

                for boost in chunk['boosts']:
                    if not boost['collected']:
                        visible['boosts'].append({
                            **boost,
                            'x': boost['x'] + chunk_x
                        })

                for hazard in chunk['hazards']:
                    visible['hazards'].append({
                        **hazard,
                        'x': hazard['x'] + chunk_x
                    })

        return visible


class VehiclePhysics:
    """Physics for side-scrolling racing vehicles"""

    def __init__(self, x: float, y: float):
        """
        Initialize vehicle.

        Args:
            x, y: Starting position
        """
        self.x = x
        self.y = y
        self.vx = 0.0  # Horizontal velocity
        self.vy = 0.0  # Vertical velocity
        self.on_ground = True
        self.base_speed = 300.0  # Base forward speed
        self.max_speed = 600.0
        self.boost_multiplier = 1.0
        self.boost_duration = 0.0
        self.slipping = False
        self.slip_duration = 0.0

    def accelerate(self, dt: float):
        """Apply acceleration"""
        target_speed = self.base_speed * self.boost_multiplier
        if self.slipping:
            target_speed *= 0.5  # Slow down when slipping

        # Smooth acceleration
        self.vx += (target_speed - self.vx) * 5.0 * dt
        self.vx = min(self.vx, self.max_speed)

    def apply_boost(self, duration: float = 2.0, multiplier: float = 2.0):
        """Apply speed boost"""
        self.boost_duration = duration
        self.boost_multiplier = multiplier

    def apply_slip(self, duration: float = 1.5):
        """Apply oil slip effect"""
        self.slipping = True
        self.slip_duration = duration

    def jump(self, jump_power: float = 400.0):
        """Make vehicle jump"""
        if self.on_ground:
            self.vy = -jump_power
            self.on_ground = False

    def update(self, dt: float, gravity: float = 1200.0, ground_y: float = 500.0):
        """
        Update vehicle physics.

        Args:
            dt: Delta time
            gravity: Gravity strength
            ground_y: Ground level Y position
        """
        # Update boost
        if self.boost_duration > 0:
            self.boost_duration -= dt
            if self.boost_duration <= 0:
                self.boost_multiplier = 1.0

        # Update slip
        if self.slipping:
            self.slip_duration -= dt
            if self.slip_duration <= 0:
                self.slipping = False

        # Apply gravity
        if not self.on_ground:
            self.vy += gravity * dt

        # Update position
        self.y += self.vy * dt

        # Ground collision
        vehicle_height = 40
        if self.y + vehicle_height >= ground_y:
            self.y = ground_y - vehicle_height
            self.vy = 0
            self.on_ground = True

    def check_obstacle_collision(self, obstacle: dict) -> bool:
        """
        Check collision with obstacle.

        Args:
            obstacle: Obstacle dict with x, y, width, height

        Returns:
            True if collision detected
        """
        vehicle_width = 60
        vehicle_height = 40

        return (self.x < obstacle['x'] + obstacle['width'] and
                self.x + vehicle_width > obstacle['x'] and
                self.y < obstacle['y'] + obstacle['height'] and
                self.y + vehicle_height > obstacle['y'])

    def check_pickup_collision(self, pickup: dict) -> bool:
        """
        Check collision with pickup (boost or hazard).

        Args:
            pickup: Pickup dict with x, y, width, height

        Returns:
            True if collision detected
        """
        vehicle_width = 60
        vehicle_height = 40
        center_x = self.x + vehicle_width / 2
        center_y = self.y + vehicle_height / 2

        return (pickup['x'] <= center_x <= pickup['x'] + pickup['width'] and
                pickup['y'] <= center_y <= pickup['y'] + pickup['height'])


def generate_finish_line(distance: float) -> float:
    """
    Generate finish line position.

    Args:
        distance: Race distance in pixels

    Returns:
        X position of finish line
    """
    return distance


def calculate_time_bonus(time: float, par_time: float) -> int:
    """
    Calculate time bonus points.

    Args:
        time: Actual completion time
        par_time: Par time for the course

    Returns:
        Bonus points (0 if over par)
    """
    if time <= par_time:
        time_under = par_time - time
        return int(time_under * 100)
    return 0
