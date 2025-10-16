"""
Enemy AI behaviors for beat 'em up games
"""

import random
from typing import Tuple, Optional
from enum import Enum


class AIState(Enum):
    """Enemy AI states"""
    IDLE = "idle"
    APPROACH = "approach"
    ATTACK = "attack"
    RETREAT = "retreat"
    STUNNED = "stunned"
    DEAD = "dead"


class EnemyAI:
    """Simple enemy AI for beat 'em up games"""

    def __init__(self, aggression: float = 0.5, attack_range: float = 50.0, retreat_threshold: int = 30):
        """
        Initialize enemy AI

        Args:
            aggression: How aggressive (0.0-1.0). Higher = attacks more often
            attack_range: Distance at which enemy will attack
            retreat_threshold: Health % below which enemy retreats
        """
        self.state = AIState.IDLE
        self.aggression = aggression
        self.attack_range = attack_range
        self.retreat_threshold = retreat_threshold
        self.attack_cooldown = 0.0
        self.attack_cooldown_duration = 1.0
        self.stun_timer = 0.0
        self.idle_timer = 0.0
        self.decision_timer = 0.0

    def update(self, dt: float, enemy_x: float, enemy_y: float,
               player_x: float, player_y: float,
               enemy_health: int, enemy_max_health: int) -> Tuple[str, float, float]:
        """
        Update AI state and return action

        Returns:
            (action, move_x, move_y) - action is "move", "attack", "idle", etc.
        """
        # Update timers
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
        if self.stun_timer > 0:
            self.stun_timer -= dt
            return ("stunned", 0.0, 0.0)

        self.decision_timer += dt
        self.idle_timer += dt

        # Calculate distance to player
        dx = player_x - enemy_x
        dy = player_y - enemy_y
        distance = (dx * dx + dy * dy) ** 0.5

        # Calculate health percentage
        health_percent = (enemy_health / enemy_max_health) * 100

        # State machine
        if self.state == AIState.DEAD:
            return ("dead", 0.0, 0.0)

        # Check if should retreat
        if health_percent < self.retreat_threshold and random.random() > 0.7:
            self.state = AIState.RETREAT

        # Make decisions periodically
        if self.decision_timer > 0.5:  # Decision every 0.5 seconds
            self.decision_timer = 0.0

            if distance > 200:
                # Too far, approach
                self.state = AIState.APPROACH
            elif distance < self.attack_range:
                # In attack range
                if self.attack_cooldown <= 0 and random.random() < self.aggression:
                    self.state = AIState.ATTACK
                else:
                    # Circle around or idle
                    if random.random() > 0.5:
                        self.state = AIState.IDLE
                        self.idle_timer = 0.0
            else:
                # Medium range, approach
                self.state = AIState.APPROACH

        # Execute state
        if self.state == AIState.IDLE:
            if self.idle_timer > 1.0:
                self.state = AIState.APPROACH
            return ("idle", 0.0, 0.0)

        elif self.state == AIState.APPROACH:
            # Move towards player
            if distance > 0:
                move_x = (dx / distance) * 100.0  # Speed = 100
                move_y = (dy / distance) * 100.0
                return ("move", move_x, move_y)
            return ("idle", 0.0, 0.0)

        elif self.state == AIState.ATTACK:
            self.attack_cooldown = self.attack_cooldown_duration
            self.state = AIState.IDLE
            self.idle_timer = 0.0

            # Determine attack type based on aggression
            if random.random() < self.aggression:
                attack_type = random.choice(["punch", "kick"])
            else:
                attack_type = "punch"

            return (attack_type, 0.0, 0.0)

        elif self.state == AIState.RETREAT:
            # Move away from player
            if distance > 0:
                move_x = -(dx / distance) * 120.0  # Retreat faster
                move_y = -(dy / distance) * 120.0

                # Stop retreating when far enough or health recovered
                if distance > 250 or random.random() < 0.1:
                    self.state = AIState.IDLE
                    self.idle_timer = 0.0

                return ("move", move_x, move_y)
            return ("idle", 0.0, 0.0)

        return ("idle", 0.0, 0.0)

    def take_damage(self, damage: int, knockback: float = 0.0):
        """React to taking damage"""
        if knockback > 100:
            self.stun_timer = 0.3  # Stun for 0.3 seconds
            self.state = AIState.STUNNED

    def die(self):
        """Set AI to dead state"""
        self.state = AIState.DEAD


class BossAI(EnemyAI):
    """Enhanced AI for boss enemies"""

    def __init__(self):
        super().__init__(aggression=0.7, attack_range=60.0, retreat_threshold=20)
        self.phase = 1
        self.special_attack_cooldown = 0.0
        self.special_attack_interval = 5.0  # Use special every 5 seconds

    def update(self, dt: float, enemy_x: float, enemy_y: float,
               player_x: float, player_y: float,
               enemy_health: int, enemy_max_health: int) -> Tuple[str, float, float]:
        """Update boss AI with special attacks"""

        # Update special attack cooldown
        if self.special_attack_cooldown > 0:
            self.special_attack_cooldown -= dt

        # Change phase based on health
        health_percent = (enemy_health / enemy_max_health) * 100
        if health_percent < 50:
            self.phase = 2
            self.aggression = 0.9
            self.attack_cooldown_duration = 0.7  # Attack faster

        # Check for special attack
        if self.special_attack_cooldown <= 0 and random.random() < 0.3:
            dx = player_x - enemy_x
            dy = player_y - enemy_y
            distance = (dx * dx + dy * dy) ** 0.5

            if distance < 150:
                self.special_attack_cooldown = self.special_attack_interval
                return ("special_attack", 0.0, 0.0)

        # Otherwise use base AI
        return super().update(dt, enemy_x, enemy_y, player_x, player_y,
                            enemy_health, enemy_max_health)
