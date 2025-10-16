"""
Ship upgrade system for space mining games.
Handles ship modules, upgrades, and stat improvements.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class UpgradeType(Enum):
    """Types of ship upgrades."""
    MINING_POWER = "mining_power"
    MINING_RANGE = "mining_range"
    CARGO_CAPACITY = "cargo_capacity"
    ENGINE_SPEED = "engine_speed"
    WEAPON_DAMAGE = "weapon_damage"
    WEAPON_FIRE_RATE = "weapon_fire_rate"
    SHIELD_CAPACITY = "shield_capacity"
    HULL_ARMOR = "hull_armor"


@dataclass
class Upgrade:
    """A ship upgrade."""
    name: str
    upgrade_type: UpgradeType
    level: int
    max_level: int
    base_cost: int
    description: str
    bonus_per_level: float  # Percentage or flat bonus per level

    def get_cost(self) -> int:
        """Get cost for next level."""
        if self.is_max_level():
            return 0
        # Cost increases per level
        return int(self.base_cost * (1.5 ** self.level))

    def get_total_bonus(self) -> float:
        """Get total bonus from current level."""
        return self.bonus_per_level * self.level

    def is_max_level(self) -> bool:
        """Check if upgrade is at max level."""
        return self.level >= self.max_level

    def can_upgrade(self, credits: int) -> bool:
        """Check if upgrade can be purchased."""
        return not self.is_max_level() and credits >= self.get_cost()

    def upgrade(self) -> bool:
        """Upgrade to next level."""
        if self.is_max_level():
            return False
        self.level += 1
        return True


@dataclass
class ShipStats:
    """Ship statistics and capabilities."""

    # Mining
    mining_power: float = 10.0  # Resources per second
    mining_range: float = 200.0  # Maximum mining range

    # Cargo
    cargo_capacity: int = 100  # Maximum cargo units

    # Movement
    engine_speed: float = 200.0  # Movement speed
    rotation_speed: float = 3.0  # Rotation speed

    # Combat
    weapon_damage: int = 1  # Damage per shot
    weapon_fire_rate: float = 0.3  # Seconds between shots
    weapon_range: float = 400.0  # Weapon range
    weapon_projectile_speed: float = 500.0  # Projectile speed

    # Defense
    max_hull: int = 100  # Maximum hull points
    max_shield: int = 50  # Maximum shield points
    shield_regen_rate: float = 5.0  # Shield regen per second
    armor: float = 0.0  # Damage reduction (0.0 to 1.0)

    def apply_upgrade(self, upgrade: Upgrade) -> None:
        """
        Apply an upgrade to ship stats.

        Args:
            upgrade: Upgrade to apply
        """
        bonus = upgrade.bonus_per_level

        if upgrade.upgrade_type == UpgradeType.MINING_POWER:
            self.mining_power += bonus
        elif upgrade.upgrade_type == UpgradeType.MINING_RANGE:
            self.mining_range += bonus
        elif upgrade.upgrade_type == UpgradeType.CARGO_CAPACITY:
            self.cargo_capacity += int(bonus)
        elif upgrade.upgrade_type == UpgradeType.ENGINE_SPEED:
            self.engine_speed += bonus
        elif upgrade.upgrade_type == UpgradeType.WEAPON_DAMAGE:
            self.weapon_damage += int(bonus)
        elif upgrade.upgrade_type == UpgradeType.WEAPON_FIRE_RATE:
            # Lower is better for fire rate
            self.weapon_fire_rate = max(0.1, self.weapon_fire_rate - bonus)
        elif upgrade.upgrade_type == UpgradeType.SHIELD_CAPACITY:
            self.max_shield += int(bonus)
        elif upgrade.upgrade_type == UpgradeType.HULL_ARMOR:
            self.armor = min(0.75, self.armor + bonus)  # Cap at 75% reduction


class UpgradeManager:
    """Manages ship upgrades and purchases."""

    def __init__(self, stats: ShipStats):
        """
        Initialize upgrade manager.

        Args:
            stats: Ship stats to manage
        """
        self.stats = stats
        self.upgrades: Dict[str, Upgrade] = {}
        self._initialize_upgrades()

    def _initialize_upgrades(self) -> None:
        """Initialize available upgrades."""
        self.upgrades = {
            "mining_power": Upgrade(
                name="Enhanced Mining Laser",
                upgrade_type=UpgradeType.MINING_POWER,
                level=0,
                max_level=10,
                base_cost=100,
                description="Increase mining power",
                bonus_per_level=5.0
            ),
            "mining_range": Upgrade(
                name="Extended Laser Range",
                upgrade_type=UpgradeType.MINING_RANGE,
                level=0,
                max_level=5,
                base_cost=150,
                description="Increase mining range",
                bonus_per_level=50.0
            ),
            "cargo_capacity": Upgrade(
                name="Expanded Cargo Hold",
                upgrade_type=UpgradeType.CARGO_CAPACITY,
                level=0,
                max_level=8,
                base_cost=120,
                description="Increase cargo capacity",
                bonus_per_level=25.0
            ),
            "engine_speed": Upgrade(
                name="Thruster Upgrade",
                upgrade_type=UpgradeType.ENGINE_SPEED,
                level=0,
                max_level=7,
                base_cost=130,
                description="Increase ship speed",
                bonus_per_level=30.0
            ),
            "weapon_damage": Upgrade(
                name="Weapon Amplifier",
                upgrade_type=UpgradeType.WEAPON_DAMAGE,
                level=0,
                max_level=10,
                base_cost=140,
                description="Increase weapon damage",
                bonus_per_level=1.0
            ),
            "weapon_fire_rate": Upgrade(
                name="Rapid Fire Module",
                upgrade_type=UpgradeType.WEAPON_FIRE_RATE,
                level=0,
                max_level=8,
                base_cost=160,
                description="Increase fire rate",
                bonus_per_level=0.03
            ),
            "shield_capacity": Upgrade(
                name="Shield Generator",
                upgrade_type=UpgradeType.SHIELD_CAPACITY,
                level=0,
                max_level=6,
                base_cost=180,
                description="Increase shield capacity",
                bonus_per_level=20.0
            ),
            "hull_armor": Upgrade(
                name="Reinforced Hull",
                upgrade_type=UpgradeType.HULL_ARMOR,
                level=0,
                max_level=5,
                base_cost=200,
                description="Reduce damage taken",
                bonus_per_level=0.05
            ),
        }

    def get_upgrade(self, upgrade_id: str) -> Optional[Upgrade]:
        """Get upgrade by ID."""
        return self.upgrades.get(upgrade_id)

    def get_all_upgrades(self) -> List[Upgrade]:
        """Get all available upgrades."""
        return list(self.upgrades.values())

    def purchase_upgrade(self, upgrade_id: str, credits: int) -> Tuple[bool, int]:
        """
        Purchase an upgrade.

        Args:
            upgrade_id: ID of upgrade to purchase
            credits: Available credits

        Returns:
            Tuple of (success, remaining_credits)
        """
        upgrade = self.upgrades.get(upgrade_id)

        if not upgrade:
            return False, credits

        if not upgrade.can_upgrade(credits):
            return False, credits

        # Deduct cost
        cost = upgrade.get_cost()
        credits -= cost

        # Apply upgrade
        upgrade.upgrade()
        self.stats.apply_upgrade(upgrade)

        return True, credits

    def get_affordable_upgrades(self, credits: int) -> List[Upgrade]:
        """Get list of upgrades that can be afforded."""
        return [u for u in self.upgrades.values() if u.can_upgrade(credits)]

    def get_upgrade_summary(self) -> Dict[str, any]:
        """Get summary of all upgrades."""
        return {
            upgrade_id: {
                'name': upgrade.name,
                'level': upgrade.level,
                'max_level': upgrade.max_level,
                'next_cost': upgrade.get_cost(),
                'total_bonus': upgrade.get_total_bonus(),
                'is_maxed': upgrade.is_max_level()
            }
            for upgrade_id, upgrade in self.upgrades.items()
        }

    def reset_upgrades(self) -> None:
        """Reset all upgrades to level 0."""
        for upgrade in self.upgrades.values():
            upgrade.level = 0

        # Reset stats to base
        self.stats.mining_power = 10.0
        self.stats.mining_range = 200.0
        self.stats.cargo_capacity = 100
        self.stats.engine_speed = 200.0
        self.stats.weapon_damage = 1
        self.stats.weapon_fire_rate = 0.3
        self.stats.max_shield = 50
        self.stats.armor = 0.0


@dataclass
class ShipLoadout:
    """Complete ship configuration."""

    stats: ShipStats = field(default_factory=ShipStats)
    upgrade_manager: UpgradeManager = field(default=None)

    # Current state
    hull: int = 100
    shield: int = 50

    def __post_init__(self):
        """Initialize upgrade manager if not provided."""
        if self.upgrade_manager is None:
            self.upgrade_manager = UpgradeManager(self.stats)

        self.hull = self.stats.max_hull
        self.shield = self.stats.max_shield

    def take_damage(self, damage: int) -> int:
        """
        Apply damage to ship.

        Args:
            damage: Damage amount

        Returns:
            Actual damage taken after armor
        """
        # Apply armor reduction
        actual_damage = int(damage * (1.0 - self.stats.armor))

        # Shield absorbs first
        if self.shield > 0:
            shield_absorbed = min(self.shield, actual_damage)
            self.shield -= shield_absorbed
            actual_damage -= shield_absorbed

        # Remaining damage to hull
        if actual_damage > 0:
            self.hull -= actual_damage
            self.hull = max(0, self.hull)

        return actual_damage

    def repair_hull(self, amount: int) -> None:
        """Repair hull points."""
        self.hull = min(self.stats.max_hull, self.hull + amount)

    def recharge_shield(self, amount: int) -> None:
        """Recharge shield points."""
        self.shield = min(self.stats.max_shield, self.shield + amount)

    def update_shields(self, dt: float) -> None:
        """Update shield regeneration."""
        if self.shield < self.stats.max_shield:
            regen = self.stats.shield_regen_rate * dt
            self.recharge_shield(int(regen))

    def is_destroyed(self) -> bool:
        """Check if ship is destroyed."""
        return self.hull <= 0

    def get_hull_percentage(self) -> float:
        """Get hull as percentage."""
        if self.stats.max_hull == 0:
            return 0.0
        return self.hull / self.stats.max_hull

    def get_shield_percentage(self) -> float:
        """Get shield as percentage."""
        if self.stats.max_shield == 0:
            return 0.0
        return self.shield / self.stats.max_shield

    def fully_repair(self) -> None:
        """Fully repair ship."""
        self.hull = self.stats.max_hull
        self.shield = self.stats.max_shield
