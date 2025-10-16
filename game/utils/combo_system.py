"""
Combo system for tracking attack sequences and damage multipliers
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time


class AttackType(Enum):
    """Types of attacks that can be chained"""
    PUNCH = "punch"
    KICK = "kick"
    JUMP_ATTACK = "jump_attack"
    SPECIAL = "special"


@dataclass
class ComboMove:
    """A single move in a combo sequence"""
    attack_type: AttackType
    damage: int
    knockback: float
    animation_duration: float


@dataclass
class ComboSequence:
    """A defined combo sequence with name and moves"""
    name: str
    moves: List[AttackType]
    damage_multiplier: float
    final_move_damage: int
    final_move_knockback: float


class ComboTracker:
    """Tracks player combo progress and calculates damage bonuses"""

    def __init__(self):
        self.current_combo: List[AttackType] = []
        self.combo_count = 0
        self.last_hit_time = 0.0
        self.combo_timeout = 1.5  # Seconds before combo resets
        self.damage_multiplier = 1.0

        # Define combo sequences
        self.combos: List[ComboSequence] = [
            ComboSequence(
                name="Jab Combo",
                moves=[AttackType.PUNCH, AttackType.PUNCH, AttackType.PUNCH],
                damage_multiplier=1.5,
                final_move_damage=25,
                final_move_knockback=150.0
            ),
            ComboSequence(
                name="Mix Strike",
                moves=[AttackType.PUNCH, AttackType.KICK],
                damage_multiplier=1.3,
                final_move_damage=20,
                final_move_knockback=100.0
            ),
            ComboSequence(
                name="Launch Combo",
                moves=[AttackType.PUNCH, AttackType.PUNCH, AttackType.KICK],
                damage_multiplier=1.6,
                final_move_damage=30,
                final_move_knockback=200.0
            ),
            ComboSequence(
                name="Aerial Assault",
                moves=[AttackType.JUMP_ATTACK, AttackType.PUNCH, AttackType.KICK],
                damage_multiplier=1.8,
                final_move_damage=35,
                final_move_knockback=250.0
            ),
        ]

    def add_attack(self, attack_type: AttackType) -> Tuple[bool, Optional[ComboSequence], int]:
        """
        Add an attack to the combo chain

        Returns:
            (combo_completed, combo_sequence, damage)
        """
        current_time = time.time()

        # Reset if too much time passed
        if current_time - self.last_hit_time > self.combo_timeout:
            self.reset()

        self.last_hit_time = current_time
        self.current_combo.append(attack_type)
        self.combo_count += 1

        # Check if any combo sequence matches
        for combo_seq in self.combos:
            if len(self.current_combo) == len(combo_seq.moves):
                # Check if sequence matches
                if self.current_combo == combo_seq.moves:
                    damage = combo_seq.final_move_damage
                    self.damage_multiplier = combo_seq.damage_multiplier
                    self.reset()  # Reset after completing combo
                    return True, combo_seq, damage

        # Check if current combo is a prefix of any combo
        is_valid_prefix = False
        for combo_seq in self.combos:
            if len(self.current_combo) < len(combo_seq.moves):
                if combo_seq.moves[:len(self.current_combo)] == self.current_combo:
                    is_valid_prefix = True
                    break

        # If not a valid prefix, reset
        if not is_valid_prefix:
            base_damage = self._get_base_damage(attack_type)
            self.reset()
            return False, None, base_damage

        # Valid prefix, return base damage
        base_damage = self._get_base_damage(attack_type)
        return False, None, base_damage

    def _get_base_damage(self, attack_type: AttackType) -> int:
        """Get base damage for an attack type"""
        damage_map = {
            AttackType.PUNCH: 10,
            AttackType.KICK: 15,
            AttackType.JUMP_ATTACK: 20,
            AttackType.SPECIAL: 25
        }
        return int(damage_map.get(attack_type, 10) * self.damage_multiplier)

    def reset(self):
        """Reset combo tracking"""
        self.current_combo = []
        self.combo_count = 0
        self.damage_multiplier = 1.0

    def get_combo_count(self) -> int:
        """Get current combo count"""
        return self.combo_count

    def get_multiplier(self) -> float:
        """Get current damage multiplier"""
        return self.damage_multiplier

    def get_current_sequence(self) -> List[AttackType]:
        """Get current combo sequence"""
        return self.current_combo.copy()
