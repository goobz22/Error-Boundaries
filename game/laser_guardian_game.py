"""
Laser Guardian - Side-Scrolling Shoot 'Em Up
Epic space shooter with advanced laser weapons, shields, and boss battles.
"""

import pygame
import random
import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

# Import utilities
from game.utils.laser_weapons import LaserSystem, LaserType, Laser, LaserBeam
from game.utils.shield_system import Shield, create_standard_shield, create_heavy_shield
from game.utils.boss_patterns import (
    BossPhaseManager, BossAttackPattern, BossMovementPattern,
    BossPattern, PatternType, create_basic_boss_phases
)
from engine.subsystems.rendering.particle_system import ParticleSystem

# Sci-fi color scheme
SPACE_BLACK = (5, 5, 15)
SPACE_BLUE = (10, 20, 40)
LASER_CYAN = (0, 255, 255)
LASER_BLUE = (100, 200, 255)
LASER_GREEN = (100, 255, 100)
LASER_PURPLE = (200, 100, 255)
LASER_RED = (255, 50, 50)
SHIELD_COLOR = (100, 200, 255)
ENEMY_RED = (255, 80, 80)
POWERUP_GOLD = (255, 220, 100)
BOSS_PURPLE = (180, 50, 255)
UI_CYAN = (0, 255, 255)


class EntityType(Enum):
    """Types of entities."""
    PLAYER = "player"
    ENEMY_BASIC = "enemy_basic"
    ENEMY_HEAVY = "enemy_heavy"
    ENEMY_FAST = "enemy_fast"
    POWERUP = "powerup"
    BOSS = "boss"


class PowerUpType(Enum):
    """Types of power-ups."""
    SPREAD_SHOT = "spread"
    LASER_BEAM = "beam"
    PULSE_LASER = "pulse"
    SHIELD_BOOST = "shield"
    HEALTH = "health"


@dataclass
class Entity:
    """Base game entity."""
    x: float
    y: float
    vx: float
    vy: float
    width: float
    height: float
    health: int
    max_health: int
    type: EntityType
    color: Tuple[int, int, int]
    rotation: float = 0.0
    ai_timer: float = 0.0
    shield: Optional[Shield] = None

    def update(self, dt: float):
        """Update entity."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rotation += dt * 50
        self.ai_timer += dt

        if self.shield:
            self.shield.update(dt)

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get bounding box."""
        return (self.x - self.width / 2, self.y - self.height / 2,
                self.width, self.height)

    def take_damage(self, damage: int) -> int:
        """
        Take damage, applying shield first.

        Returns:
            Actual damage taken
        """
        if self.shield and self.shield.is_active():
            overflow = self.shield.take_damage(damage)
            self.health -= overflow
            return overflow
        else:
            self.health -= damage
            return damage


