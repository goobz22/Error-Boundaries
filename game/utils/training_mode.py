"""
Training mode system for martial arts games
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random


class TrainingType(Enum):
    """Types of training exercises"""
    PUNCHING_BAG = "punching_bag"
    SPEED_TRAINING = "speed_training"
    COMBO_PRACTICE = "combo_practice"
    DEFENSE_DRILL = "defense_drill"
    STAMINA_TRAINING = "stamina_training"


@dataclass
class TrainingExercise:
    """Training exercise definition"""
    name: str
    type: TrainingType
    description: str
    duration: float  # Seconds
    stat_bonus: str  # What stat is improved
    bonus_amount: int


class TrainingTarget:
    """Training dummy/bag for practice"""

    def __init__(self, x: float, y: float, training_type: TrainingType):
        self.x = x
        self.y = y
        self.training_type = training_type
        self.health = 100
        self.max_health = 100
        self.hits_taken = 0
        self.active = True

        # Visual
        self.shake_offset = 0.0
        self.damage_flash = 0.0

    def take_hit(self, damage: int) -> Tuple[bool, int]:
        """
        Target takes a hit

        Returns:
            (exercise_complete, score)
        """
        self.hits_taken += 1
        self.health -= damage
        self.shake_offset = 10.0
        self.damage_flash = 0.3

        score = damage * 10

        if self.health <= 0:
            self.health = 0
            self.active = False
            return True, score * 2  # Bonus for completing

        return False, score

    def update(self, dt: float):
        """Update target state"""
        # Decay shake
        if abs(self.shake_offset) > 0:
            self.shake_offset *= 0.85
            if abs(self.shake_offset) < 0.5:
                self.shake_offset = 0.0

        # Decay flash
        if self.damage_flash > 0:
            self.damage_flash -= dt
            if self.damage_flash < 0:
                self.damage_flash = 0

    def reset(self):
        """Reset target"""
        self.health = self.max_health
        self.hits_taken = 0
        self.active = True
        self.shake_offset = 0.0
        self.damage_flash = 0.0


class TrainingMode:
    """Manages training mode exercises"""

    EXERCISES = {
        TrainingType.PUNCHING_BAG: TrainingExercise(
            name="Punching Bag",
            type=TrainingType.PUNCHING_BAG,
            description="Hit the bag 20 times to increase power",
            duration=30.0,
            stat_bonus="damage",
            bonus_amount=5
        ),
        TrainingType.SPEED_TRAINING: TrainingExercise(
            name="Speed Bag",
            type=TrainingType.SPEED_TRAINING,
            description="Land rapid hits to improve speed",
            duration=25.0,
            stat_bonus="attack_speed",
            bonus_amount=10
        ),
        TrainingType.COMBO_PRACTICE: TrainingExercise(
            name="Combo Training",
            type=TrainingType.COMBO_PRACTICE,
            description="Practice combo sequences",
            duration=40.0,
            stat_bonus="combo_damage",
            bonus_amount=15
        ),
        TrainingType.DEFENSE_DRILL: TrainingExercise(
            name="Defense Drill",
            type=TrainingType.DEFENSE_DRILL,
            description="Practice blocking incoming attacks",
            duration=30.0,
            stat_bonus="defense",
            bonus_amount=10
        ),
        TrainingType.STAMINA_TRAINING: TrainingExercise(
            name="Endurance Training",
            type=TrainingType.STAMINA_TRAINING,
            description="Build stamina through continuous movement",
            duration=45.0,
            stat_bonus="stamina",
            bonus_amount=20
        ),
    }

    def __init__(self):
        self.current_exercise: Optional[TrainingType] = None
        self.exercise_timer = 0.0
        self.training_target: Optional[TrainingTarget] = None
        self.total_score = 0
        self.session_bonuses = {}

    def start_exercise(self, exercise_type: TrainingType, target_x: float, target_y: float):
        """Start a training exercise"""
        self.current_exercise = exercise_type
        exercise = self.EXERCISES[exercise_type]
        self.exercise_timer = exercise.duration
        self.training_target = TrainingTarget(target_x, target_y, exercise_type)
        self.total_score = 0

    def update(self, dt: float) -> Optional[str]:
        """
        Update training mode

        Returns:
            Completion message if exercise finished
        """
        if not self.current_exercise:
            return None

        self.exercise_timer -= dt

        if self.training_target:
            self.training_target.update(dt)

        # Check completion
        if self.exercise_timer <= 0 or (self.training_target and not self.training_target.active):
            return self.complete_exercise()

        return None

    def complete_exercise(self) -> str:
        """Complete current exercise and award bonuses"""
        if not self.current_exercise:
            return ""

        exercise = self.EXERCISES[self.current_exercise]

        # Award bonus
        stat = exercise.stat_bonus
        bonus = exercise.bonus_amount

        if stat not in self.session_bonuses:
            self.session_bonuses[stat] = 0
        self.session_bonuses[stat] += bonus

        message = f"{exercise.name} Complete! +{bonus} {stat.replace('_', ' ').title()}"

        # Reset
        self.current_exercise = None
        self.exercise_timer = 0.0
        self.training_target = None

        return message

    def get_bonus(self, stat: str) -> int:
        """Get accumulated bonus for a stat"""
        return self.session_bonuses.get(stat, 0)

    def is_active(self) -> bool:
        """Check if training is active"""
        return self.current_exercise is not None

    def get_exercise_progress(self) -> Tuple[float, str]:
        """Get current exercise progress"""
        if not self.current_exercise:
            return 0.0, ""

        exercise = self.EXERCISES[self.current_exercise]
        time_progress = 1.0 - (self.exercise_timer / exercise.duration)

        if self.training_target:
            target_progress = 1.0 - (self.training_target.health / self.training_target.max_health)
            progress = max(time_progress, target_progress)
        else:
            progress = time_progress

        return progress, f"{int(self.exercise_timer)}s | Score: {self.total_score}"
