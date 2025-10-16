"""
Special move system for beat 'em up games
"""

from typing import Dict, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum


class SpecialMoveType(Enum):
    """Types of special moves"""
    DASH_ATTACK = "dash_attack"
    SPIN_KICK = "spin_kick"
    UPPERCUT = "uppercut"
    GROUND_SLAM = "ground_slam"
    COMBO_BREAKER = "combo_breaker"


@dataclass
class SpecialMove:
    """Definition of a special move"""
    name: str
    move_type: SpecialMoveType
    damage: int
    knockback: float
    range: float
    energy_cost: int
    cooldown: float
    duration: float
    invincible: bool = False  # Whether player is invincible during move


class SpecialMoveManager:
    """Manages special moves and their execution"""

    def __init__(self, max_energy: int = 100):
        self.max_energy = max_energy
        self.current_energy = max_energy
        self.energy_regen_rate = 10.0  # Energy per second

        # Active move tracking
        self.active_move: Optional[SpecialMove] = None
        self.move_timer = 0.0
        self.cooldowns: Dict[SpecialMoveType, float] = {}

        # Define special moves
        self.moves: Dict[SpecialMoveType, SpecialMove] = {
            SpecialMoveType.DASH_ATTACK: SpecialMove(
                name="Dash Attack",
                move_type=SpecialMoveType.DASH_ATTACK,
                damage=25,
                knockback=180.0,
                range=150.0,
                energy_cost=20,
                cooldown=3.0,
                duration=0.5,
                invincible=True
            ),
            SpecialMoveType.SPIN_KICK: SpecialMove(
                name="Spin Kick",
                move_type=SpecialMoveType.SPIN_KICK,
                damage=30,
                knockback=120.0,
                range=80.0,
                energy_cost=25,
                cooldown=4.0,
                duration=0.8,
                invincible=False
            ),
            SpecialMoveType.UPPERCUT: SpecialMove(
                name="Uppercut",
                move_type=SpecialMoveType.UPPERCUT,
                damage=35,
                knockback=250.0,
                range=60.0,
                energy_cost=30,
                cooldown=5.0,
                duration=0.6,
                invincible=False
            ),
            SpecialMoveType.GROUND_SLAM: SpecialMove(
                name="Ground Slam",
                move_type=SpecialMoveType.GROUND_SLAM,
                damage=40,
                knockback=200.0,
                range=100.0,
                energy_cost=35,
                cooldown=6.0,
                duration=1.0,
                invincible=True
            ),
            SpecialMoveType.COMBO_BREAKER: SpecialMove(
                name="Combo Breaker",
                move_type=SpecialMoveType.COMBO_BREAKER,
                damage=15,
                knockback=300.0,
                range=70.0,
                energy_cost=50,
                cooldown=8.0,
                duration=0.3,
                invincible=True
            ),
        }

    def update(self, dt: float):
        """Update cooldowns and energy regeneration"""
        # Regenerate energy
        if self.current_energy < self.max_energy and not self.active_move:
            self.current_energy = min(
                self.max_energy,
                self.current_energy + self.energy_regen_rate * dt
            )

        # Update active move timer
        if self.active_move:
            self.move_timer -= dt
            if self.move_timer <= 0:
                self.active_move = None

        # Update cooldowns
        for move_type in list(self.cooldowns.keys()):
            self.cooldowns[move_type] -= dt
            if self.cooldowns[move_type] <= 0:
                del self.cooldowns[move_type]

    def can_use_move(self, move_type: SpecialMoveType) -> bool:
        """Check if a special move can be used"""
        if self.active_move:
            return False

        move = self.moves.get(move_type)
        if not move:
            return False

        # Check energy
        if self.current_energy < move.energy_cost:
            return False

        # Check cooldown
        if move_type in self.cooldowns:
            return False

        return True

    def use_move(self, move_type: SpecialMoveType) -> Optional[SpecialMove]:
        """
        Attempt to use a special move

        Returns:
            The SpecialMove if successful, None if failed
        """
        if not self.can_use_move(move_type):
            return None

        move = self.moves[move_type]

        # Consume energy
        self.current_energy -= move.energy_cost

        # Set cooldown
        self.cooldowns[move_type] = move.cooldown

        # Activate move
        self.active_move = move
        self.move_timer = move.duration

        return move

    def is_move_active(self) -> bool:
        """Check if a special move is currently active"""
        return self.active_move is not None

    def get_active_move(self) -> Optional[SpecialMove]:
        """Get the currently active move"""
        return self.active_move

    def is_invincible(self) -> bool:
        """Check if player is invincible due to active move"""
        return self.active_move is not None and self.active_move.invincible

    def get_energy_percent(self) -> float:
        """Get energy as percentage (0.0-1.0)"""
        return self.current_energy / self.max_energy

    def add_energy(self, amount: int):
        """Add energy (capped at max)"""
        self.current_energy = min(self.max_energy, self.current_energy + amount)

    def reset(self):
        """Reset special move system"""
        self.current_energy = self.max_energy
        self.active_move = None
        self.move_timer = 0.0
        self.cooldowns.clear()
