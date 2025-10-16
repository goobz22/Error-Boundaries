"""
Boss attack patterns for epic boss battles.
Includes movement and shooting patterns.
"""

from typing import List, Tuple, Callable, Optional
from dataclasses import dataclass
from enum import Enum
import math
import random


class PatternType(Enum):
    """Types of boss patterns."""
    CIRCULAR = "circular"
    SPIRAL = "spiral"
    WAVE = "wave"
    CHARGE = "charge"
    BARRAGE = "barrage"
    SWEEPING = "sweeping"


@dataclass
class BossPattern:
    """A boss attack/movement pattern."""
    pattern_type: PatternType
    duration: float
    cooldown: float
    active_timer: float = 0.0
    cooldown_timer: float = 0.0
    is_active: bool = False
    phase: float = 0.0  # Pattern phase/progress

    def start(self):
        """Start the pattern."""
        self.is_active = True
        self.active_timer = 0.0
        self.phase = 0.0

    def stop(self):
        """Stop the pattern."""
        self.is_active = False
        self.cooldown_timer = 0.0

    def update(self, dt: float) -> bool:
        """
        Update pattern state.

        Returns:
            True if pattern is active
        """
        if self.is_active:
            self.active_timer += dt
            self.phase += dt

            if self.active_timer >= self.duration:
                self.is_active = False
                self.cooldown_timer = self.cooldown
                return False
            return True
        else:
            if self.cooldown_timer > 0:
                self.cooldown_timer -= dt
            return False

    def can_activate(self) -> bool:
        """Check if pattern can be activated."""
        return not self.is_active and self.cooldown_timer <= 0


class BossMovementPattern:
    """Generates boss movement based on patterns."""

    @staticmethod
    def circular_movement(
        center_x: float,
        center_y: float,
        radius: float,
        speed: float,
        phase: float
    ) -> Tuple[float, float]:
        """
        Circular movement pattern.

        Returns:
            (target_x, target_y)
        """
        angle = speed * phase
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        return (x, y)

    @staticmethod
    def wave_movement(
        start_x: float,
        center_y: float,
        amplitude: float,
        frequency: float,
        speed: float,
        phase: float
    ) -> Tuple[float, float]:
        """
        Sine wave movement pattern.

        Returns:
            (target_x, target_y)
        """
        x = start_x - speed * phase
        y = center_y + amplitude * math.sin(frequency * phase)
        return (x, y)

    @staticmethod
    def figure_eight_movement(
        center_x: float,
        center_y: float,
        width: float,
        height: float,
        speed: float,
        phase: float
    ) -> Tuple[float, float]:
        """
        Figure-8 movement pattern.

        Returns:
            (target_x, target_y)
        """
        t = speed * phase
        x = center_x + width * math.sin(t)
        y = center_y + height * math.sin(2 * t)
        return (x, y)


class BossAttackPattern:
    """Generates boss attack patterns."""

    @staticmethod
    def circular_barrage(
        center_x: float,
        center_y: float,
        shot_count: int,
        rotation: float = 0.0
    ) -> List[float]:
        """
        Circular bullet pattern.

        Args:
            center_x: Center X position
            center_y: Center Y position
            shot_count: Number of shots
            rotation: Rotation offset in radians

        Returns:
            List of angles in degrees
        """
        angles = []
        step = 360.0 / shot_count

        for i in range(shot_count):
            angle = step * i + math.degrees(rotation)
            angles.append(angle)

        return angles

    @staticmethod
    def spiral_barrage(
        shot_count: int,
        rotations: int,
        start_rotation: float = 0.0
    ) -> List[float]:
        """
        Spiral bullet pattern.

        Returns:
            List of angles in degrees
        """
        angles = []
        step = (360.0 * rotations) / shot_count

        for i in range(shot_count):
            angle = step * i + start_rotation
            angles.append(angle)

        return angles

    @staticmethod
    def spread_barrage(
        center_angle: float,
        spread: float,
        shot_count: int
    ) -> List[float]:
        """
        Spread pattern in a cone.

        Returns:
            List of angles in degrees
        """
        angles = []
        step = spread / (shot_count - 1) if shot_count > 1 else 0
        start = center_angle - spread / 2

        for i in range(shot_count):
            angles.append(start + step * i)

        return angles

    @staticmethod
    def aimed_spread(
        boss_x: float,
        boss_y: float,
        target_x: float,
        target_y: float,
        spread: float,
        shot_count: int
    ) -> List[float]:
        """
        Spread pattern aimed at target.

        Returns:
            List of angles in degrees
        """
        # Calculate angle to target
        dx = target_x - boss_x
        dy = target_y - boss_y
        base_angle = math.degrees(math.atan2(-dy, dx))

        return BossAttackPattern.spread_barrage(base_angle, spread, shot_count)


