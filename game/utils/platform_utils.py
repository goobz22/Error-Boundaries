"""
Platform game utilities for collision detection and physics
"""

from typing import Tuple, Optional


def check_platform_collision(
    x: float, y: float, width: float, height: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float
) -> bool:
    """
    Check if entity collides with platform.

    Args:
        x, y: Entity position (top-left)
        width, height: Entity size
        plat_x, plat_y: Platform position (top-left)
        plat_width, plat_height: Platform size

    Returns:
        True if collision detected
    """
    return (x < plat_x + plat_width and
            x + width > plat_x and
            y < plat_y + plat_height and
            y + height > plat_y)


def check_platform_landing(
    x: float, y: float, width: float, height: float, vy: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float,
    threshold: float = 10.0
) -> bool:
    """
    Check if entity is landing on top of platform (moving downward).

    Args:
        x, y: Entity position (top-left)
        width, height: Entity size
        vy: Vertical velocity
        plat_x, plat_y: Platform position (top-left)
        plat_width, plat_height: Platform size
        threshold: How close to top to consider landing

    Returns:
        True if landing on platform
    """
    # Must be moving down or stationary
    if vy < 0:
        return False

    # Check horizontal overlap
    if not (x < plat_x + plat_width and x + width > plat_x):
        return False

    # Check if bottom of entity is near top of platform
    entity_bottom = y + height
    dist_to_platform = plat_y - entity_bottom

    return -threshold <= dist_to_platform <= threshold


def check_ladder_at(
    x: float, y: float, width: float, height: float,
    ladder_x: float, ladder_y: float, ladder_width: float, ladder_height: float
) -> bool:
    """
    Check if entity is overlapping with ladder.

    Args:
        x, y: Entity position (top-left)
        width, height: Entity size
        ladder_x, ladder_y: Ladder position (top-left)
        ladder_width, ladder_height: Ladder size

    Returns:
        True if entity overlaps ladder
    """
    # Check if center of entity is within ladder bounds
    center_x = x + width / 2
    center_y = y + height / 2

    return (ladder_x <= center_x <= ladder_x + ladder_width and
            ladder_y <= center_y <= ladder_y + ladder_height)


def apply_gravity(vy: float, gravity: float, dt: float, max_fall_speed: float = 500.0) -> float:
    """
    Apply gravity to vertical velocity.

    Args:
        vy: Current vertical velocity
        gravity: Gravity acceleration
        dt: Delta time
        max_fall_speed: Maximum fall speed (terminal velocity)

    Returns:
        New vertical velocity
    """
    vy += gravity * dt
    return min(vy, max_fall_speed)


def resolve_platform_collision(
    x: float, y: float, width: float, height: float, vy: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float
) -> Tuple[float, float, bool]:
    """
    Resolve collision with platform and update position.

    Args:
        x, y: Entity position (top-left)
        width, height: Entity size
        vy: Vertical velocity
        plat_x, plat_y: Platform position (top-left)
        plat_width, plat_height: Platform size

    Returns:
        Tuple of (new_y, new_vy, on_ground)
    """
    # Check if landing on top
    entity_bottom = y + height
    entity_top = y
    platform_top = plat_y
    platform_bottom = plat_y + plat_height

    # Horizontal overlap check
    if not (x < plat_x + plat_width and x + width > plat_x):
        return y, vy, False

    # Landing on top
    if vy >= 0 and entity_bottom >= platform_top and entity_top < platform_top:
        new_y = platform_top - height
        return new_y, 0.0, True

    # Hitting from below
    if vy < 0 and entity_top <= platform_bottom and entity_bottom > platform_bottom:
        new_y = platform_bottom
        return new_y, 0.0, False

    return y, vy, False
