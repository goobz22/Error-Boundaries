"""
Martial arts move system for fighting games
"""

from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class MoveType(Enum):
    """Types of martial arts moves"""
    PUNCH = "punch"
    KICK = "kick"
    BLOCK = "block"
    ROUNDHOUSE = "roundhouse"
    UPPERCUT = "uppercut"
    SPINNING_KICK = "spinning_kick"
    DRAGON_STRIKE = "dragon_strike"
    TIGER_CLAW = "tiger_claw"


@dataclass
class MartialArtsMove:
    """Definition of a martial arts move"""
    name: str
    move_type: MoveType
    damage: int
    speed: float  # Animation speed multiplier
    range: float
    energy_cost: int
    stamina_cost: int
    knockback: float
    animation_duration: float
    can_counter: bool = False
    breaks_guard: bool = False


class MoveDatabase:
    """Database of martial arts moves"""

    MOVES: Dict[MoveType, MartialArtsMove] = {
        MoveType.PUNCH: MartialArtsMove(
            name="Straight Punch",
            move_type=MoveType.PUNCH,
            damage=10,
            speed=1.5,
            range=50.0,
            energy_cost=0,
            stamina_cost=5,
            knockback=30.0,
            animation_duration=0.3
        ),
        MoveType.KICK: MartialArtsMove(
            name="Front Kick",
            move_type=MoveType.KICK,
            damage=15,
            speed=1.2,
            range=60.0,
            energy_cost=0,
            stamina_cost=8,
            knockback=50.0,
            animation_duration=0.4
        ),
        MoveType.BLOCK: MartialArtsMove(
            name="Defensive Block",
            move_type=MoveType.BLOCK,
            damage=0,
            speed=2.0,
            range=0.0,
            energy_cost=0,
            stamina_cost=3,
            knockback=0.0,
            animation_duration=0.2,
            can_counter=True
        ),
        MoveType.ROUNDHOUSE: MartialArtsMove(
            name="Roundhouse Kick",
            move_type=MoveType.ROUNDHOUSE,
            damage=25,
            speed=1.0,
            range=70.0,
            energy_cost=20,
            stamina_cost=15,
            knockback=100.0,
            animation_duration=0.6,
            breaks_guard=True
        ),
        MoveType.UPPERCUT: MartialArtsMove(
            name="Rising Uppercut",
            move_type=MoveType.UPPERCUT,
            damage=30,
            speed=1.3,
            range=55.0,
            energy_cost=25,
            stamina_cost=12,
            knockback=150.0,
            animation_duration=0.5
        ),
        MoveType.SPINNING_KICK: MartialArtsMove(
            name="Spinning Kick",
            move_type=MoveType.SPINNING_KICK,
            damage=35,
            speed=0.9,
            range=80.0,
            energy_cost=30,
            stamina_cost=20,
            knockback=120.0,
            animation_duration=0.7,
            breaks_guard=True
        ),
        MoveType.DRAGON_STRIKE: MartialArtsMove(
            name="Dragon Strike",
            move_type=MoveType.DRAGON_STRIKE,
            damage=50,
            speed=1.5,
            range=90.0,
            energy_cost=50,
            stamina_cost=25,
            knockback=200.0,
            animation_duration=0.8,
            breaks_guard=True
        ),
        MoveType.TIGER_CLAW: MartialArtsMove(
            name="Tiger Claw",
            move_type=MoveType.TIGER_CLAW,
            damage=45,
            speed=1.4,
            range=65.0,
            energy_cost=40,
            stamina_cost=22,
            knockback=180.0,
            animation_duration=0.6,
            can_counter=True
        ),
    }

    @classmethod
    def get_move(cls, move_type: MoveType) -> Optional[MartialArtsMove]:
        """Get move definition"""
        return cls.MOVES.get(move_type)


class FighterStats:
    """Fighter statistics and resources"""

    def __init__(self, max_health: int = 100, max_stamina: int = 100, max_energy: int = 100):
        self.max_health = max_health
        self.max_stamina = max_stamina
        self.max_energy = max_energy

        self.health = max_health
        self.stamina = max_stamina
        self.energy = 0  # Builds up during fight

        # Regeneration rates
        self.stamina_regen = 15.0  # Per second
        self.energy_gain_on_hit = 10
        self.energy_gain_on_damage = 5

        # State
        self.is_blocking = False
        self.is_stunned = False
        self.stun_timer = 0.0

    def update(self, dt: float):
        """Update stats"""
        # Regenerate stamina
        if not self.is_blocking and self.stamina < self.max_stamina:
            self.stamina = min(self.max_stamina, self.stamina + self.stamina_regen * dt)

        # Update stun
        if self.is_stunned:
            self.stun_timer -= dt
            if self.stun_timer <= 0:
                self.is_stunned = False

    def can_afford(self, stamina_cost: int, energy_cost: int) -> bool:
        """Check if fighter can afford move"""
        return self.stamina >= stamina_cost and self.energy >= energy_cost

    def use_move(self, move: MartialArtsMove) -> bool:
        """Use a move, consuming resources"""
        if not self.can_afford(move.stamina_cost, move.energy_cost):
            return False

        self.stamina -= move.stamina_cost
        self.energy -= move.energy_cost
        return True

    def take_damage(self, damage: int):
        """Take damage and gain energy"""
        self.health -= damage
        self.energy = min(self.max_energy, self.energy + self.energy_gain_on_damage)

    def deal_damage(self):
        """Called when dealing damage to gain energy"""
        self.energy = min(self.max_energy, self.energy + self.energy_gain_on_hit)

    def start_block(self):
        """Start blocking"""
        self.is_blocking = True

    def end_block(self):
        """End blocking"""
        self.is_blocking = False

    def stun(self, duration: float):
        """Stun the fighter"""
        self.is_stunned = True
        self.stun_timer = duration

    def is_alive(self) -> bool:
        """Check if fighter is alive"""
        return self.health > 0
