"""
Belt ranking and progression system for martial arts games
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class BeltRank(Enum):
    """Martial arts belt ranks"""
    WHITE = 0
    YELLOW = 1
    ORANGE = 2
    GREEN = 3
    BLUE = 4
    PURPLE = 5
    BROWN = 6
    BLACK = 7


@dataclass
class BeltRequirements:
    """Requirements to earn a belt"""
    rank: BeltRank
    name: str
    matches_won: int
    total_damage_dealt: int
    perfect_rounds: int  # Rounds won without taking damage
    unlocks_moves: List[str]
    color: Tuple[int, int, int]
    display_name: str


class BeltSystem:
    """Manages belt progression and unlocks"""

    BELT_DATA: Dict[BeltRank, BeltRequirements] = {
        BeltRank.WHITE: BeltRequirements(
            rank=BeltRank.WHITE,
            name="White Belt",
            matches_won=0,
            total_damage_dealt=0,
            perfect_rounds=0,
            unlocks_moves=["punch", "kick", "block"],
            color=(240, 240, 240),
            display_name="白帯 White"
        ),
        BeltRank.YELLOW: BeltRequirements(
            rank=BeltRank.YELLOW,
            name="Yellow Belt",
            matches_won=2,
            total_damage_dealt=300,
            perfect_rounds=1,
            unlocks_moves=["roundhouse"],
            color=(255, 220, 0),
            display_name="黄帯 Yellow"
        ),
        BeltRank.ORANGE: BeltRequirements(
            rank=BeltRank.ORANGE,
            name="Orange Belt",
            matches_won=4,
            total_damage_dealt=600,
            perfect_rounds=2,
            unlocks_moves=["uppercut"],
            color=(255, 140, 0),
            display_name="橙帯 Orange"
        ),
        BeltRank.GREEN: BeltRequirements(
            rank=BeltRank.GREEN,
            name="Green Belt",
            matches_won=6,
            total_damage_dealt=1000,
            perfect_rounds=3,
            unlocks_moves=["spinning_kick"],
            color=(0, 180, 0),
            display_name="緑帯 Green"
        ),
        BeltRank.BLUE: BeltRequirements(
            rank=BeltRank.BLUE,
            name="Blue Belt",
            matches_won=8,
            total_damage_dealt=1500,
            perfect_rounds=4,
            unlocks_moves=["tiger_claw"],
            color=(0, 120, 255),
            display_name="青帯 Blue"
        ),
        BeltRank.PURPLE: BeltRequirements(
            rank=BeltRank.PURPLE,
            name="Purple Belt",
            matches_won=10,
            total_damage_dealt=2000,
            perfect_rounds=5,
            unlocks_moves=["dragon_strike"],
            color=(128, 0, 255),
            display_name="紫帯 Purple"
        ),
        BeltRank.BROWN: BeltRequirements(
            rank=BeltRank.BROWN,
            name="Brown Belt",
            matches_won=12,
            total_damage_dealt=2500,
            perfect_rounds=6,
            unlocks_moves=[],
            color=(139, 69, 19),
            display_name="茶帯 Brown"
        ),
        BeltRank.BLACK: BeltRequirements(
            rank=BeltRank.BLACK,
            name="Black Belt",
            matches_won=15,
            total_damage_dealt=3000,
            perfect_rounds=8,
            unlocks_moves=[],
            color=(20, 20, 20),
            display_name="黒帯 Black"
        ),
    }

    def __init__(self):
        self.current_rank = BeltRank.WHITE
        self.matches_won = 0
        self.total_damage_dealt = 0
        self.perfect_rounds = 0
        self.unlocked_moves: List[str] = ["punch", "kick", "block"]

    def add_match_win(self, damage_dealt: int, was_perfect: bool):
        """Record a match win"""
        self.matches_won += 1
        self.total_damage_dealt += damage_dealt
        if was_perfect:
            self.perfect_rounds += 1

        # Check for rank up
        self.check_rank_up()

    def check_rank_up(self) -> Optional[BeltRank]:
        """Check if player has earned next belt rank"""
        next_rank_value = self.current_rank.value + 1

        if next_rank_value >= len(BeltRank):
            return None  # Already max rank

        next_rank = BeltRank(next_rank_value)
        requirements = self.BELT_DATA[next_rank]

        if (self.matches_won >= requirements.matches_won and
            self.total_damage_dealt >= requirements.total_damage_dealt and
            self.perfect_rounds >= requirements.perfect_rounds):

            # Rank up!
            self.current_rank = next_rank

            # Unlock moves
            for move in requirements.unlocks_moves:
                if move not in self.unlocked_moves:
                    self.unlocked_moves.append(move)

            return next_rank

        return None

    def get_current_belt(self) -> BeltRequirements:
        """Get current belt info"""
        return self.BELT_DATA[self.current_rank]

    def get_next_belt_requirements(self) -> Optional[BeltRequirements]:
        """Get requirements for next belt"""
        next_rank_value = self.current_rank.value + 1
        if next_rank_value >= len(BeltRank):
            return None
        return self.BELT_DATA[BeltRank(next_rank_value)]

    def get_progress_to_next_belt(self) -> Tuple[float, str]:
        """Get progress percentage and description to next belt"""
        next_req = self.get_next_belt_requirements()
        if not next_req:
            return 1.0, "Master Rank Achieved!"

        # Calculate progress for each requirement
        match_progress = min(1.0, self.matches_won / max(1, next_req.matches_won))
        damage_progress = min(1.0, self.total_damage_dealt / max(1, next_req.total_damage_dealt))
        perfect_progress = min(1.0, self.perfect_rounds / max(1, next_req.perfect_rounds))

        # Average progress
        avg_progress = (match_progress + damage_progress + perfect_progress) / 3.0

        # Build description
        desc = f"Wins: {self.matches_won}/{next_req.matches_won} | "
        desc += f"Damage: {self.total_damage_dealt}/{next_req.total_damage_dealt} | "
        desc += f"Perfect: {self.perfect_rounds}/{next_req.perfect_rounds}"

        return avg_progress, desc

    def is_move_unlocked(self, move_name: str) -> bool:
        """Check if a move is unlocked"""
        return move_name in self.unlocked_moves

    def get_belt_color(self) -> Tuple[int, int, int]:
        """Get current belt color"""
        return self.BELT_DATA[self.current_rank].color
