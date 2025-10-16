"""
Pathfinding algorithms for games
"""

from typing import List, Tuple, Callable
from collections import deque
from .direction import Direction


def bfs_pathfind(
    start: Tuple[int, int],
    goal: Tuple[int, int],
    is_walkable: Callable[[int, int], bool],
    width: int,
    height: int
) -> List[Tuple[int, int]]:
    """
    Find shortest path using Breadth-First Search.

    Args:
        start: Starting (x, y) position
        goal: Goal (x, y) position
        is_walkable: Function(x, y) -> bool that returns if a tile is walkable
        width: Grid width
        height: Grid height

    Returns:
        List of (x, y) positions from start to goal, or empty list if no path
    """
    if start == goal:
        return [start]

    queue = deque([(start, [start])])
    visited = {start}

    while queue:
        (x, y), path = queue.popleft()

        # Try all four directions
        for direction in Direction:
            nx = x + direction.value[0]
            ny = y + direction.value[1]

            # Check bounds and if walkable
            if (0 <= nx < width and 0 <= ny < height and
                is_walkable(nx, ny) and (nx, ny) not in visited):

                new_path = path + [(nx, ny)]

                if (nx, ny) == goal:
                    return new_path

                queue.append(((nx, ny), new_path))
                visited.add((nx, ny))

    # No path found
    return []


def astar_pathfind(
    start: Tuple[int, int],
    goal: Tuple[int, int],
    is_walkable: Callable[[int, int], bool],
    width: int,
    height: int,
    heuristic: Callable[[int, int, int, int], float] = None
) -> List[Tuple[int, int]]:
    """
    Find shortest path using A* algorithm.

    Args:
        start: Starting (x, y) position
        goal: Goal (x, y) position
        is_walkable: Function(x, y) -> bool that returns if a tile is walkable
        width: Grid width
        height: Grid height
        heuristic: Optional heuristic function(x1, y1, x2, y2) -> float

    Returns:
        List of (x, y) positions from start to goal, or empty list if no path
    """
    if heuristic is None:
        # Default to Manhattan distance
        heuristic = lambda x1, y1, x2, y2: abs(x2 - x1) + abs(y2 - y1)

    if start == goal:
        return [start]

    # Priority queue: (f_score, position, path)
    from heapq import heappush, heappop
    open_set = []
    heappush(open_set, (0, start, [start]))

    g_scores = {start: 0}
    visited = set()

    while open_set:
        f_score, (x, y), path = heappop(open_set)

        if (x, y) in visited:
            continue

        visited.add((x, y))

        if (x, y) == goal:
            return path

        current_g = g_scores[(x, y)]

        # Try all four directions
        for direction in Direction:
            nx = x + direction.value[0]
            ny = y + direction.value[1]

            if (0 <= nx < width and 0 <= ny < height and
                is_walkable(nx, ny) and (nx, ny) not in visited):

                new_g = current_g + 1
                new_h = heuristic(nx, ny, goal[0], goal[1])
                new_f = new_g + new_h

                if (nx, ny) not in g_scores or new_g < g_scores[(nx, ny)]:
                    g_scores[(nx, ny)] = new_g
                    new_path = path + [(nx, ny)]
                    heappush(open_set, (new_f, (nx, ny), new_path))

    # No path found
    return []
