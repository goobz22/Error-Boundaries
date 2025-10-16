"""
Grid utilities for tile-based games
"""

from typing import List, Tuple
from .direction import Direction


def get_neighbors_4way(x: int, y: int, width: int, height: int) -> List[Tuple[int, int]]:
    """
    Get all valid 4-way (cardinal) neighbors of a position.

    Args:
        x, y: Position to check
        width, height: Grid dimensions

    Returns:
        List of (x, y) tuples for valid neighbors
    """
    neighbors = []
    for direction in Direction:
        nx = x + direction.value[0]
        ny = y + direction.value[1]
        if 0 <= nx < width and 0 <= ny < height:
            neighbors.append((nx, ny))
    return neighbors


def get_neighbors_8way(x: int, y: int, width: int, height: int) -> List[Tuple[int, int]]:
    """
    Get all valid 8-way neighbors of a position (includes diagonals).

    Args:
        x, y: Position to check
        width, height: Grid dimensions

    Returns:
        List of (x, y) tuples for valid neighbors
    """
    neighbors = []
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                neighbors.append((nx, ny))
    return neighbors


def is_in_bounds(x: int, y: int, width: int, height: int) -> bool:
    """
    Check if a position is within grid bounds.

    Args:
        x, y: Position to check
        width, height: Grid dimensions

    Returns:
        True if position is in bounds, False otherwise
    """
    return 0 <= x < width and 0 <= y < height


def grid_to_pixel(
    grid_x: int, grid_y: int,
    tile_size: int,
    offset_x: float = 0.0, offset_y: float = 0.0
) -> Tuple[float, float]:
    """
    Convert grid coordinates to pixel coordinates.

    Args:
        grid_x, grid_y: Grid position
        tile_size: Size of each tile in pixels
        offset_x, offset_y: Pixel offset for the grid

    Returns:
        (pixel_x, pixel_y) tuple
    """
    return (
        grid_x * tile_size + offset_x,
        grid_y * tile_size + offset_y
    )


def pixel_to_grid(
    pixel_x: float, pixel_y: float,
    tile_size: int,
    offset_x: float = 0.0, offset_y: float = 0.0
) -> Tuple[int, int]:
    """
    Convert pixel coordinates to grid coordinates.

    Args:
        pixel_x, pixel_y: Pixel position
        tile_size: Size of each tile in pixels
        offset_x, offset_y: Pixel offset for the grid

    Returns:
        (grid_x, grid_y) tuple
    """
    return (
        int((pixel_x - offset_x) / tile_size),
        int((pixel_y - offset_y) / tile_size)
    )
