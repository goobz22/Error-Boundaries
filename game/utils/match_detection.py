"""
Match-3 game utilities for detecting matches and cascades
"""

from typing import List, Tuple, Set, Optional
from enum import Enum


class GemType(Enum):
    """Types of gems in the game"""
    RED = 0
    BLUE = 1
    GREEN = 2
    YELLOW = 3
    PURPLE = 4
    ORANGE = 5
    BOMB = 6  # Special gem - clears surrounding area
    LIGHTNING = 7  # Special gem - clears entire row or column
    EMPTY = -1


class MatchDetector:
    """Detects matches in a gem grid"""

    def __init__(self, grid_width: int, grid_height: int):
        """
        Initialize match detector.

        Args:
            grid_width: Width of the grid
            grid_height: Height of the grid
        """
        self.grid_width = grid_width
        self.grid_height = grid_height

    def find_matches(self, grid: List[List[int]]) -> Set[Tuple[int, int]]:
        """
        Find all matches (3+ in a row/column) in the grid.

        Args:
            grid: 2D grid of gem types (gem_type.value)

        Returns:
            Set of (x, y) positions that are part of matches
        """
        matches = set()

        # Check horizontal matches
        for y in range(self.grid_height):
            x = 0
            while x < self.grid_width:
                gem_type = grid[y][x]
                if gem_type < 0:  # Skip empty or special gems for base matching
                    x += 1
                    continue

                # Count consecutive matching gems
                count = 1
                while x + count < self.grid_width and grid[y][x + count] == gem_type:
                    count += 1

                # If 3 or more, add to matches
                if count >= 3:
                    for i in range(count):
                        matches.add((x + i, y))

                x += count if count > 1 else 1

        # Check vertical matches
        for x in range(self.grid_width):
            y = 0
            while y < self.grid_height:
                gem_type = grid[y][x]
                if gem_type < 0:  # Skip empty or special gems
                    y += 1
                    continue

                # Count consecutive matching gems
                count = 1
                while y + count < self.grid_height and grid[y + count][x] == gem_type:
                    count += 1

                # If 3 or more, add to matches
                if count >= 3:
                    for i in range(count):
                        matches.add((x, y + i))

                y += count if count > 1 else 1

        return matches

    def get_match_size(self, grid: List[List[int]], x: int, y: int) -> Tuple[int, int]:
        """
        Get the size of horizontal and vertical matches at a position.

        Args:
            grid: 2D grid of gem types
            x, y: Position to check

        Returns:
            (horizontal_count, vertical_count)
        """
        gem_type = grid[y][x]
        if gem_type < 0:
            return (0, 0)

        # Count horizontal
        h_count = 1
        # Count left
        tx = x - 1
        while tx >= 0 and grid[y][tx] == gem_type:
            h_count += 1
            tx -= 1
        # Count right
        tx = x + 1
        while tx < self.grid_width and grid[y][tx] == gem_type:
            h_count += 1
            tx += 1

        # Count vertical
        v_count = 1
        # Count up
        ty = y - 1
        while ty >= 0 and grid[ty][x] == gem_type:
            v_count += 1
            ty -= 1
        # Count down
        ty = y + 1
        while ty < self.grid_height and grid[ty][x] == gem_type:
            v_count += 1
            ty += 1

        return (h_count, v_count)

    def is_valid_swap(self, grid: List[List[int]], x1: int, y1: int, x2: int, y2: int) -> bool:
        """
        Check if swapping two gems would create a match.

        Args:
            grid: 2D grid of gem types
            x1, y1: First gem position
            x2, y2: Second gem position

        Returns:
            True if the swap would create a match
        """
        # Check if positions are adjacent
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        if not ((dx == 1 and dy == 0) or (dx == 0 and dy == 1)):
            return False

        # Check if both positions are valid
        if not (0 <= x1 < self.grid_width and 0 <= y1 < self.grid_height):
            return False
        if not (0 <= x2 < self.grid_width and 0 <= y2 < self.grid_height):
            return False

        # Create a copy of the grid with swapped gems
        test_grid = [row[:] for row in grid]
        test_grid[y1][x1], test_grid[y2][x2] = test_grid[y2][x2], test_grid[y1][x1]

        # Check if either position would create a match
        h1, v1 = self.get_match_size(test_grid, x1, y1)
        h2, v2 = self.get_match_size(test_grid, x2, y2)

        return (h1 >= 3 or v1 >= 3 or h2 >= 3 or v2 >= 3)

    def find_possible_moves(self, grid: List[List[int]]) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        """
        Find all possible valid moves in the grid.

        Args:
            grid: 2D grid of gem types

        Returns:
            List of ((x1, y1), (x2, y2)) tuples representing valid swaps
        """
        possible_moves = []

        # Check all horizontal adjacent pairs
        for y in range(self.grid_height):
            for x in range(self.grid_width - 1):
                if self.is_valid_swap(grid, x, y, x + 1, y):
                    possible_moves.append(((x, y), (x + 1, y)))

        # Check all vertical adjacent pairs
        for y in range(self.grid_height - 1):
            for x in range(self.grid_width):
                if self.is_valid_swap(grid, x, y, x, y + 1):
                    possible_moves.append(((x, y), (x, y + 1)))

        return possible_moves


