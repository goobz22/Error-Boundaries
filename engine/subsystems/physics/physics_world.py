"""
Abstract physics interface for the Error Boundaries engine.
Provides a common interface that can be implemented by different physics backends.
"""

from abc import ABC, abstractmethod
from typing import Tuple, List, Optional, Callable, Any
from dataclasses import dataclass


@dataclass
class RigidBodyDef:
    """Definition for creating a rigid body."""
    position: Tuple[float, float]
    velocity: Tuple[float, float] = (0.0, 0.0)
    mass: float = 1.0
    moment: Optional[float] = None  # None = auto-calculate
    body_type: str = "dynamic"  # "dynamic", "kinematic", "static"
    angle: float = 0.0
    angular_velocity: float = 0.0


@dataclass
class ShapeDef:
    """Definition for creating a collision shape."""
    shape_type: str  # "circle", "box", "polygon", "segment"
    params: dict  # Shape-specific parameters
    friction: float = 0.5
    elasticity: float = 0.5
    density: float = 1.0
    sensor: bool = False
    collision_type: int = 0
    filter_category: int = 0xFFFFFFFF
    filter_mask: int = 0xFFFFFFFF


@dataclass
class RaycastHit:
    """Result of a raycast query."""
    point: Tuple[float, float]
    normal: Tuple[float, float]
    distance: float
    body_id: int
    shape_id: int


@dataclass
class CollisionEvent:
    """Collision event data."""
    body_a: int
    body_b: int
    shape_a: int
    shape_b: int
    point: Tuple[float, float]
    normal: Tuple[float, float]
    impulse: float


class IPhysicsWorld(ABC):
    """Abstract interface for physics simulation."""

    @abstractmethod
    def step(self, dt: float) -> None:
        """
        Advance the physics simulation.

        Args:
            dt: Time step in seconds
        """
        pass

    @abstractmethod
    def create_body(self, body_def: RigidBodyDef) -> int:
        """
        Create a rigid body.

        Args:
            body_def: Body definition

        Returns:
            Body ID
        """
        pass

    @abstractmethod
    def create_shape(self, body_id: int, shape_def: ShapeDef) -> int:
        """
        Create a collision shape attached to a body.

        Args:
            body_id: Body to attach shape to
            shape_def: Shape definition

        Returns:
            Shape ID
        """
        pass

    @abstractmethod
    def destroy_body(self, body_id: int) -> None:
        """
        Destroy a rigid body and all attached shapes.

        Args:
            body_id: Body to destroy
        """
        pass

    @abstractmethod
    def destroy_shape(self, shape_id: int) -> None:
        """
        Destroy a collision shape.

        Args:
            shape_id: Shape to destroy
        """
        pass

    @abstractmethod
    def set_position(self, body_id: int, position: Tuple[float, float]) -> None:
        """Set body position."""
        pass

    @abstractmethod
    def get_position(self, body_id: int) -> Tuple[float, float]:
        """Get body position."""
        pass

    @abstractmethod
    def set_velocity(self, body_id: int, velocity: Tuple[float, float]) -> None:
        """Set body linear velocity."""
        pass

    @abstractmethod
    def get_velocity(self, body_id: int) -> Tuple[float, float]:
        """Get body linear velocity."""
        pass

    @abstractmethod
    def set_angle(self, body_id: int, angle: float) -> None:
        """Set body rotation angle in radians."""
        pass

    @abstractmethod
    def get_angle(self, body_id: int) -> float:
        """Get body rotation angle in radians."""
        pass

    @abstractmethod
    def set_angular_velocity(self, body_id: int, angular_velocity: float) -> None:
        """Set body angular velocity."""
        pass

    @abstractmethod
    def get_angular_velocity(self, body_id: int) -> float:
        """Get body angular velocity."""
        pass

    @abstractmethod
    def apply_force(self, body_id: int, force: Tuple[float, float],
                   point: Optional[Tuple[float, float]] = None) -> None:
        """
        Apply force to a body.

        Args:
            body_id: Body to apply force to
            force: Force vector
            point: World point to apply force at (None = center of mass)
        """
        pass

    @abstractmethod
    def apply_impulse(self, body_id: int, impulse: Tuple[float, float],
                     point: Optional[Tuple[float, float]] = None) -> None:
        """
        Apply impulse to a body.

        Args:
            body_id: Body to apply impulse to
            impulse: Impulse vector
            point: World point to apply impulse at (None = center of mass)
        """
        pass

    @abstractmethod
    def raycast(self, start: Tuple[float, float], end: Tuple[float, float],
               filter_category: int = 0xFFFFFFFF) -> Optional[RaycastHit]:
        """
        Cast a ray and return the first hit.

        Args:
            start: Ray start point
            end: Ray end point
            filter_category: Collision filter

        Returns:
            RaycastHit if hit, None otherwise
        """
        pass

    @abstractmethod
    def query_aabb(self, min_point: Tuple[float, float], max_point: Tuple[float, float]) -> List[int]:
        """
        Query all bodies in an axis-aligned bounding box.

        Args:
            min_point: Minimum corner of AABB
            max_point: Maximum corner of AABB

        Returns:
            List of body IDs
        """
        pass

    @abstractmethod
    def query_circle(self, center: Tuple[float, float], radius: float) -> List[int]:
        """
        Query all bodies in a circle.

        Args:
            center: Circle center
            radius: Circle radius

        Returns:
            List of body IDs
        """
        pass

    @abstractmethod
    def set_gravity(self, gravity: Tuple[float, float]) -> None:
        """Set world gravity."""
        pass

    @abstractmethod
    def get_gravity(self) -> Tuple[float, float]:
        """Get world gravity."""
        pass

    @abstractmethod
    def add_collision_handler(self, type_a: int, type_b: int,
                             begin: Optional[Callable] = None,
                             pre_solve: Optional[Callable] = None,
                             post_solve: Optional[Callable] = None,
                             separate: Optional[Callable] = None) -> None:
        """
        Add collision callbacks between two collision types.

        Args:
            type_a: First collision type
            type_b: Second collision type
            begin: Called when collision begins
            pre_solve: Called before solving collision
            post_solve: Called after solving collision
            separate: Called when collision ends
        """
        pass

    @abstractmethod
    def set_damping(self, body_id: int, linear_damping: float,
                   angular_damping: float) -> None:
        """Set body damping for velocity decay."""
        pass

    @abstractmethod
    def get_body_count(self) -> int:
        """Get number of bodies in the world."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Remove all bodies and shapes from the world."""
        pass
