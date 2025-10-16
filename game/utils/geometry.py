"""
Geometry and spatial utilities for games
"""

from typing import Callable


def has_line_of_sight(
    x1: int, y1: int,
    x2: int, y2: int,
    is_transparent: Callable[[int, int], bool]
) -> bool:
    """
    Check if there's a clear line of sight between two points using Bresenham's algorithm.

    Args:
        x1, y1: Start position
        x2, y2: End position
        is_transparent: Function(x, y) -> bool that returns if a tile allows vision through it

    Returns:
        True if line of sight exists, False otherwise
    """
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy

    x, y = x1, y1

    while True:
        # Check if current position blocks vision
        if not is_transparent(x, y):
            return False

        # Reached destination
        if x == x2 and y == y2:
            return True

        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def get_sector(
    x: int, y: int,
    width: int, height: int,
    sectors_x: int = 2, sectors_y: int = 2
) -> int:
    """
    Get which sector/quadrant a position is in.

    Args:
        x, y: Position to check
        width, height: Grid dimensions
        sectors_x: Number of horizontal sectors (default: 2)
        sectors_y: Number of vertical sectors (default: 2)

    Returns:
        Sector index (0 to sectors_x * sectors_y - 1)

    Example:
        For a 2x2 grid:
        0 | 1
        -----
        2 | 3
    """
    sector_width = width / sectors_x
    sector_height = height / sectors_y

    sector_col = int(x / sector_width)
    sector_row = int(y / sector_height)

    # Clamp to valid range
    sector_col = min(sector_col, sectors_x - 1)
    sector_row = min(sector_row, sectors_y - 1)

    return sector_row * sectors_x + sector_col


def manhattan_distance(x1: int, y1: int, x2: int, y2: int) -> int:
    """
    Calculate Manhattan distance between two points.
    (Sum of absolute differences in x and y)

    Args:
        x1, y1: First point
        x2, y2: Second point

    Returns:
        Manhattan distance
    """
    return abs(x2 - x1) + abs(y2 - y1)


def euclidean_distance_squared(x1: int, y1: int, x2: int, y2: int) -> int:
    """
    Calculate squared Euclidean distance (avoids sqrt for performance).

    Args:
        x1, y1: First point
        x2, y2: Second point

    Returns:
        Squared Euclidean distance
    """
    return (x2 - x1) ** 2 + (y2 - y1) ** 2


def chebyshev_distance(x1: int, y1: int, x2: int, y2: int) -> int:
    """
    Calculate Chebyshev distance (maximum of differences in x and y).
    Useful for 8-way movement where diagonal costs the same as cardinal.

    Args:
        x1, y1: First point
        x2, y2: Second point

    Returns:
        Chebyshev distance
    """
    return max(abs(x2 - x1), abs(y2 - y1))


def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between min and max.

    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


def lerp(a: float, b: float, t: float) -> float:
    """
    Linear interpolation between a and b by factor t.

    Args:
        a: Start value
        b: End value
        t: Interpolation factor (will be clamped to 0.0-1.0)

    Returns:
        Interpolated value
    """
    return a + (b - a) * clamp(t, 0.0, 1.0)
