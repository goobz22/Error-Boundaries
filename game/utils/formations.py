"""
Enemy formation patterns for space shooter games.
"""

from typing import List, Tuple, Callable
import math


class Formation:
    """Base class for enemy formations."""

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """
        Get positions for enemies in formation.

        Args:
            center_x: Formation center X
            center_y: Formation center Y
            count: Number of enemies
            spacing: Distance between enemies

        Returns:
            List of (x, y) positions
        """
        raise NotImplementedError


class LineFormation(Formation):
    """Horizontal or vertical line formation."""

    def __init__(self, horizontal: bool = True):
        """
        Initialize line formation.

        Args:
            horizontal: True for horizontal, False for vertical
        """
        self.horizontal = horizontal

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """Get positions in a line."""
        positions = []
        offset = -(count - 1) * spacing / 2.0

        for i in range(count):
            if self.horizontal:
                x = center_x + offset + i * spacing
                y = center_y
            else:
                x = center_x
                y = center_y + offset + i * spacing
            positions.append((x, y))

        return positions


class VFormation(Formation):
    """V-shaped formation."""

    def __init__(self, angle: float = 45.0):
        """
        Initialize V formation.

        Args:
            angle: Angle of V in degrees
        """
        self.angle = angle

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """Get positions in V shape."""
        positions = []
        half = count // 2
        angle_rad = math.radians(self.angle)

        # Center position
        if count % 2 == 1:
            positions.append((center_x, center_y))

        # Left side
        for i in range(1, half + 1):
            x = center_x - i * spacing * math.cos(angle_rad)
            y = center_y + i * spacing * math.sin(angle_rad)
            positions.append((x, y))

        # Right side
        for i in range(1, half + 1):
            x = center_x + i * spacing * math.cos(angle_rad)
            y = center_y + i * spacing * math.sin(angle_rad)
            positions.append((x, y))

        return positions


class CircleFormation(Formation):
    """Circular formation."""

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """Get positions in a circle."""
        positions = []
        radius = spacing * count / (2 * math.pi)

        for i in range(count):
            angle = (2 * math.pi * i) / count
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            positions.append((x, y))

        return positions


class GridFormation(Formation):
    """Grid formation."""

    def __init__(self, columns: int = 5):
        """
        Initialize grid formation.

        Args:
            columns: Number of columns in grid
        """
        self.columns = columns

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """Get positions in a grid."""
        positions = []
        rows = (count + self.columns - 1) // self.columns

        start_x = center_x - (self.columns - 1) * spacing / 2.0
        start_y = center_y - (rows - 1) * spacing / 2.0

        for i in range(count):
            row = i // self.columns
            col = i % self.columns
            x = start_x + col * spacing
            y = start_y + row * spacing
            positions.append((x, y))

        return positions


class WaveFormation(Formation):
    """Sine wave formation."""

    def __init__(self, amplitude: float = 100.0, frequency: float = 1.0):
        """
        Initialize wave formation.

        Args:
            amplitude: Wave amplitude
            frequency: Wave frequency
        """
        self.amplitude = amplitude
        self.frequency = frequency

    def get_positions(
        self,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0
    ) -> List[Tuple[float, float]]:
        """Get positions in sine wave."""
        positions = []
        offset = -(count - 1) * spacing / 2.0

        for i in range(count):
            x = center_x + offset + i * spacing
            y = center_y + self.amplitude * math.sin(
                self.frequency * 2 * math.pi * i / count
            )
            positions.append((x, y))

        return positions


class FormationSpawner:
    """Manages spawning enemies in formations."""

    def __init__(self):
        """Initialize formation spawner."""
        self.formations = {
            'line': LineFormation(horizontal=True),
            'vline': LineFormation(horizontal=False),
            'v': VFormation(45.0),
            'circle': CircleFormation(),
            'grid': GridFormation(5),
            'wave': WaveFormation()
        }

    def spawn_formation(
        self,
        formation_name: str,
        center_x: float,
        center_y: float,
        count: int,
        spacing: float = 50.0,
        spawn_callback: Callable[[float, float], None] = None
    ) -> List[Tuple[float, float]]:
        """
        Spawn enemies in a formation.

        Args:
            formation_name: Name of formation to use
            center_x: Formation center X
            center_y: Formation center Y
            count: Number of enemies
            spacing: Distance between enemies
            spawn_callback: Function to call for each position

        Returns:
            List of spawned positions
        """
        formation = self.formations.get(formation_name, self.formations['line'])
        positions = formation.get_positions(center_x, center_y, count, spacing)

        if spawn_callback:
            for x, y in positions:
                spawn_callback(x, y)

        return positions

    def add_formation(self, name: str, formation: Formation):
        """Add a custom formation."""
        self.formations[name] = formation
