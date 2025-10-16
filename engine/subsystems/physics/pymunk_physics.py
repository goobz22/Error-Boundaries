"""
Pymunk physics implementation for the Error Boundaries engine.
Integrates with the ECS to synchronize PhysicsBody components.
"""

import pymunk
from pymunk.vec2d import Vec2d
from typing import Dict, Optional, Tuple, List, Callable, Any
import math

from .physics_world import (
    IPhysicsWorld, RigidBodyDef, ShapeDef, RaycastHit, CollisionEvent
)


class PymunkPhysics(IPhysicsWorld):
    """Pymunk-based physics implementation."""

    def __init__(self, gravity: Tuple[float, float] = (0.0, 0.0),
                 iterations: int = 10):
        """
        Initialize Pymunk physics world.

        Args:
            gravity: World gravity vector
            iterations: Number of solver iterations (higher = more accurate)
        """
        self.space = pymunk.Space()
        self.space.gravity = gravity
        self.space.iterations = iterations

        # Body and shape tracking
        self._bodies: Dict[int, pymunk.Body] = {}
        self._shapes: Dict[int, pymunk.Shape] = {}
        self._body_id_counter = 1
        self._shape_id_counter = 1

        # Reverse lookups
        self._body_to_id: Dict[pymunk.Body, int] = {}
        self._shape_to_id: Dict[pymunk.Shape, int] = {}

        # Collision handlers
        self._collision_handlers: Dict[Tuple[int, int], Any] = {}

        # Collision events (for ECS integration)
        self.collision_events: List[CollisionEvent] = []

    def step(self, dt: float) -> None:
        """Advance the physics simulation."""
        self.collision_events.clear()
        self.space.step(dt)

    def create_body(self, body_def: RigidBodyDef) -> int:
        """Create a rigid body."""
        body_id = self._body_id_counter
        self._body_id_counter += 1

        # Create body based on type
        if body_def.body_type == "static":
            body = self.space.static_body
        elif body_def.body_type == "kinematic":
            body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
            body.position = body_def.position
            body.velocity = body_def.velocity
            body.angle = body_def.angle
            body.angular_velocity = body_def.angular_velocity
            self.space.add(body)
        else:  # dynamic
            # Calculate moment if not provided
            moment = body_def.moment if body_def.moment is not None else body_def.mass
            body = pymunk.Body(body_def.mass, moment)
            body.position = body_def.position
            body.velocity = body_def.velocity
            body.angle = body_def.angle
            body.angular_velocity = body_def.angular_velocity
            self.space.add(body)

        # Store body
        self._bodies[body_id] = body
        self._body_to_id[body] = body_id

        # Store body_id as user data
        body.body_id = body_id

        return body_id

    def create_shape(self, body_id: int, shape_def: ShapeDef) -> int:
        """Create a collision shape attached to a body."""
        if body_id not in self._bodies:
            raise ValueError(f"Body {body_id} does not exist")

        body = self._bodies[body_id]
        shape_id = self._shape_id_counter
        self._shape_id_counter += 1

        # Create shape based on type
        shape = None
        params = shape_def.params

        if shape_def.shape_type == "circle":
            radius = params.get("radius", 10.0)
            offset = params.get("offset", (0.0, 0.0))
            shape = pymunk.Circle(body, radius, offset)

        elif shape_def.shape_type == "box":
            width = params.get("width", 20.0)
            height = params.get("height", 20.0)
            offset = params.get("offset", (0.0, 0.0))
            shape = pymunk.Poly.create_box(body, (width, height), radius=0.0)
            shape.body.position = (shape.body.position[0] + offset[0],
                                  shape.body.position[1] + offset[1])

        elif shape_def.shape_type == "polygon":
            vertices = params.get("vertices", [])
            if not vertices:
                raise ValueError("Polygon shape requires 'vertices' parameter")
            shape = pymunk.Poly(body, vertices)

        elif shape_def.shape_type == "segment":
            a = params.get("a", (0.0, 0.0))
            b = params.get("b", (10.0, 0.0))
            radius = params.get("radius", 1.0)
            shape = pymunk.Segment(body, a, b, radius)

        else:
            raise ValueError(f"Unknown shape type: {shape_def.shape_type}")

        # Set shape properties
        shape.friction = shape_def.friction
        shape.elasticity = shape_def.elasticity
        shape.density = shape_def.density
        shape.sensor = shape_def.sensor
        shape.collision_type = shape_def.collision_type
        shape.filter = pymunk.ShapeFilter(
            categories=shape_def.filter_category,
            mask=shape_def.filter_mask
        )

        # Store shape
        self._shapes[shape_id] = shape
        self._shape_to_id[shape] = shape_id
        shape.shape_id = shape_id

        # Add to space
        self.space.add(shape)

        return shape_id

    def destroy_body(self, body_id: int) -> None:
        """Destroy a rigid body and all attached shapes."""
        if body_id not in self._bodies:
            return

        body = self._bodies[body_id]

        # Remove all shapes attached to this body
        shapes_to_remove = []
        for shape_id, shape in self._shapes.items():
            if shape.body == body:
                shapes_to_remove.append(shape_id)

        for shape_id in shapes_to_remove:
            self.destroy_shape(shape_id)

        # Remove body from space
        if body != self.space.static_body and body in self.space.bodies:
            self.space.remove(body)

        # Clean up tracking
        del self._body_to_id[body]
        del self._bodies[body_id]

    def destroy_shape(self, shape_id: int) -> None:
        """Destroy a collision shape."""
        if shape_id not in self._shapes:
            return

        shape = self._shapes[shape_id]

        # Remove from space
        if shape in self.space.shapes:
            self.space.remove(shape)

        # Clean up tracking
        del self._shape_to_id[shape]
        del self._shapes[shape_id]

    def set_position(self, body_id: int, position: Tuple[float, float]) -> None:
        """Set body position."""
        if body_id in self._bodies:
            self._bodies[body_id].position = position

    def get_position(self, body_id: int) -> Tuple[float, float]:
        """Get body position."""
        if body_id in self._bodies:
            pos = self._bodies[body_id].position
            return (pos.x, pos.y)
        return (0.0, 0.0)

    def set_velocity(self, body_id: int, velocity: Tuple[float, float]) -> None:
        """Set body linear velocity."""
        if body_id in self._bodies:
            self._bodies[body_id].velocity = velocity

    def get_velocity(self, body_id: int) -> Tuple[float, float]:
        """Get body linear velocity."""
        if body_id in self._bodies:
            vel = self._bodies[body_id].velocity
            return (vel.x, vel.y)
        return (0.0, 0.0)

    def set_angle(self, body_id: int, angle: float) -> None:
        """Set body rotation angle in radians."""
        if body_id in self._bodies:
            self._bodies[body_id].angle = angle

    def get_angle(self, body_id: int) -> float:
        """Get body rotation angle in radians."""
        if body_id in self._bodies:
            return self._bodies[body_id].angle
        return 0.0

    def set_angular_velocity(self, body_id: int, angular_velocity: float) -> None:
        """Set body angular velocity."""
        if body_id in self._bodies:
            self._bodies[body_id].angular_velocity = angular_velocity

    def get_angular_velocity(self, body_id: int) -> float:
        """Get body angular velocity."""
        if body_id in self._bodies:
            return self._bodies[body_id].angular_velocity
        return 0.0

    def apply_force(self, body_id: int, force: Tuple[float, float],
                   point: Optional[Tuple[float, float]] = None) -> None:
        """Apply force to a body."""
        if body_id in self._bodies:
            body = self._bodies[body_id]
            if point is None:
                body.apply_force_at_world_point(force, body.position)
            else:
                body.apply_force_at_world_point(force, point)

    def apply_impulse(self, body_id: int, impulse: Tuple[float, float],
                     point: Optional[Tuple[float, float]] = None) -> None:
        """Apply impulse to a body."""
        if body_id in self._bodies:
            body = self._bodies[body_id]
            if point is None:
                body.apply_impulse_at_world_point(impulse, body.position)
            else:
                body.apply_impulse_at_world_point(impulse, point)

    def raycast(self, start: Tuple[float, float], end: Tuple[float, float],
               filter_category: int = 0xFFFFFFFF) -> Optional[RaycastHit]:
        """Cast a ray and return the first hit."""
        shape_filter = pymunk.ShapeFilter(mask=filter_category)
        query = self.space.segment_query_first(start, end, 0.0, shape_filter)

        if query is None:
            return None

        # Calculate distance
        dx = query.point.x - start[0]
        dy = query.point.y - start[1]
        distance = math.sqrt(dx * dx + dy * dy)

        # Get IDs
        body_id = self._body_to_id.get(query.shape.body, -1)
        shape_id = self._shape_to_id.get(query.shape, -1)

        return RaycastHit(
            point=(query.point.x, query.point.y),
            normal=(query.normal.x, query.normal.y),
            distance=distance,
            body_id=body_id,
            shape_id=shape_id
        )

    def query_aabb(self, min_point: Tuple[float, float],
                   max_point: Tuple[float, float]) -> List[int]:
        """Query all bodies in an axis-aligned bounding box."""
        bb = pymunk.BB(min_point[0], min_point[1], max_point[0], max_point[1])
        shapes = self.space.bb_query(bb, pymunk.ShapeFilter())

        body_ids = set()
        for shape in shapes:
            body_id = self._body_to_id.get(shape.body, -1)
            if body_id != -1:
                body_ids.add(body_id)

        return list(body_ids)

    def query_circle(self, center: Tuple[float, float], radius: float) -> List[int]:
        """Query all bodies in a circle."""
        shapes = self.space.point_query(center, radius, pymunk.ShapeFilter())

        body_ids = set()
        for query in shapes:
            body_id = self._body_to_id.get(query.shape.body, -1)
            if body_id != -1:
                body_ids.add(body_id)

        return list(body_ids)

    def set_gravity(self, gravity: Tuple[float, float]) -> None:
        """Set world gravity."""
        self.space.gravity = gravity

    def get_gravity(self) -> Tuple[float, float]:
        """Get world gravity."""
        g = self.space.gravity
        return (g.x, g.y)

    def add_collision_handler(self, type_a: int, type_b: int,
                             begin: Optional[Callable] = None,
                             pre_solve: Optional[Callable] = None,
                             post_solve: Optional[Callable] = None,
                             separate: Optional[Callable] = None) -> None:
        """Add collision callbacks between two collision types."""
        handler = self.space.add_collision_handler(type_a, type_b)

        if begin is not None:
            handler.begin = begin
        if pre_solve is not None:
            handler.pre_solve = pre_solve
        if post_solve is not None:
            handler.post_solve = post_solve
        if separate is not None:
            handler.separate = separate

        self._collision_handlers[(type_a, type_b)] = handler

    def set_damping(self, body_id: int, linear_damping: float,
                   angular_damping: float) -> None:
        """Set body damping for velocity decay."""
        if body_id in self._bodies:
            body = self._bodies[body_id]
            # Pymunk uses damping factor (0-1), where 1 = no damping
            body.velocity_func = lambda body, gravity, damping, dt: (
                body.update_velocity(gravity, linear_damping, dt)
            )

    def get_body_count(self) -> int:
        """Get number of bodies in the world."""
        return len(self._bodies)

    def clear(self) -> None:
        """Remove all bodies and shapes from the world."""
        # Clear all bodies
        body_ids = list(self._bodies.keys())
        for body_id in body_ids:
            self.destroy_body(body_id)

        # Clear tracking
        self._bodies.clear()
        self._shapes.clear()
        self._body_to_id.clear()
        self._shape_to_id.clear()
        self._collision_handlers.clear()
        self.collision_events.clear()

    def get_body(self, body_id: int) -> Optional[pymunk.Body]:
        """Get the underlying Pymunk body (for advanced usage)."""
        return self._bodies.get(body_id)

    def get_shape(self, shape_id: int) -> Optional[pymunk.Shape]:
        """Get the underlying Pymunk shape (for advanced usage)."""
        return self._shapes.get(shape_id)

    def sync_to_ecs(self, world, physics_body_component_type):
        """
        Synchronize physics state to ECS PhysicsBody components.

        Args:
            world: ECS world instance
            physics_body_component_type: PhysicsBody component class
        """
        # Get all entities with PhysicsBody components
        for entity_id, (physics_body,) in world.get_components(physics_body_component_type):
            if physics_body.body_id in self._bodies:
                body = self._bodies[physics_body.body_id]
                physics_body.position = (body.position.x, body.position.y)
                physics_body.velocity = (body.velocity.x, body.velocity.y)
                physics_body.angle = body.angle
                physics_body.angular_velocity = body.angular_velocity

    def sync_from_ecs(self, world, physics_body_component_type):
        """
        Synchronize ECS PhysicsBody components to physics state.

        Args:
            world: ECS world instance
            physics_body_component_type: PhysicsBody component class
        """
        for entity_id, (physics_body,) in world.get_components(physics_body_component_type):
            if physics_body.body_id in self._bodies:
                body = self._bodies[physics_body.body_id]

                # Only sync if marked as dirty or kinematic
                if hasattr(physics_body, 'dirty') and physics_body.dirty:
                    body.position = physics_body.position
                    body.velocity = physics_body.velocity
                    body.angle = physics_body.angle
                    body.angular_velocity = physics_body.angular_velocity
                    physics_body.dirty = False
