"""
Tetromino shapes and rotation utilities for Tetris-style games
"""

from typing import List, Tuple
from enum import Enum


class TetrominoType(Enum):
    """Tetromino piece types"""
    I = "I"  # Cyan line
    O = "O"  # Yellow square
    T = "T"  # Purple T-shape
    S = "S"  # Green S-shape
    Z = "Z"  # Red Z-shape
    J = "J"  # Blue J-shape
    L = "L"  # Orange L-shape


# Tetromino shapes defined as list of (x, y) offsets from rotation center
# Each shape has 4 rotation states (0, 90, 180, 270 degrees)
TETROMINO_SHAPES = {
    TetrominoType.I: [
        [(0, 1), (1, 1), (2, 1), (3, 1)],  # Horizontal
        [(2, 0), (2, 1), (2, 2), (2, 3)],  # Vertical
        [(0, 2), (1, 2), (2, 2), (3, 2)],  # Horizontal
        [(1, 0), (1, 1), (1, 2), (1, 3)],  # Vertical
    ],
    TetrominoType.O: [
        [(1, 0), (2, 0), (1, 1), (2, 1)],  # Square (same for all rotations)
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ],
    TetrominoType.T: [
        [(1, 0), (0, 1), (1, 1), (2, 1)],  # T pointing up
        [(1, 0), (1, 1), (2, 1), (1, 2)],  # T pointing right
        [(0, 1), (1, 1), (2, 1), (1, 2)],  # T pointing down
        [(1, 0), (0, 1), (1, 1), (1, 2)],  # T pointing left
    ],
    TetrominoType.S: [
        [(1, 0), (2, 0), (0, 1), (1, 1)],  # S horizontal
        [(1, 0), (1, 1), (2, 1), (2, 2)],  # S vertical
        [(1, 1), (2, 1), (0, 2), (1, 2)],  # S horizontal
        [(0, 0), (0, 1), (1, 1), (1, 2)],  # S vertical
    ],
    TetrominoType.Z: [
        [(0, 0), (1, 0), (1, 1), (2, 1)],  # Z horizontal
        [(2, 0), (1, 1), (2, 1), (1, 2)],  # Z vertical
        [(0, 1), (1, 1), (1, 2), (2, 2)],  # Z horizontal
        [(1, 0), (0, 1), (1, 1), (0, 2)],  # Z vertical
    ],
    TetrominoType.J: [
        [(0, 0), (0, 1), (1, 1), (2, 1)],  # J normal
        [(1, 0), (2, 0), (1, 1), (1, 2)],  # J rotated 90
        [(0, 1), (1, 1), (2, 1), (2, 2)],  # J rotated 180
        [(1, 0), (1, 1), (0, 2), (1, 2)],  # J rotated 270
    ],
    TetrominoType.L: [
        [(2, 0), (0, 1), (1, 1), (2, 1)],  # L normal
        [(1, 0), (1, 1), (1, 2), (2, 2)],  # L rotated 90
        [(0, 1), (1, 1), (2, 1), (0, 2)],  # L rotated 180
        [(0, 0), (1, 0), (1, 1), (1, 2)],  # L rotated 270
    ],
}


# Colors for each tetromino type (R, G, B)
TETROMINO_COLORS = {
    TetrominoType.I: (0, 240, 240),    # Cyan
    TetrominoType.O: (240, 240, 0),    # Yellow
    TetrominoType.T: (160, 0, 240),    # Purple
    TetrominoType.S: (0, 240, 0),      # Green
    TetrominoType.Z: (240, 0, 0),      # Red
    TetrominoType.J: (0, 0, 240),      # Blue
    TetrominoType.L: (240, 160, 0),    # Orange
}


class Tetromino:
    """A Tetromino piece"""

    def __init__(self, piece_type: TetrominoType, x: int = 0, y: int = 0):
        """
        Initialize a tetromino.

        Args:
            piece_type: Type of tetromino
            x, y: Grid position (top-left of rotation bounds)
        """
        self.type = piece_type
        self.x = x
        self.y = y
        self.rotation = 0  # 0-3 for 4 rotation states

    @property
    def color(self) -> Tuple[int, int, int]:
        """Get the color of this tetromino"""
        return TETROMINO_COLORS[self.type]

    @property
    def blocks(self) -> List[Tuple[int, int]]:
        """
        Get absolute grid positions of all blocks in this tetromino.

        Returns:
            List of (x, y) grid positions
        """
        shape = TETROMINO_SHAPES[self.type][self.rotation]
        return [(self.x + dx, self.y + dy) for dx, dy in shape]

    def get_blocks_at_rotation(self, rotation: int) -> List[Tuple[int, int]]:
        """
        Get what the blocks would be at a specific rotation.

        Args:
            rotation: Rotation state (0-3)

        Returns:
            List of (x, y) grid positions
        """
        shape = TETROMINO_SHAPES[self.type][rotation % 4]
        return [(self.x + dx, self.y + dy) for dx, dy in shape]

    def rotate_cw(self):
        """Rotate clockwise"""
        self.rotation = (self.rotation + 1) % 4

    def rotate_ccw(self):
        """Rotate counter-clockwise"""
        self.rotation = (self.rotation - 1) % 4

    def move(self, dx: int, dy: int):
        """Move the tetromino by an offset"""
        self.x += dx
        self.y += dy

    def copy(self) -> 'Tetromino':
        """Create a copy of this tetromino"""
        piece = Tetromino(self.type, self.x, self.y)
        piece.rotation = self.rotation
        return piece


def get_wall_kick_offsets(piece_type: TetrominoType, from_rotation: int, to_rotation: int) -> List[Tuple[int, int]]:
    """
    Get wall kick offsets for SRS (Super Rotation System).

    When a rotation would cause a collision, try these offsets in order
    to see if the piece can "kick" away from the wall.

    Args:
        piece_type: Type of tetromino
        from_rotation: Current rotation state
        to_rotation: Target rotation state

    Returns:
        List of (dx, dy) offsets to try
    """
    # Simplified wall kick - just try a few basic offsets
    # Full SRS has specific kick tables for each rotation transition

    if piece_type == TetrominoType.I:
        # I piece has different kick offsets
        return [(0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1)]
    elif piece_type == TetrominoType.O:
        # O piece doesn't kick (it's a square)
        return [(0, 0)]
    else:
        # Standard pieces
        return [(0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1)]
