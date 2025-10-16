"""
Collision handling utilities for the Error Boundaries engine.
Provides collision detection, filtering, and response helpers.
"""

from typing import Dict, Set, Callable, Optional, Tuple, List
from dataclasses import dataclass, field
from enum import IntFlag, auto


class CollisionLayer(IntFlag):
    """Collision layer flags for filtering."""
    NONE = 0
    DEFAULT = auto()
    PLAYER = auto()
    ENEMY = auto()
    PROJECTILE = auto()
    BOUNDARY = auto()
    TRIGGER = auto()
    TERRAIN = auto()
    ALL = 0xFFFFFFFF


class CollisionType:
    """Collision type identifiers."""
    DEFAULT = 0
    PLAYER = 1
    ENEMY = 2
    PROJECTILE = 3
    BOUNDARY = 4
    TRIGGER = 5
    TERRAIN = 6


@dataclass
class CollisionInfo:
    """Information about a collision."""
    entity_a: int
    entity_b: int
    point: Tuple[float, float]
    normal: Tuple[float, float]
    depth: float
    impulse: float = 0.0


@dataclass
class CollisionFilter:
    """Collision filtering configuration."""
    category: int = CollisionLayer.DEFAULT
    mask: int = CollisionLayer.ALL
    group: int = 0  # Shapes in same group don't collide if group is negative

    def collides_with(self, other: 'CollisionFilter') -> bool:
        """Check if this filter collides with another."""
        # Group filter
        if self.group != 0 and self.group == other.group:
            return self.group > 0  # Positive groups collide, negative don't

        # Category/mask filter
        return (self.category & other.mask) != 0 and (other.category & self.mask) != 0


class CollisionHandler:
    """Manages collision callbacks and events."""

    def __init__(self):
        """Initialize collision handler."""
        self._begin_callbacks: Dict[Tuple[int, int], List[Callable]] = {}
        self._end_callbacks: Dict[Tuple[int, int], List[Callable]] = {}
        self._pre_solve_callbacks: Dict[Tuple[int, int], List[Callable]] = {}
        self._post_solve_callbacks: Dict[Tuple[int, int], List[Callable]] = {}

        # Track active collisions
        self._active_collisions: Set[Tuple[int, int]] = set()

        # Collision event queue
        self.collision_events: List[CollisionInfo] = []

    def add_begin_callback(self, type_a: int, type_b: int,
                          callback: Callable[[CollisionInfo], bool]) -> None:
        """
        Add callback for when collision begins.

        Args:
            type_a: First collision type
            type_b: Second collision type
            callback: Function called when collision starts. Return False to ignore collision.
        """
        key = self._make_key(type_a, type_b)
        if key not in self._begin_callbacks:
            self._begin_callbacks[key] = []
        self._begin_callbacks[key].append(callback)

    def add_end_callback(self, type_a: int, type_b: int,
                        callback: Callable[[CollisionInfo], None]) -> None:
        """
        Add callback for when collision ends.

        Args:
            type_a: First collision type
            type_b: Second collision type
            callback: Function called when collision ends
        """
        key = self._make_key(type_a, type_b)
        if key not in self._end_callbacks:
            self._end_callbacks[key] = []
        self._end_callbacks[key].append(callback)

    def add_pre_solve_callback(self, type_a: int, type_b: int,
                              callback: Callable[[CollisionInfo], bool]) -> None:
        """
        Add callback before collision is solved.

        Args:
            type_a: First collision type
            type_b: Second collision type
            callback: Function called before solving. Return False to ignore collision.
        """
        key = self._make_key(type_a, type_b)
        if key not in self._pre_solve_callbacks:
            self._pre_solve_callbacks[key] = []
        self._pre_solve_callbacks[key].append(callback)

    def add_post_solve_callback(self, type_a: int, type_b: int,
                               callback: Callable[[CollisionInfo], None]) -> None:
        """
        Add callback after collision is solved.

        Args:
            type_a: First collision type
            type_b: Second collision type
            callback: Function called after solving
        """
        key = self._make_key(type_a, type_b)
        if key not in self._post_solve_callbacks:
            self._post_solve_callbacks[key] = []
        self._post_solve_callbacks[key].append(callback)

    def on_collision_begin(self, type_a: int, type_b: int,
                          collision: CollisionInfo) -> bool:
        """
        Handle collision begin event.

        Returns:
            True to process collision, False to ignore
        """
        key = self._make_key(type_a, type_b)

        # Add to active collisions
        pair = (collision.entity_a, collision.entity_b)
        self._active_collisions.add(pair)

        # Call callbacks
        if key in self._begin_callbacks:
            for callback in self._begin_callbacks[key]:
                if not callback(collision):
                    return False

        # Add to event queue
        self.collision_events.append(collision)
        return True

    def on_collision_end(self, type_a: int, type_b: int,
                        collision: CollisionInfo) -> None:
        """Handle collision end event."""
        key = self._make_key(type_a, type_b)

        # Remove from active collisions
        pair = (collision.entity_a, collision.entity_b)
        self._active_collisions.discard(pair)

        # Call callbacks
        if key in self._end_callbacks:
            for callback in self._end_callbacks[key]:
                callback(collision)

    def on_pre_solve(self, type_a: int, type_b: int,
                    collision: CollisionInfo) -> bool:
        """
        Handle pre-solve event.

        Returns:
            True to process collision, False to ignore
        """
        key = self._make_key(type_a, type_b)

        if key in self._pre_solve_callbacks:
            for callback in self._pre_solve_callbacks[key]:
                if not callback(collision):
                    return False

        return True

    def on_post_solve(self, type_a: int, type_b: int,
                     collision: CollisionInfo) -> None:
        """Handle post-solve event."""
        key = self._make_key(type_a, type_b)

        if key in self._post_solve_callbacks:
            for callback in self._post_solve_callbacks[key]:
                callback(collision)

    def is_colliding(self, entity_a: int, entity_b: int) -> bool:
        """Check if two entities are currently colliding."""
        pair1 = (entity_a, entity_b)
        pair2 = (entity_b, entity_a)
        return pair1 in self._active_collisions or pair2 in self._active_collisions

    def clear_events(self) -> None:
        """Clear collision event queue."""
        self.collision_events.clear()

    def clear_callbacks(self) -> None:
        """Clear all callbacks."""
        self._begin_callbacks.clear()
        self._end_callbacks.clear()
        self._pre_solve_callbacks.clear()
        self._post_solve_callbacks.clear()

    @staticmethod
    def _make_key(type_a: int, type_b: int) -> Tuple[int, int]:
        """Create normalized key for collision type pair."""
        return (min(type_a, type_b), max(type_a, type_b))


