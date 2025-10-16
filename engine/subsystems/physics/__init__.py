"""
Physics subsystem for the Error Boundaries engine.
Provides rigid body dynamics, collision detection, and spatial partitioning.
"""

from .physics_world import (
    IPhysicsWorld,
    RigidBodyDef,
    ShapeDef,
    RaycastHit,
    CollisionEvent
)

# Optional pymunk import - only if available
try:
    from .pymunk_physics import PymunkPhysics
    _has_pymunk = True
except ImportError:
    PymunkPhysics = None
    _has_pymunk = False

from .collision import (
    CollisionLayer,
    CollisionType,
    CollisionInfo,
    CollisionFilter,
    CollisionHandler,
    CollisionMatrix,
    create_collision_filter
)
from .spatial_hash import (
    SpatialHash,
    AABB,
    create_aabb_from_circle,
    create_aabb_from_rect,
    create_aabb_from_points
)

__all__ = [
    # Physics world
    'IPhysicsWorld',
    'RigidBodyDef',
    'ShapeDef',
    'RaycastHit',
    'CollisionEvent',
    'PymunkPhysics',

    # Collision
    'CollisionLayer',
    'CollisionType',
    'CollisionInfo',
    'CollisionFilter',
    'CollisionHandler',
    'CollisionMatrix',
    'create_collision_filter',

    # Spatial
    'SpatialHash',
    'AABB',
    'create_aabb_from_circle',
    'create_aabb_from_rect',
    'create_aabb_from_points',
]
