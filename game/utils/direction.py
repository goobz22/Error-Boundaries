"""
Direction utilities for grid-based movement
"""

from enum import Enum


class Direction(Enum):
    """Standard 4-directional movement"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def opposite(self):
        """Get the opposite direction"""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        return opposites[self]

    def rotate_clockwise(self):
        """Rotate 90 degrees clockwise"""
        rotations = {
            Direction.UP: Direction.RIGHT,
            Direction.RIGHT: Direction.DOWN,
            Direction.DOWN: Direction.LEFT,
            Direction.LEFT: Direction.UP
        }
        return rotations[self]

    def rotate_counterclockwise(self):
        """Rotate 90 degrees counterclockwise"""
        rotations = {
            Direction.UP: Direction.LEFT,
            Direction.LEFT: Direction.DOWN,
            Direction.DOWN: Direction.RIGHT,
            Direction.RIGHT: Direction.UP
        }
        return rotations[self]
