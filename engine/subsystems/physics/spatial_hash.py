"""
Spatial hash grid for broad-phase collision detection.
Provides efficient spatial queries for nearby objects.
"""

from typing import Dict, Set, List, Tuple, Optional, Any
from dataclasses import dataclass
import math


@dataclass
class AABB:
    """Axis-aligned bounding box."""
    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def overlaps(self, other: 'AABB') -> bool:
        """Check if this AABB overlaps another."""
        return (self.min_x <= other.max_x and self.max_x >= other.min_x and
                self.min_y <= other.max_y and self.max_y >= other.min_y)

    def contains_point(self, x: float, y: float) -> bool:
        """Check if point is inside AABB."""
        return (self.min_x <= x <= self.max_x and
                self.min_y <= y <= self.max_y)

    def center(self) -> Tuple[float, float]:
        """Get center point."""
        return ((self.min_x + self.max_x) / 2, (self.min_y + self.max_y) / 2)

    def width(self) -> float:
        """Get width."""
        return self.max_x - self.min_x

    def height(self) -> float:
        """Get height."""
        return self.max_y - self.min_y

    def area(self) -> float:
        """Get area."""
        return self.width() * self.height()


class SpatialHash:
    """
    Spatial hash grid for efficient broad-phase collision detection.
    Divides space into uniform grid cells for fast spatial queries.
    """

    def __init__(self, cell_size: float = 100.0):
        """
        Initialize spatial hash.

        Args:
            cell_size: Size of each grid cell
        """
        self.cell_size = cell_size
        self.inv_cell_size = 1.0 / cell_size

        # Map from grid cell to set of object IDs
        self._grid: Dict[Tuple[int, int], Set[int]] = {}

        # Map from object ID to its AABB
        self._objects: Dict[int, AABB] = {}

        # Map from object ID to grid cells it occupies
        self._object_cells: Dict[int, Set[Tuple[int, int]]] = {}

    def insert(self, obj_id: int, aabb: AABB) -> None:
        """
        Insert object into spatial hash.

        Args:
            obj_id: Object identifier
            aabb: Object's axis-aligned bounding box
        """
        # Remove if already exists
        if obj_id in self._objects:
            self.remove(obj_id)

        # Store AABB
        self._objects[obj_id] = aabb

        # Get grid cells covered by AABB
        cells = self._get_cells(aabb)
        self._object_cells[obj_id] = cells

        # Add to grid cells
        for cell in cells:
            if cell not in self._grid:
                self._grid[cell] = set()
            self._grid[cell].add(obj_id)

    def remove(self, obj_id: int) -> None:
        """
        Remove object from spatial hash.

        Args:
            obj_id: Object identifier
        """
        if obj_id not in self._objects:
            return

        # Remove from grid cells
        if obj_id in self._object_cells:
            for cell in self._object_cells[obj_id]:
                if cell in self._grid:
                    self._grid[cell].discard(obj_id)
                    # Clean up empty cells
                    if not self._grid[cell]:
                        del self._grid[cell]
            del self._object_cells[obj_id]

        # Remove object
        del self._objects[obj_id]

    def update(self, obj_id: int, aabb: AABB) -> None:
        """
        Update object's position in spatial hash.

        Args:
            obj_id: Object identifier
            aabb: Object's new axis-aligned bounding box
        """
        # Just re-insert (handles removal automatically)
        self.insert(obj_id, aabb)

    def query_aabb(self, aabb: AABB) -> List[int]:
        """
        Query objects that potentially overlap with AABB.

        Args:
            aabb: Query bounding box

        Returns:
            List of object IDs that might overlap
        """
        # Get cells covered by query AABB
        cells = self._get_cells(aabb)

        # Collect all objects in those cells
        candidates = set()
        for cell in cells:
            if cell in self._grid:
                candidates.update(self._grid[cell])

        # Filter to only objects that actually overlap
        results = []
        for obj_id in candidates:
            if obj_id in self._objects and self._objects[obj_id].overlaps(aabb):
                results.append(obj_id)

        return results

    def query_point(self, x: float, y: float) -> List[int]:
        """
        Query objects that contain point.

        Args:
            x: Point x coordinate
            y: Point y coordinate

        Returns:
            List of object IDs containing the point
        """
        # Get cell containing point
        cell = self._get_cell(x, y)

        if cell not in self._grid:
            return []

        # Check all objects in that cell
        results = []
        for obj_id in self._grid[cell]:
            if obj_id in self._objects and self._objects[obj_id].contains_point(x, y):
                results.append(obj_id)

        return results

    def query_circle(self, center_x: float, center_y: float, radius: float) -> List[int]:
        """
        Query objects that potentially overlap with circle.

        Args:
            center_x: Circle center x
            center_y: Circle center y
            radius: Circle radius

        Returns:
            List of object IDs that might overlap
        """
        # Create AABB for circle
        aabb = AABB(
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius
        )

        # Use AABB query (approximate, returns some false positives)
        return self.query_aabb(aabb)

    def query_radius(self, center_x: float, center_y: float,
                    radius: float, exact: bool = False) -> List[int]:
        """
        Query objects within radius of point.

        Args:
            center_x: Center x coordinate
            center_y: Center y coordinate
            radius: Search radius
            exact: If True, filter results by exact distance

        Returns:
            List of object IDs within radius
        """
        candidates = self.query_circle(center_x, center_y, radius)

        if not exact:
            return candidates

        # Filter by exact distance to object centers
        results = []
        radius_sq = radius * radius

        for obj_id in candidates:
            if obj_id in self._objects:
                aabb = self._objects[obj_id]
                cx, cy = aabb.center()
                dx = cx - center_x
                dy = cy - center_y
                dist_sq = dx * dx + dy * dy

                if dist_sq <= radius_sq:
                    results.append(obj_id)

        return results

    def get_neighbors(self, obj_id: int, radius: Optional[float] = None) -> List[int]:
        """
        Get neighboring objects.

        Args:
            obj_id: Object identifier
            radius: Optional search radius (None = use cell neighbors)

        Returns:
            List of neighboring object IDs (excluding obj_id itself)
        """
        if obj_id not in self._objects:
            return []

        if radius is not None:
            # Use radius query
            aabb = self._objects[obj_id]
            cx, cy = aabb.center()
            neighbors = self.query_circle(cx, cy, radius)
        else:
            # Use cell neighbors
            if obj_id not in self._object_cells:
                return []

            neighbors = set()
            for cell in self._object_cells[obj_id]:
                if cell in self._grid:
                    neighbors.update(self._grid[cell])

        # Remove self
        return [n for n in neighbors if n != obj_id]

    def clear(self) -> None:
        """Clear all objects from spatial hash."""
        self._grid.clear()
        self._objects.clear()
        self._object_cells.clear()

    def get_object_count(self) -> int:
        """Get number of objects in spatial hash."""
        return len(self._objects)

    def get_cell_count(self) -> int:
        """Get number of occupied grid cells."""
        return len(self._grid)

    def get_average_objects_per_cell(self) -> float:
        """Get average number of objects per occupied cell."""
        if not self._grid:
            return 0.0
        total = sum(len(objects) for objects in self._grid.values())
        return total / len(self._grid)

    def _get_cell(self, x: float, y: float) -> Tuple[int, int]:
        """Get grid cell containing point."""
        cell_x = int(math.floor(x * self.inv_cell_size))
        cell_y = int(math.floor(y * self.inv_cell_size))
        return (cell_x, cell_y)

    def _get_cells(self, aabb: AABB) -> Set[Tuple[int, int]]:
        """Get all grid cells covered by AABB."""
        min_cell_x = int(math.floor(aabb.min_x * self.inv_cell_size))
        min_cell_y = int(math.floor(aabb.min_y * self.inv_cell_size))
        max_cell_x = int(math.floor(aabb.max_x * self.inv_cell_size))
        max_cell_y = int(math.floor(aabb.max_y * self.inv_cell_size))

        cells = set()
        for cell_x in range(min_cell_x, max_cell_x + 1):
            for cell_y in range(min_cell_y, max_cell_y + 1):
                cells.add((cell_x, cell_y))

        return cells

    def get_aabb(self, obj_id: int) -> Optional[AABB]:
        """Get object's AABB."""
        return self._objects.get(obj_id)

    def has_object(self, obj_id: int) -> bool:
        """Check if object exists in spatial hash."""
        return obj_id in self._objects


def create_aabb_from_circle(x: float, y: float, radius: float) -> AABB:
    """Create AABB from circle."""
    return AABB(x - radius, y - radius, x + radius, y + radius)


def create_aabb_from_rect(x: float, y: float, width: float, height: float) -> AABB:
    """Create AABB from rectangle (x, y is center)."""
    half_w = width / 2
    half_h = height / 2
    return AABB(x - half_w, y - half_h, x + half_w, y + half_h)


def create_aabb_from_points(points: List[Tuple[float, float]]) -> AABB:
    """Create AABB from list of points."""
    if not points:
        return AABB(0, 0, 0, 0)

    min_x = min(p[0] for p in points)
    min_y = min(p[1] for p in points)
    max_x = max(p[0] for p in points)
    max_y = max(p[1] for p in points)

    return AABB(min_x, min_y, max_x, max_y)