class CollisionMatrix:
    """Manages which collision types can collide with each other."""

    def __init__(self):
        """Initialize collision matrix."""
        self._matrix: Dict[Tuple[int, int], bool] = {}

        # Default: everything collides with everything
        self._default_collides = True

    def set_collision(self, type_a: int, type_b: int, collides: bool) -> None:
        """
        Set whether two collision types can collide.

        Args:
            type_a: First collision type
            type_b: Second collision type
            collides: True if they can collide
        """
        key = self._make_key(type_a, type_b)
        self._matrix[key] = collides

    def can_collide(self, type_a: int, type_b: int) -> bool:
        """Check if two collision types can collide."""
        key = self._make_key(type_a, type_b)
        return self._matrix.get(key, self._default_collides)

    def set_default_collision(self, collides: bool) -> None:
        """Set default collision behavior for unspecified pairs."""
        self._default_collides = collides

    def disable_collision(self, type_a: int, type_b: int) -> None:
        """Disable collision between two types."""
        self.set_collision(type_a, type_b, False)

    def enable_collision(self, type_a: int, type_b: int) -> None:
        """Enable collision between two types."""
        self.set_collision(type_a, type_b, True)

    def clear(self) -> None:
        """Clear all collision rules."""
        self._matrix.clear()

    @staticmethod
    def _make_key(type_a: int, type_b: int) -> Tuple[int, int]:
        """Create normalized key for collision type pair."""
        return (min(type_a, type_b), max(type_a, type_b))


def create_collision_filter(category: CollisionLayer,
                           collides_with: CollisionLayer,
                           group: int = 0) -> CollisionFilter:
    """
    Create a collision filter.

    Args:
        category: What category this object is in
        collides_with: What categories this object collides with
        group: Collision group (0 = no group)

    Returns:
        CollisionFilter instance
    """
    return CollisionFilter(category=category, mask=collides_with, group=group)