@dataclass
class PowerUp:
    """Power-up collectible."""
    x: float
    y: float
    type: PowerUpType
    vx: float = -80.0
    vy: float = 0.0
    size: float = 18.0
    lifetime: float = 8.0
    age: float = 0.0
    pulse: float = 0.0

    def update(self, dt: float):
        """Update power-up."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        self.pulse += dt * 3

    def is_alive(self) -> bool:
        """Check if alive."""
        return self.age < self.lifetime

    def collides_with(self, x: float, y: float, radius: float) -> bool:
        """Check collision."""
        dx = self.x - x
        dy = self.y - y
        return math.sqrt(dx * dx + dy * dy) < (self.size + radius)


class LaserGuardian:
    """Main game class for Laser Guardian."""

    def __init__(self):
        """Initialize the game."""
        # Screen
        self.screen_width = 800
        self.screen_height = 600

        # Player
        self.player = Entity(
            x=150, y=300,
            vx=0, vy=0,
            width=35, height=25,
            health=100, max_health=100,
            type=EntityType.PLAYER,
            color=LASER_BLUE,
            shield=create_standard_shield()
        )
        self.player_speed = 280.0
        self.scroll_speed = 120.0

        # Laser system
        self.laser_system = LaserSystem()
        self.beam_active = False
        self.beam_cooldown = 0.0
        self.beam_max_cooldown = 5.0

        # Game entities
        self.enemies: List[Entity] = []
        self.powerups: List[PowerUp] = []
        self.boss: Optional[Entity] = None
        self.boss_phase_manager: Optional[BossPhaseManager] = None

        # Particle system
        self.particle_system = ParticleSystem()
        self.particle_system.gravity = (0, 0)

        # Game state
        self.score = 0
        self.level = 1
        self.distance = 0.0
        self.level_distance = 0.0
        self.level_length = 1000.0
        self.game_over = False
        self.win = False

        # Spawning
        self.spawn_timer = 0.0
        self.spawn_interval = 2.0
        self.difficulty_multiplier = 1.0

        # Background
        self.stars: List[Tuple[float, float, float, int]] = []
        self._generate_stars()

        # Effects
        self.screen_shake = 0.0

    def _generate_stars(self):
        """Generate starfield background."""
        self.stars = []
        for _ in range(150):
            x = random.uniform(0, self.screen_width)
            y = random.uniform(0, self.screen_height)
            speed = random.choice([0.3, 0.5, 0.8, 1.0])
            brightness = random.randint(150, 255)
            self.stars.append((x, y, speed, brightness))

    def spawn_enemy(self, enemy_type: EntityType = EntityType.ENEMY_BASIC):
        """Spawn an enemy."""
        spawn_x = self.screen_width + 50
        spawn_y = random.uniform(50, self.screen_height - 50)

        if enemy_type == EntityType.ENEMY_BASIC:
            enemy = Entity(
                x=spawn_x, y=spawn_y,
                vx=-120, vy=random.uniform(-30, 30),
                width=25, height=25,
                health=40, max_health=40,
                type=EntityType.ENEMY_BASIC,
                color=ENEMY_RED
            )
        elif enemy_type == EntityType.ENEMY_FAST:
            enemy = Entity(
                x=spawn_x, y=spawn_y,
                vx=-200, vy=random.uniform(-80, 80),
                width=20, height=20,
                health=25, max_health=25,
                type=EntityType.ENEMY_FAST,
                color=(255, 150, 150)
            )
        else:  # HEAVY
            enemy = Entity(
                x=spawn_x, y=spawn_y,
                vx=-80, vy=0,
                width=40, height=40,
                health=100, max_health=100,
                type=EntityType.ENEMY_HEAVY,
                color=(200, 50, 50),
                shield=create_standard_shield()
            )

        self.enemies.append(enemy)

    def spawn_boss(self):
        """Spawn a level boss."""
        if self.boss is None:
            self.boss = Entity(
                x=self.screen_width + 100,
                y=self.screen_height / 2,
                vx=-60, vy=0,
                width=100, height=100,
                health=800, max_health=800,
                type=EntityType.BOSS,
                color=BOSS_PURPLE,
                shield=create_heavy_shield()
            )

            # Setup boss phases
            self.boss_phase_manager = create_basic_boss_phases()
            self.boss_phase_manager.on_phase_change(self._on_boss_phase_change)

    def _on_boss_phase_change(self, phase: int):
        """Handle boss phase change."""
        # Create dramatic effect
        if self.boss:
            self.particle_system.create_explosion(
                (self.boss.x, self.boss.y),
                particle_count=60,
                color=BOSS_PURPLE + (255,)
            )
            self.screen_shake = 0.5

    def spawn_powerup(self, x: float, y: float):
        """Spawn a power-up."""
        powerup_type = random.choice(list(PowerUpType))
        powerup = PowerUp(x=x, y=y, type=powerup_type)
        self.powerups.append(powerup)

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update game state."""
        if self.game_over or self.win:
            if keys.get(pygame.K_r, False):
                self.__init__()
            return

        # Update distance
        scroll_dx = self.scroll_speed * dt
        self.distance += scroll_dx
        self.level_distance += scroll_dx

        # Check level completion
        if self.level_distance >= self.level_length and self.boss is None:
            self.spawn_boss()

        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= dt

        # Player movement
        self.player.vx = 0
        self.player.vy = 0

        if keys.get(pygame.K_w, False) or keys.get(pygame.K_UP, False):
            self.player.vy = -self.player_speed
        if keys.get(pygame.K_s, False) or keys.get(pygame.K_DOWN, False):
            self.player.vy = self.player_speed
        if keys.get(pygame.K_a, False) or keys.get(pygame.K_LEFT, False):
            self.player.vx = -self.player_speed
        if keys.get(pygame.K_d, False) or keys.get(pygame.K_RIGHT, False):
            self.player.vx = self.player_speed

        # Update player
        self.player.update(dt)
        self.player.x = max(30, min(self.screen_width - 30, self.player.x))
        self.player.y = max(30, min(self.screen_height - 30, self.player.y))

        # Shooting
        if keys.get(pygame.K_SPACE, False):
            self.laser_system.fire(
                self.player.x + 20,
                self.player.y,
                angle=0,
                owner="player"
            )

        # Beam weapon (Q key)
        if keys.get(pygame.K_q, False) and self.beam_cooldown <= 0:
            self.laser_system.fire_beam(
                self.player.x + 20,
                self.player.y,
                angle=0,
                length=600,
                duration=1.0,
                owner="player"
            )
            self.beam_cooldown = self.beam_max_cooldown

        # Update beam cooldown
        if self.beam_cooldown > 0:
            self.beam_cooldown -= dt

        # Update laser system
        self.laser_system.update(dt)

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(dt)

            # Simple AI
            if enemy.type == EntityType.ENEMY_FAST:
                # Chase player
                if enemy.y < self.player.y - 20:
                    enemy.vy = abs(enemy.vy)
                elif enemy.y > self.player.y + 20:
                    enemy.vy = -abs(enemy.vy)

            # Enemy shooting
            if enemy.ai_timer > random.uniform(1.5, 3.0):
                enemy.ai_timer = 0
                self.laser_system.fire(
                    enemy.x - 15,
                    enemy.y,
                    angle=180,
                    owner="enemy"
                )

            # Remove off-screen
            if enemy.x < -100:
                self.enemies.remove(enemy)

        # Update boss
        if self.boss:
            self.boss.update(dt)

            # Boss movement pattern
            if self.boss.x > self.screen_width - 150:
                self.boss.vx = -60
            else:
                self.boss.vx = 0
                # Figure-8 pattern
                target_x, target_y = BossMovementPattern.figure_eight_movement(
                    self.screen_width - 150,
                    self.screen_height / 2,
                    50, 100,
                    0.5,
                    self.boss.ai_timer
                )
                dx = target_x - self.boss.x
                dy = target_y - self.boss.y
                self.boss.vx = dx * 2
                self.boss.vy = dy * 2

            # Update boss phases
            if self.boss_phase_manager:
                health_ratio = self.boss.health / self.boss.max_health
                self.boss_phase_manager.update(dt, health_ratio)

                phase = self.boss_phase_manager.get_current_phase()
                if phase:
                    active_pattern = phase.get_active_pattern()

                    if active_pattern is None:
                        # Start new pattern
                        next_pattern = phase.get_next_pattern()
                        if next_pattern:
                            next_pattern.start()
                            active_pattern = next_pattern

                    # Execute pattern
                    if active_pattern and active_pattern.is_active:
                        self._execute_boss_pattern(active_pattern)

        # Update powerups
        for powerup in self.powerups[:]:
            powerup.update(dt)
            if not powerup.is_alive() or powerup.x < -50:
                self.powerups.remove(powerup)

        # Collision detection
        self._handle_collisions(dt)

        # Spawning
        if self.boss is None:  # Don't spawn during boss fight
            self.spawn_timer += dt
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0
                enemy_type = random.choices(
                    [EntityType.ENEMY_BASIC, EntityType.ENEMY_FAST, EntityType.ENEMY_HEAVY],
                    weights=[0.6, 0.3, 0.1]
                )[0]
                self.spawn_enemy(enemy_type)

        # Update particles
        self.particle_system.update(dt)

        # Check game over
        if self.player.health <= 0:
            self.game_over = True

    def _execute_boss_pattern(self, pattern: BossPattern):
        """Execute boss attack pattern."""
        if not self.boss:
            return

        # Fire based on pattern type
        if pattern.pattern_type == PatternType.CIRCULAR:
            # Circular barrage every 0.3 seconds
            if int(pattern.phase * 3) > int((pattern.phase - 0.016) * 3):
                angles = BossAttackPattern.circular_barrage(
                    self.boss.x, self.boss.y,
                    shot_count=12,
                    rotation=pattern.phase * 2
                )
                for angle in angles:
                    self.laser_system.fire(
                        self.boss.x, self.boss.y,
                        angle=angle,
                        owner="enemy"
                    )

        elif pattern.pattern_type == PatternType.SPIRAL:
            # Spiral shots
            if int(pattern.phase * 8) > int((pattern.phase - 0.016) * 8):
                angles = BossAttackPattern.spiral_barrage(
                    shot_count=3,
                    rotations=5,
                    start_rotation=pattern.phase * 360
                )
                for angle in angles:
                    self.laser_system.fire(
                        self.boss.x, self.boss.y,
                        angle=angle,
                        owner="enemy"
                    )

        elif pattern.pattern_type == PatternType.BARRAGE:
            # Rapid aimed shots
            if int(pattern.phase * 10) > int((pattern.phase - 0.016) * 10):
                angles = BossAttackPattern.aimed_spread(
                    self.boss.x, self.boss.y,
                    self.player.x, self.player.y,
                    spread=40,
                    shot_count=5
                )
                for angle in angles:
                    self.laser_system.fire(
                        self.boss.x, self.boss.y,
                        angle=angle,
                        owner="enemy"
                    )

    def _handle_collisions(self, dt: float):
        """Handle collision detection."""
        # Player lasers vs enemies
        for laser in self.laser_system.get_lasers_by_owner("player"):
            lx, ly, lw, lh = laser.get_bounds()

            # Check enemy hits
            for enemy in self.enemies[:]:
                ex, ey, ew, eh = enemy.get_bounds()
                if (lx < ex + ew and lx + lw > ex and
                    ly < ey + eh and ly + lh > ey):

                    enemy.take_damage(laser.damage)
                    laser.pierce_count += 1

                    if not laser.is_alive():
                        self.laser_system.remove_laser(laser)

                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        self.score += 100
                        self.particle_system.create_explosion(
                            (enemy.x, enemy.y),
                            particle_count=25,
                            color=enemy.color + (255,)
                        )

                        # Drop powerup chance
                        if random.random() < 0.15:
                            self.spawn_powerup(enemy.x, enemy.y)
                    break

            # Check boss hit
            if self.boss:
                bx, by, bw, bh = self.boss.get_bounds()
                if (lx < bx + bw and lx + lw > bx and
                    ly < by + bh and ly + lh > by):

                    self.boss.take_damage(laser.damage)
                    self.laser_system.remove_laser(laser)

                    if self.boss.health <= 0:
                        self._defeat_boss()

        # Player beams vs enemies
        for beam in self.laser_system.get_beams_by_owner("player"):
            damage_this_frame = int(beam.damage_per_sec * dt)

            for enemy in self.enemies[:]:
                ex, ey, ew, eh = enemy.get_bounds()
                if beam.intersects_rect(ex, ey, ew, eh):
                    enemy.take_damage(damage_this_frame)

                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        self.score += 100
                        self.particle_system.create_explosion(
                            (enemy.x, enemy.y),
                            particle_count=25,
                            color=enemy.color + (255,)
                        )

            if self.boss:
                bx, by, bw, bh = self.boss.get_bounds()
                if beam.intersects_rect(bx, by, bw, bh):
                    self.boss.take_damage(damage_this_frame)

                    if self.boss.health <= 0:
                        self._defeat_boss()

        # Enemy lasers vs player
        for laser in self.laser_system.get_lasers_by_owner("enemy"):
            lx, ly, lw, lh = laser.get_bounds()
            px, py, pw, ph = self.player.get_bounds()

            if (lx < px + pw and lx + lw > px and
                ly < py + ph and ly + lh > py):

                self.player.take_damage(laser.damage)
                self.laser_system.remove_laser(laser)
                self.screen_shake = 0.2

        # Player vs powerups
        for powerup in self.powerups[:]:
            if powerup.collides_with(self.player.x, self.player.y, 20):
                self._collect_powerup(powerup)
                self.powerups.remove(powerup)

        # Remove off-screen projectiles
        for laser in self.laser_system.lasers[:]:
            if (laser.x < -50 or laser.x > self.screen_width + 50 or
                laser.y < -50 or laser.y > self.screen_height + 50):
                self.laser_system.remove_laser(laser)

    def _defeat_boss(self):
        """Handle boss defeat."""
        if self.boss:
            self.particle_system.create_explosion(
                (self.boss.x, self.boss.y),
                particle_count=100,
                color=BOSS_PURPLE + (255,)
            )
            self.score += 5000
            self.boss = None
            self.boss_phase_manager = None
            self.screen_shake = 1.0

            # Next level
            self.level += 1
            self.level_distance = 0
            self.difficulty_multiplier += 0.2

            # Spawn multiple powerups
            for i in range(3):
                self.spawn_powerup(
                    self.screen_width / 2 + i * 50,
                    self.screen_height / 2
                )

    def _collect_powerup(self, powerup: PowerUp):
        """Collect a power-up."""
        if powerup.type == PowerUpType.SPREAD_SHOT:
            self.laser_system.set_weapon(LaserType.SPREAD)
            self.score += 50
        elif powerup.type == PowerUpType.LASER_BEAM:
            self.beam_cooldown = 0  # Reset beam cooldown
            self.score += 50
        elif powerup.type == PowerUpType.PULSE_LASER:
            self.laser_system.set_weapon(LaserType.PULSE)
            self.score += 50
        elif powerup.type == PowerUpType.SHIELD_BOOST:
            if self.player.shield:
                self.player.shield.recharge_instantly(50)
            self.score += 30
        elif powerup.type == PowerUpType.HEALTH:
            self.player.health = min(self.player.max_health, self.player.health + 30)
            self.score += 30

        self.particle_system.create_collect_effect(
            (powerup.x, powerup.y),
            particle_count=20,
            color=POWERUP_GOLD + (255,)
        )

    def render(self, screen: pygame.Surface):
        """Render the game."""
        self.screen_width, self.screen_height = screen.get_size()

        # Screen shake offset
        shake_x = 0
        shake_y = 0
        if self.screen_shake > 0:
            shake_x = random.uniform(-self.screen_shake * 10, self.screen_shake * 10)
            shake_y = random.uniform(-self.screen_shake * 10, self.screen_shake * 10)

        # Background
        screen.fill(SPACE_BLACK)

        # Stars
        for i, (x, y, speed, brightness) in enumerate(self.stars):
            # Scroll stars
            new_x = (x - self.scroll_speed * speed * 0.016) % self.screen_width
            self.stars[i] = (new_x, y, speed, brightness)

            color = (brightness // 2, brightness // 2, brightness)
            size = 1 if speed < 0.5 else 2
            pygame.draw.circle(
                screen, color,
                (int(new_x + shake_x), int(y + shake_y)),
                size
            )

        # Enemies
        for enemy in self.enemies:
            self._draw_enemy(screen, enemy, shake_x, shake_y)

        # Boss
        if self.boss:
            self._draw_boss(screen, self.boss, shake_x, shake_y)

        # Player
        self._draw_player(screen, shake_x, shake_y)

        # Lasers
        for laser in self.laser_system.lasers:
            self._draw_laser(screen, laser, shake_x, shake_y)

        # Beams
        for beam in self.laser_system.beams:
            self._draw_beam(screen, beam, shake_x, shake_y)

        # Powerups
        for powerup in self.powerups:
            self._draw_powerup(screen, powerup, shake_x, shake_y)

        # Particles
        self.particle_system.render(lambda p: self._render_particle(screen, p, shake_x, shake_y))

        # UI
        self._draw_ui(screen)

    def _draw_player(self, screen: pygame.Surface, shake_x: float, shake_y: float):
        """Draw player ship."""
        x, y = int(self.player.x + shake_x), int(self.player.y + shake_y)

        # Ship body
        points = [
            (x + 20, y),
            (x - 15, y - 15),
            (x - 10, y),
            (x - 15, y + 15)
        ]
        pygame.draw.polygon(screen, LASER_BLUE, points)
        pygame.draw.polygon(screen, LASER_CYAN, points, 2)

        # Cockpit
        pygame.draw.circle(screen, LASER_CYAN, (x, y), 5)

        # Engine glow
        pygame.draw.circle(screen, (150, 200, 255), (x - 12, y), 6)
        pygame.draw.circle(screen, (200, 230, 255), (x - 12, y), 4)

        # Shield
        if self.player.shield and self.player.shield.is_active():
            shield_radius = 30
            shield_alpha = int(100 + 100 * self.player.shield.get_pulse_alpha())

            if self.player.shield.is_hit_flashing():
                shield_color = (255, 100, 100)
            else:
                shield_color = SHIELD_COLOR

            pygame.draw.circle(screen, shield_color, (x, y), shield_radius, 2)

    def _draw_enemy(self, screen: pygame.Surface, enemy: Entity,
                   shake_x: float, shake_y: float):
        """Draw enemy ship."""
        x, y = int(enemy.x + shake_x), int(enemy.y + shake_y)

        if enemy.type == EntityType.ENEMY_BASIC:
            # Triangle ship
            points = [
                (x - 15, y),
                (x + 10, y - 12),
                (x + 10, y + 12)
            ]
            pygame.draw.polygon(screen, enemy.color, points)
            pygame.draw.polygon(screen, (255, 255, 255), points, 1)

        elif enemy.type == EntityType.ENEMY_FAST:
            # Diamond ship
            points = [
                (x - 12, y),
                (x, y - 10),
                (x + 12, y),
                (x, y + 10)
            ]
            pygame.draw.polygon(screen, enemy.color, points)
            pygame.draw.polygon(screen, (255, 200, 200), points, 1)

        else:  # HEAVY
            # Hexagon
            size = enemy.width / 2
            points = []
            for i in range(6):
                angle = math.radians(60 * i + enemy.rotation)
                px = x + size * math.cos(angle)
                py = y + size * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, enemy.color, points)
            pygame.draw.polygon(screen, (255, 150, 150), points, 2)

        # Shield
        if enemy.shield and enemy.shield.is_active():
            shield_radius = int(enemy.width * 0.8)
            pygame.draw.circle(screen, SHIELD_COLOR, (x, y), shield_radius, 1)

        # Health bar
        self._draw_health_bar(screen, enemy, shake_x, shake_y)

    def _draw_boss(self, screen: pygame.Surface, boss: Entity,
                  shake_x: float, shake_y: float):
        """Draw boss."""
        x, y = int(boss.x + shake_x), int(boss.y + shake_y)

        # Main body
        pygame.draw.circle(screen, BOSS_PURPLE, (x, y), 50)
        pygame.draw.circle(screen, (220, 100, 255), (x, y), 50, 3)

        # Details
        for i in range(8):
            angle = math.radians(45 * i + boss.rotation)
            px = x + 35 * math.cos(angle)
            py = y + 35 * math.sin(angle)
            pygame.draw.circle(screen, (255, 150, 255), (int(px), int(py)), 8)

        # Core
        pygame.draw.circle(screen, (255, 200, 255), (x, y), 20)
        pygame.draw.circle(screen, (255, 100, 200), (x, y), 15)

        # Shield
        if boss.shield and boss.shield.is_active():
            shield_radius = 70
            pygame.draw.circle(screen, SHIELD_COLOR, (x, y), shield_radius, 3)

        # Health bar (large)
        self._draw_health_bar(screen, boss, shake_x, shake_y, large=True)

    def _draw_laser(self, screen: pygame.Surface, laser: Laser,
                   shake_x: float, shake_y: float):
        """Draw laser projectile."""
        x, y = int(laser.x + shake_x), int(laser.y + shake_y)

        # Laser bolt
        rect = pygame.Rect(
            x - laser.width // 2,
            y - laser.height // 2,
            int(laser.width),
            int(laser.height)
        )
        pygame.draw.rect(screen, laser.color, rect)
        pygame.draw.rect(screen, laser.glow_color, rect, 1)

        # Glow
        glow_rect = pygame.Rect(
            x - laser.width // 2 - 2,
            y - laser.height // 2 - 1,
            int(laser.width) + 4,
            int(laser.height) + 2
        )
        pygame.draw.rect(screen, laser.glow_color, glow_rect, 1)

    def _draw_beam(self, screen: pygame.Surface, beam: LaserBeam,
                  shake_x: float, shake_y: float):
        """Draw laser beam."""
        start_x = int(beam.x + shake_x)
        start_y = int(beam.y + shake_y)
        end_x, end_y = beam.get_end_point()
        end_x = int(end_x + shake_x)
        end_y = int(end_y + shake_y)

        # Outer glow
        pygame.draw.line(screen, beam.glow_color,
                        (start_x, start_y), (end_x, end_y),
                        int(beam.width + 6))

        # Core beam
        pygame.draw.line(screen, beam.color,
                        (start_x, start_y), (end_x, end_y),
                        int(beam.width))

        # Inner bright line
        pygame.draw.line(screen, (255, 255, 255),
                        (start_x, start_y), (end_x, end_y), 2)

    def _draw_powerup(self, screen: pygame.Surface, powerup: PowerUp,
                     shake_x: float, shake_y: float):
        """Draw power-up."""
        x, y = int(powerup.x + shake_x), int(powerup.y + shake_y)

        colors = {
            PowerUpType.SPREAD_SHOT: (100, 255, 100),
            PowerUpType.LASER_BEAM: (255, 100, 100),
            PowerUpType.PULSE_LASER: (200, 100, 255),
            PowerUpType.SHIELD_BOOST: (100, 200, 255),
            PowerUpType.HEALTH: (255, 200, 100)
        }
        color = colors.get(powerup.type, POWERUP_GOLD)

        # Pulsing effect
        pulse = 1.0 + 0.2 * math.sin(powerup.pulse)
        size = int(powerup.size * pulse)

        pygame.draw.circle(screen, color, (x, y), size)
        pygame.draw.circle(screen, (255, 255, 255), (x, y), size, 2)
        pygame.draw.circle(screen, color, (x, y), size // 2)

    def _draw_health_bar(self, screen: pygame.Surface, entity: Entity,
                        shake_x: float, shake_y: float, large: bool = False):
        """Draw health bar."""
        bar_width = 60 if not large else 100
        bar_height = 5 if not large else 8
        x = int(entity.x - bar_width / 2 + shake_x)
        y = int(entity.y - entity.height / 2 - 15 + shake_y)

        # Background
        pygame.draw.rect(screen, (40, 40, 40), (x, y, bar_width, bar_height))

        # Health
        health_ratio = entity.health / entity.max_health
        health_width = int(bar_width * health_ratio)
        color = (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0)
        pygame.draw.rect(screen, color, (x, y, health_width, bar_height))

        # Shield bar (if exists)
        if entity.shield and entity.shield.is_active():
            shield_y = y - 7
            shield_ratio = entity.shield.get_strength_ratio()
            shield_width = int(bar_width * shield_ratio)
            pygame.draw.rect(screen, (50, 50, 60), (x, shield_y, bar_width, 3))
            pygame.draw.rect(screen, SHIELD_COLOR, (x, shield_y, shield_width, 3))

    def _render_particle(self, screen: pygame.Surface, particle,
                        shake_x: float, shake_y: float):
        """Render particle."""
        x = int(particle.x + shake_x)
        y = int(particle.y + shake_y)
        pygame.draw.circle(screen, particle.color[:3], (x, y), max(1, int(particle.size)))

    def _draw_ui(self, screen: pygame.Surface):
        """Draw UI."""
        font = pygame.font.Font(None, 32)
        small_font = pygame.font.Font(None, 24)

        # Score
        score_text = font.render(f"SCORE: {self.score}", True, UI_CYAN)
        screen.blit(score_text, (10, 10))

        # Level
        level_text = small_font.render(f"LEVEL: {self.level}", True, UI_CYAN)
        screen.blit(level_text, (10, 45))

        # Distance
        dist_text = small_font.render(
            f"Distance: {int(self.level_distance)}/{int(self.level_length)}m",
            True, (200, 200, 200)
        )
        screen.blit(dist_text, (10, 70))

        # Player health/shield
        bar_x, bar_y = 10, self.screen_height - 60
        bar_width, bar_height = 250, 25

        # Health bar
        pygame.draw.rect(screen, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height))
        health_ratio = max(0, self.player.health / self.player.max_health)
        health_width = int(bar_width * health_ratio)
        color = (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0)
        pygame.draw.rect(screen, color, (bar_x, bar_y, health_width, bar_height))

        health_text = small_font.render(
            f"HP: {max(0, self.player.health)}/{self.player.max_health}",
            True, (255, 255, 255)
        )
        screen.blit(health_text, (bar_x + 5, bar_y + 3))

        # Shield bar
        if self.player.shield:
            shield_y = bar_y - 30
            pygame.draw.rect(screen, (40, 40, 50), (bar_x, shield_y, bar_width, 20))
            shield_ratio = self.player.shield.get_strength_ratio()
            shield_width = int(bar_width * shield_ratio)
            pygame.draw.rect(screen, SHIELD_COLOR, (bar_x, shield_y, shield_width, 20))

            shield_text = small_font.render(
                f"SHIELD: {int(self.player.shield.current_strength)}/{self.player.shield.max_strength}",
                True, (255, 255, 255)
            )
            screen.blit(shield_text, (bar_x + 5, shield_y + 1))

        # Beam cooldown
        beam_x = self.screen_width - 210
        beam_y = self.screen_height - 60
        beam_width = 200
        beam_height = 20

        pygame.draw.rect(screen, (40, 40, 40), (beam_x, beam_y, beam_width, beam_height))
        beam_ratio = 1.0 - (self.beam_cooldown / self.beam_max_cooldown)
        beam_fill = int(beam_width * beam_ratio)
        beam_color = LASER_RED if beam_ratio < 1.0 else (100, 255, 100)
        pygame.draw.rect(screen, beam_color, (beam_x, beam_y, beam_fill, beam_height))

        beam_text = small_font.render(
            "BEAM [Q]" if beam_ratio >= 1.0 else f"BEAM: {int(self.beam_cooldown)}s",
            True, (255, 255, 255)
        )
        screen.blit(beam_text, (beam_x + 5, beam_y + 1))

        # Weapon
        weapon_names = {
            LaserType.BASIC: "BASIC",
            LaserType.SPREAD: "SPREAD",
            LaserType.PULSE: "PULSE",
            LaserType.WAVE: "WAVE",
            LaserType.BEAM: "BEAM"
        }
        weapon_text = small_font.render(
            f"Weapon: {weapon_names[self.laser_system.current_weapon]}",
            True, LASER_CYAN
        )
        screen.blit(weapon_text, (self.screen_width - 200, 10))

        # Boss warning
        if self.boss:
            boss_text = font.render("!!! BOSS BATTLE !!!", True, BOSS_PURPLE)
            text_rect = boss_text.get_rect(center=(self.screen_width // 2, 30))
            screen.blit(boss_text, text_rect)

        # Game over
        if self.game_over:
            go_text = font.render("GAME OVER - Press R to Restart", True, (255, 50, 50))
            text_rect = go_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(go_text, text_rect)

        if self.win:
            win_text = font.render("VICTORY! - Press R to Restart", True, (100, 255, 100))
            text_rect = win_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(win_text, text_rect)
