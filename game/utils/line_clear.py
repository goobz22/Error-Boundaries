"""
Line clearing utilities for Tetris-style games
"""

from typing import List, Tuple, Optional


def check_complete_lines(grid: List[List[Optional[Tuple[int, int, int]]]],
                         width: int, height: int) -> List[int]:
    """
    Check which lines are complete (all cells filled).

    Args:
        grid: 2D grid where each cell is None (empty) or a color tuple (filled)
        width: Grid width
        height: Grid height

    Returns:
        List of row indices that are complete (sorted)
    """
    complete_lines = []

    for y in range(height):
        if all(grid[y][x] is not None for x in range(width)):
            complete_lines.append(y)

    return complete_lines


def clear_lines(grid: List[List[Optional[Tuple[int, int, int]]]],
               lines_to_clear: List[int], width: int) -> int:
    """
    Clear complete lines and drop blocks above.

    Args:
        grid: 2D grid to modify
        lines_to_clear: List of row indices to clear
        width: Grid width

    Returns:
        Number of lines cleared
    """
    if not lines_to_clear:
        return 0

    # Sort lines from bottom to top to clear properly
    lines_to_clear.sort(reverse=True)

    for line_y in lines_to_clear:
        # Remove the line
        del grid[line_y]
        # Add empty line at top
        grid.insert(0, [None] * width)

    return len(lines_to_clear)


def calculate_score(lines_cleared: int, level: int) -> int:
    """
    Calculate score for clearing lines (Tetris scoring system).

    Args:
        lines_cleared: Number of lines cleared at once
        level: Current level (for multiplier)

    Returns:
        Score to award
    """
    # Classic Tetris scoring:
    # 1 line  = 40 * (level + 1)
    # 2 lines = 100 * (level + 1)
    # 3 lines = 300 * (level + 1)
    # 4 lines = 1200 * (level + 1) - "Tetris"

    base_scores = {
        0: 0,
        1: 40,
        2: 100,
        3: 300,
        4: 1200,
    }

    base_score = base_scores.get(lines_cleared, 0)
    return base_score * (level + 1)


def apply_gravity(grid: List[List[Optional[Tuple[int, int, int]]]],
                 width: int, height: int) -> bool:
    """
    Apply gravity to floating blocks (blocks with empty space below).

    This is used for some Tetris variants where blocks fall individually
    after line clears.

    Args:
        grid: 2D grid to modify
        width: Grid width
        height: Grid height

    Returns:
        True if any blocks fell, False otherwise
    """
    blocks_fell = False

    # Start from bottom and work up
    for y in range(height - 2, -1, -1):
        for x in range(width):
            if grid[y][x] is not None and grid[y + 1][x] is None:
                # Block can fall
                grid[y + 1][x] = grid[y][x]
                grid[y][x] = None
                blocks_fell = True

    return blocks_fell


def check_game_over(grid: List[List[Optional[Tuple[int, int, int]]]],
                   spawn_y: int, width: int) -> bool:
    """
    Check if the game is over (blocks in spawn area).

    Args:
        grid: 2D grid
        spawn_y: Y position where new pieces spawn
        width: Grid width

    Returns:
        True if game over, False otherwise
    """
    # Check if spawn area is blocked
    for x in range(width):
        if grid[spawn_y][x] is not None:
            return True
    return False


def get_drop_distance(grid: List[List[Optional[Tuple[int, int, int]]]],
                     blocks: List[Tuple[int, int]],
                     width: int, height: int) -> int:
    """
    Calculate how far down a piece can drop.

    Args:
        grid: 2D grid
        blocks: List of (x, y) block positions
        width: Grid width
        height: Grid height

    Returns:
        Number of rows the piece can drop
    """
    max_drop = height

    for bx, by in blocks:
        # Find how far this block can drop
        drop = 0
        for check_y in range(by + 1, height):
            # Check if position is valid and empty
            if 0 <= bx < width and grid[check_y][bx] is None:
                drop += 1
            else:
                break

        max_drop = min(max_drop, drop)

    return max_drop