class BossPhaseManager:
    """Manages boss phases and pattern sequences."""

    def __init__(self):
        """Initialize phase manager."""
        self.phases: List[BossPhase] = []
        self.current_phase: int = 0
        self.phase_change_callbacks: List[Callable[[int], None]] = []

    def add_phase(
        self,
        health_threshold: float,
        patterns: List[BossPattern],
        pattern_sequence: Optional[List[int]] = None
    ) -> 'BossPhase':
        """
        Add a boss phase.

        Args:
            health_threshold: HP ratio to trigger phase (0-1)
            patterns: Available patterns for this phase
            pattern_sequence: Optional sequence of pattern indices

        Returns:
            Created BossPhase
        """
        phase = BossPhase(
            health_threshold=health_threshold,
            patterns=patterns,
            pattern_sequence=pattern_sequence
        )
        self.phases.append(phase)
        return phase

    def update(self, dt: float, boss_health_ratio: float):
        """Update current phase based on health."""
        # Check for phase transitions
        for i, phase in enumerate(self.phases):
            if boss_health_ratio <= phase.health_threshold and i > self.current_phase:
                self.current_phase = i
                # Trigger callbacks
                for callback in self.phase_change_callbacks:
                    callback(i)
                break

        # Update current phase
        if self.current_phase < len(self.phases):
            self.phases[self.current_phase].update(dt)

    def get_current_phase(self) -> Optional['BossPhase']:
        """Get current active phase."""
        if self.current_phase < len(self.phases):
            return self.phases[self.current_phase]
        return None

    def on_phase_change(self, callback: Callable[[int], None]):
        """Register phase change callback."""
        self.phase_change_callbacks.append(callback)


@dataclass
class BossPhase:
    """A single boss phase with patterns."""
    health_threshold: float  # HP ratio to activate (0-1)
    patterns: List[BossPattern]
    pattern_sequence: Optional[List[int]] = None
    current_pattern_index: int = 0
    sequence_position: int = 0

    def update(self, dt: float):
        """Update phase patterns."""
        # Update all patterns
        for pattern in self.patterns:
            pattern.update(dt)

    def get_next_pattern(self) -> Optional[BossPattern]:
        """Get next pattern to activate."""
        if self.pattern_sequence:
            # Use sequence
            if self.sequence_position < len(self.pattern_sequence):
                pattern_idx = self.pattern_sequence[self.sequence_position]
                if pattern_idx < len(self.patterns):
                    pattern = self.patterns[pattern_idx]
                    if pattern.can_activate():
                        self.sequence_position += 1
                        if self.sequence_position >= len(self.pattern_sequence):
                            self.sequence_position = 0  # Loop sequence
                        return pattern
        else:
            # Random pattern selection
            available = [p for p in self.patterns if p.can_activate()]
            if available:
                return random.choice(available)

        return None

    def get_active_pattern(self) -> Optional[BossPattern]:
        """Get currently active pattern."""
        for pattern in self.patterns:
            if pattern.is_active:
                return pattern
        return None


def create_basic_boss_phases() -> BossPhaseManager:
    """Create a basic boss with 3 phases."""
    manager = BossPhaseManager()

    # Phase 1 (100% - 66% HP) - Basic patterns
    phase1_patterns = [
        BossPattern(PatternType.CIRCULAR, duration=3.0, cooldown=2.0),
        BossPattern(PatternType.WAVE, duration=2.0, cooldown=1.5)
    ]
    manager.add_phase(1.0, phase1_patterns)

    # Phase 2 (66% - 33% HP) - More aggressive
    phase2_patterns = [
        BossPattern(PatternType.SPIRAL, duration=4.0, cooldown=2.0),
        BossPattern(PatternType.BARRAGE, duration=2.0, cooldown=1.0),
        BossPattern(PatternType.WAVE, duration=2.5, cooldown=1.0)
    ]
    manager.add_phase(0.66, phase2_patterns)

    # Phase 3 (33% - 0% HP) - Desperate
    phase3_patterns = [
        BossPattern(PatternType.SPIRAL, duration=5.0, cooldown=1.0),
        BossPattern(PatternType.BARRAGE, duration=3.0, cooldown=0.5),
        BossPattern(PatternType.CHARGE, duration=1.5, cooldown=2.0)
    ]
    manager.add_phase(0.33, phase3_patterns)

    return manager