class CascadeManager:
    """Manages gem falling and cascading after matches are cleared"""

    def __init__(self, grid_width: int, grid_height: int):
        """
        Initialize cascade manager.

        Args:
            grid_width: Width of the grid
            grid_height: Height of the grid
        """
        self.grid_width = grid_width
        self.grid_height = grid_height

    def apply_gravity(self, grid: List[List[int]]) -> bool:
        """
        Apply gravity to make gems fall down into empty spaces.

        Args:
            grid: 2D grid of gem types (modified in place)

        Returns:
            True if any gems moved, False otherwise
        """
        moved = False

        # Process each column from bottom to top
        for x in range(self.grid_width):
            # Start from the second-to-bottom row
            for y in range(self.grid_height - 2, -1, -1):
                if grid[y][x] == GemType.EMPTY.value:
                    continue

                # Find the lowest empty position below this gem
                target_y = y
                while target_y + 1 < self.grid_height and grid[target_y + 1][x] == GemType.EMPTY.value:
                    target_y += 1

                # If gem can fall, move it
                if target_y != y:
                    grid[target_y][x] = grid[y][x]
                    grid[y][x] = GemType.EMPTY.value
                    moved = True

        return moved

    def fill_empty_spaces(self, grid: List[List[int]], gem_generator) -> bool:
        """
        Fill empty spaces at the top with new random gems.

        Args:
            grid: 2D grid of gem types (modified in place)
            gem_generator: Callable that returns a random gem type value

        Returns:
            True if any spaces were filled, False otherwise
        """
        filled = False

        # Fill empty spaces from top
        for x in range(self.grid_width):
            for y in range(self.grid_height):
                if grid[y][x] == GemType.EMPTY.value:
                    grid[y][x] = gem_generator()
                    filled = True

        return filled


class SpecialGemHandler:
    """Handles creation and activation of special gems"""

    @staticmethod
    def should_create_special_gem(match_positions: Set[Tuple[int, int]], x: int, y: int) -> Optional[int]:
        """
        Determine if a special gem should be created at a position based on match size.

        Args:
            match_positions: Set of all positions in the match
            x, y: Position to check

        Returns:
            GemType value for special gem, or None if no special gem
        """
        if (x, y) not in match_positions:
            return None

        # Get horizontal and vertical extent of match at this position
        h_positions = {pos for pos in match_positions if pos[1] == y}
        v_positions = {pos for pos in match_positions if pos[0] == x}

        h_count = len(h_positions)
        v_count = len(v_positions)

        # 5+ match creates lightning (clears row/column)
        if h_count >= 5 or v_count >= 5:
            return GemType.LIGHTNING.value

        # 4 match creates bomb (clears 3x3 area)
        if h_count == 4 or v_count == 4:
            return GemType.BOMB.value

        return None

    @staticmethod
    def activate_bomb(grid: List[List[int]], x: int, y: int, grid_width: int, grid_height: int) -> Set[Tuple[int, int]]:
        """
        Activate a bomb gem, clearing a 3x3 area around it.

        Args:
            grid: 2D grid of gem types
            x, y: Position of bomb
            grid_width, grid_height: Grid dimensions

        Returns:
            Set of positions that were cleared
        """
        cleared = set()

        for dy in range(-1, 2):
            for dx in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < grid_width and 0 <= ny < grid_height:
                    if grid[ny][nx] != GemType.EMPTY.value:
                        cleared.add((nx, ny))

        return cleared

    @staticmethod
    def activate_lightning(grid: List[List[int]], x: int, y: int, grid_width: int, grid_height: int, is_horizontal: bool) -> Set[Tuple[int, int]]:
        """
        Activate a lightning gem, clearing entire row or column.

        Args:
            grid: 2D grid of gem types
            x, y: Position of lightning
            grid_width, grid_height: Grid dimensions
            is_horizontal: True to clear row, False to clear column

        Returns:
            Set of positions that were cleared
        """
        cleared = set()

        if is_horizontal:
            # Clear entire row
            for nx in range(grid_width):
                if grid[y][nx] != GemType.EMPTY.value:
                    cleared.add((nx, y))
        else:
            # Clear entire column
            for ny in range(grid_height):
                if grid[ny][x] != GemType.EMPTY.value:
                    cleared.add((x, ny))

        return cleared
