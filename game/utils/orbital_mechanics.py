"""
Orbital mechanics utilities for Void Defenders game.
Handles circular orbits, orbital velocity calculations, and planet positioning.
"""

import math
from typing import Tuple


def calculate_orbit_position(
    center_x: float,
    center_y: float,
    radius: float,
    angle: float
) -> Tuple[float, float]:
    """
    Calculate position on circular orbit.

    Args:
        center_x: X coordinate of orbit center
        center_y: Y coordinate of orbit center
        radius: Orbit radius
        angle: Angle in radians (0 = right, increases counter-clockwise)

    Returns:
        (x, y) position on orbit
    """
    x = center_x + radius * math.cos(angle)
    y = center_y + radius * math.sin(angle)
    return (x, y)


def calculate_orbital_velocity(
    center_x: float,
    center_y: float,
    position_x: float,
    position_y: float,
    angular_speed: float
) -> Tuple[float, float]:
    """
    Calculate tangent velocity for circular orbit.

    Args:
        center_x: X coordinate of orbit center
        center_y: Y coordinate of orbit center
        position_x: Current X position
        position_y: Current Y position
        angular_speed: Angular speed in radians per second

    Returns:
        (vx, vy) velocity vector
    """
    # Vector from center to position
    dx = position_x - center_x
    dy = position_y - center_y

    # Radius
    radius = math.sqrt(dx * dx + dy * dy)

    if radius < 0.001:
        return (0.0, 0.0)

    # Tangent velocity (perpendicular to radius)
    # For counter-clockwise rotation: perpendicular = (-dy, dx)
    tangent_x = -dy
    tangent_y = dx

    # Normalize and scale by angular speed * radius
    speed = angular_speed * radius
    vx = (tangent_x / radius) * speed
    vy = (tangent_y / radius) * speed

    return (vx, vy)


def calculate_angle_from_position(
    center_x: float,
    center_y: float,
    position_x: float,
    position_y: float
) -> float:
    """
    Calculate angle of position relative to center.

    Args:
        center_x: X coordinate of center
        center_y: Y coordinate of center
        position_x: Current X position
        position_y: Current Y position

    Returns:
        Angle in radians (0 = right, increases counter-clockwise)
    """
    dx = position_x - center_x
    dy = position_y - center_y
    return math.atan2(dy, dx)


def calculate_distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Calculate distance between two points."""
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)


def normalize_angle(angle: float) -> float:
    """
    Normalize angle to range [-PI, PI].

    Args:
        angle: Angle in radians

    Returns:
        Normalized angle
    """
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


def rotate_vector(vx: float, vy: float, angle: float) -> Tuple[float, float]:
    """
    Rotate a vector by given angle.

    Args:
        vx: Vector X component
        vy: Vector Y component
        angle: Rotation angle in radians

    Returns:
        (vx, vy) rotated vector
    """
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    new_vx = vx * cos_a - vy * sin_a
    new_vy = vx * sin_a + vy * cos_a

    return (new_vx, new_vy)
