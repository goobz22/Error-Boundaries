"""
Starblast Squadron - Horizontal Side-Scrolling Space Shooter
Fast-paced action with blue/purple space theme
"""

import pygame
import random
import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

# Import utilities
from game.utils.parallax import ParallaxBackground
from game.utils.formations import FormationSpawner
from game.utils.weapons import WeaponSystem, WeaponType, Projectile
from engine.subsystems.rendering.particle_system import ParticleSystem

# Colors - Blue/Purple space theme
SPACE_DARK = (10, 5, 30)
SPACE_MID = (20, 10, 50)
SPACE_LIGHT = (40, 20, 80)
PLAYER_BLUE = (100, 150, 255)
ENEMY_RED = (255, 80, 80)
ENEMY_PURPLE = (200, 80, 200)
LASER_CYAN = (0, 255, 255)
LASER_YELLOW = (255, 255, 100)
STAR_WHITE = (255, 255, 255)
POWERUP_GREEN = (100, 255, 100)
BOSS_ORANGE = (255, 150, 50)


class EntityType(Enum):
    """Types of game entities."""
    PLAYER = "player"
    ENEMY_BASIC = "enemy_basic"
    ENEMY_FAST = "enemy_fast"
    ENEMY_TANK = "enemy_tank"
    ASTEROID = "asteroid"
    POWERUP = "powerup"
    BOSS = "boss"


class PowerUpType(Enum):
    """Types of power-ups."""
    WEAPON_UPGRADE = "weapon"
    HEALTH = "health"
    SHIELD = "shield"
    RAPID_FIRE = "rapid_fire"


@dataclass
class Entity:
    """Base entity in the game."""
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
    rotation_speed: float = 0.0

    def update(self, dt: float):
        """Update entity position."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rotation += self.rotation_speed * dt

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get bounding box (x, y, width, height)."""
        return (self.x - self.width / 2, self.y - self.height / 2,
                self.width, self.height)

    def collides_with(self, other: 'Entity') -> bool:
        """Check collision with another entity."""
        x1, y1, w1, h1 = self.get_bounds()
        x2, y2, w2, h2 = other.get_bounds()
        return (x1 < x2 + w2 and x1 + w1 > x2 and
                y1 < y2 + h2 and y1 + h1 > y2)


@dataclass
class PowerUp:
    """Power-up collectible."""
    x: float
    y: float
    type: PowerUpType
    vx: float = -100.0
    vy: float = 0.0
    size: float = 20.0
    lifetime: float = 10.0
    age: float = 0.0

    def update(self, dt: float):
        """Update power-up."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt

    def is_alive(self) -> bool:
        """Check if power-up is still alive."""
        return self.age < self.lifetime

    def collides_with_point(self, x: float, y: float, radius: float) -> bool:
        """Check collision with a point."""
        dx = self.x - x
        dy = self.y - y
        dist = math.sqrt(dx * dx + dy * dy)
        return dist < (self.size + radius)


class StarblastSquadron:
    """Main game class for Starblast Squadron."""

    def __init__(self):
        """Initialize the game."""
        # Screen dimensions
        self.screen_width = 800
        self.screen_height = 600

        # Player
        self.player = Entity(
            x=150, y=300,
            vx=0, vy=0,
            width=30, height=20,
            health=100, max_health=100,
            type=EntityType.PLAYER,
            color=PLAYER_BLUE
        )
        self.player_speed = 300.0
        self.auto_scroll_speed = 100.0  # Ship flies automatically

        # Weapon system
        self.weapon_system = WeaponSystem()

        # Entities
        self.enemies: List[Entity] = []
        self.asteroids: List[Entity] = []
        self.powerups: List[PowerUp] = []
        self.boss: Optional[Entity] = None

        # Particle system
        self.particle_system = ParticleSystem()
        self.particle_system.gravity = (0, 0)  # No gravity in space

        # Parallax background
        self.background = ParallaxBackground()
        self._setup_background()

        # Formation spawner
        self.formation_spawner = FormationSpawner()

        # Game state
        self.score = 0
        self.wave = 1
        self.enemies_killed = 0
        self.game_over = False
        self.win = False
        self.camera_x = 0.0

        # Spawning
        self.spawn_timer = 0.0
        self.spawn_interval = 2.0
        self.wave_timer = 0.0
        self.wave_interval = 30.0  # New wave every 30 seconds
        self.boss_active = False

        # Effects
        self.shield_timer = 0.0
        self.rapid_fire_timer = 0.0

    def _setup_background(self):
        """Setup parallax background layers."""
        # Far stars (slowest)
        self.background.add_layer(
            color=SPACE_DARK,
            scroll_speed=0.1
        )

        # Mid stars
        self.background.add_layer(
            color=SPACE_MID,
            scroll_speed=0.3
        )

        # Near stars (fastest)
        self.background.add_layer(
            color=SPACE_LIGHT,
            scroll_speed=0.6
        )

    def spawn_enemy(self, x: float, y: float, enemy_type: EntityType = EntityType.ENEMY_BASIC):
        """Spawn an enemy at position."""
        if enemy_type == EntityType.ENEMY_BASIC:
            enemy = Entity(
                x=x, y=y,
                vx=-150, vy=0,
                width=25, height=25,
                health=30, max_health=30,
                type=EntityType.ENEMY_BASIC,
                color=ENEMY_RED
            )
        elif enemy_type == EntityType.ENEMY_FAST:
            enemy = Entity(
                x=x, y=y,
                vx=-250, vy=random.uniform(-100, 100),
                width=20, height=20,
                health=20, max_health=20,
                type=EntityType.ENEMY_FAST,
                color=ENEMY_PURPLE,
                rotation_speed=180
            )
        else:  # TANK
            enemy = Entity(
                x=x, y=y,
                vx=-100, vy=0,
                width=35, height=35,
                health=80, max_health=80,
                type=EntityType.ENEMY_TANK,
                color=(150, 50, 150)
            )

        self.enemies.append(enemy)

    def spawn_asteroid(self, x: float, y: float):
        """Spawn an asteroid obstacle."""
        asteroid = Entity(
            x=x, y=y,
            vx=random.uniform(-200, -100),
            vy=random.uniform(-50, 50),
            width=random.uniform(30, 60),
            height=random.uniform(30, 60),
            health=100, max_health=100,
            type=EntityType.ASTEROID,
            color=(100, 100, 120),
            rotation_speed=random.uniform(-90, 90)
        )
        self.asteroids.append(asteroid)

    def spawn_boss(self):
        """Spawn a boss enemy."""
        if self.boss is None:
            self.boss = Entity(
                x=self.screen_width + 100,
                y=self.screen_height / 2,
                vx=-50, vy=0,
                width=80, height=80,
                health=500, max_health=500,
                type=EntityType.BOSS,
                color=BOSS_ORANGE
            )
            self.boss_active = True

    def spawn_powerup(self, x: float, y: float, powerup_type: PowerUpType):
        """Spawn a power-up."""
        powerup = PowerUp(x=x, y=y, type=powerup_type)
        self.powerups.append(powerup)

    def spawn_wave(self):
        """Spawn a wave of enemies."""
        # Determine wave composition
        formation_type = random.choice(['line', 'v', 'wave', 'grid'])
        enemy_count = min(5 + self.wave, 12)

        # Spawn formation
        spawn_x = self.screen_width + 100
        spawn_y = self.screen_height / 2

        # Choose enemy types based on wave
        if self.wave <= 2:
            enemy_type = EntityType.ENEMY_BASIC
        elif self.wave <= 4:
            enemy_type = random.choice([EntityType.ENEMY_BASIC, EntityType.ENEMY_FAST])
        else:
            enemy_type = random.choice([
                EntityType.ENEMY_BASIC,
                EntityType.ENEMY_FAST,
                EntityType.ENEMY_TANK
            ])

        self.formation_spawner.spawn_formation(
            formation_type,
            spawn_x, spawn_y,
            enemy_count,
            spacing=60.0,
            spawn_callback=lambda x, y: self.spawn_enemy(x, y, enemy_type)
        )

        # Spawn some asteroids
        for _ in range(random.randint(1, 3)):
            self.spawn_asteroid(
                self.screen_width + random.uniform(0, 200),
                random.uniform(50, self.screen_height - 50)
            )

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update game state."""
        if self.game_over or self.win:
            # Handle restart
            if keys.get(pygame.K_r, False):
                self.__init__()
            return

        # Auto-scroll camera
        camera_dx = self.auto_scroll_speed * dt
        self.camera_x += camera_dx
        self.background.update(camera_dx)

        # Player vertical movement
        self.player.vy = 0
        if keys.get(pygame.K_w, False) or keys.get(pygame.K_UP, False):
            self.player.vy = -self.player_speed
        if keys.get(pygame.K_s, False) or keys.get(pygame.K_DOWN, False):
            self.player.vy = self.player_speed

        # Clamp player to screen
        self.player.update(dt)
        self.player.y = max(20, min(self.screen_height - 20, self.player.y))

        # Shooting
        fire_rate = 0.1 if self.rapid_fire_timer > 0 else 0.2
        self.weapon_system.weapons[self.weapon_system.current_weapon].fire_rate = fire_rate

        if keys.get(pygame.K_SPACE, False):
            self.weapon_system.fire(
                self.player.x + 15,
                self.player.y,
                angle=0,  # Fire to the right
                owner="player"
            )

        # Update timers
        self.shield_timer = max(0, self.shield_timer - dt)
        self.rapid_fire_timer = max(0, self.rapid_fire_timer - dt)

        # Update weapon system
        self.weapon_system.update(dt)

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(dt)

            # Simple AI - some enemies track player vertically
            if enemy.type == EntityType.ENEMY_FAST:
                if enemy.y < self.player.y - 10:
                    enemy.vy = abs(enemy.vy)
                elif enemy.y > self.player.y + 10:
                    enemy.vy = -abs(enemy.vy)

            # Enemy shooting
            if random.random() < 0.01:  # 1% chance per frame
                self.weapon_system.fire(
                    enemy.x - 10,
                    enemy.y,
                    angle=180,  # Fire to the left
                    owner="enemy"
                )

            # Remove off-screen enemies
            if enemy.x < -100:
                self.enemies.remove(enemy)

        # Update asteroids
        for asteroid in self.asteroids[:]:
            asteroid.update(dt)
            if asteroid.x < -100:
                self.asteroids.remove(asteroid)

        # Update powerups
        for powerup in self.powerups[:]:
            powerup.update(dt)
            if not powerup.is_alive() or powerup.x < -50:
                self.powerups.remove(powerup)

        # Update boss
        if self.boss:
            self.boss.update(dt)

            # Boss AI - move in sine wave pattern
            if self.boss.x > self.screen_width - 150:
                self.boss.vx = -50
            else:
                self.boss.vx = 0
                self.boss.vy = 100 * math.sin(self.boss.x * 0.05)

            # Boss shooting
            if random.random() < 0.05:  # 5% chance per frame
                # Boss fires spread shots
                for angle in [-20, -10, 0, 10, 20]:
                    self.weapon_system.fire(
                        self.boss.x - 40,
                        self.boss.y,
                        angle=180 + angle,
                        owner="enemy"
                    )

        # Collision detection
        self._handle_collisions()

        # Spawning logic
        self.spawn_timer += dt
        self.wave_timer += dt

        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            # Random spawn between waves
            if random.random() < 0.7:
                self.spawn_enemy(
                    self.screen_width + 50,
                    random.uniform(50, self.screen_height - 50)
                )

        # Wave spawning
        if self.wave_timer >= self.wave_interval:
            self.wave_timer = 0
            self.wave += 1

            # Boss every 3 waves
            if self.wave % 3 == 0 and not self.boss_active:
                self.spawn_boss()
            else:
                self.spawn_wave()

        # Update particle system
        self.particle_system.update(dt)

        # Check game over
        if self.player.health <= 0:
            self.game_over = True

    def _handle_collisions(self):
        """Handle all collision detection and response."""
        # Player projectiles vs enemies
        for projectile in self.weapon_system.get_projectiles_by_owner("player"):
            # Check enemy hits
            for enemy in self.enemies[:]:
                if self._point_in_entity(projectile.x, projectile.y, enemy):
                    enemy.health -= projectile.damage
                    self.weapon_system.remove_projectile(projectile)

                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        self.enemies_killed += 1
                        self.score += 100

                        # Explosion effect
                        self.particle_system.create_explosion(
                            (enemy.x, enemy.y),
                            particle_count=30,
                            color=enemy.color + (255,)
                        )

                        # Chance to drop powerup
                        if random.random() < 0.2:
                            powerup_type = random.choice(list(PowerUpType))
                            self.spawn_powerup(enemy.x, enemy.y, powerup_type)
                    break

            # Check boss hit
            if self.boss and self._point_in_entity(projectile.x, projectile.y, self.boss):
                self.boss.health -= projectile.damage
                self.weapon_system.remove_projectile(projectile)

                if self.boss.health <= 0:
                    # Boss defeated
                    self.particle_system.create_explosion(
                        (self.boss.x, self.boss.y),
                        particle_count=100,
                        color=BOSS_ORANGE + (255,)
                    )
                    self.score += 1000
                    self.boss = None
                    self.boss_active = False

            # Check asteroid hit
            for asteroid in self.asteroids[:]:
                if self._point_in_entity(projectile.x, projectile.y, asteroid):
                    asteroid.health -= projectile.damage
                    self.weapon_system.remove_projectile(projectile)

                    if asteroid.health <= 0:
                        self.asteroids.remove(asteroid)
                        self.particle_system.create_explosion(
                            (asteroid.x, asteroid.y),
                            particle_count=20,
                            color=(150, 150, 150, 255)
                        )
                        self.score += 50
                    break

        # Enemy projectiles vs player
        if self.shield_timer <= 0:  # No shield active
            for projectile in self.weapon_system.get_projectiles_by_owner("enemy"):
                if self._point_in_entity(projectile.x, projectile.y, self.player):
                    self.player.health -= projectile.damage
                    self.weapon_system.remove_projectile(projectile)

                    # Hit effect
                    self.particle_system.create_sparks(
                        (self.player.x, self.player.y),
                        particle_count=10
                    )

        # Player vs enemies (collision damage)
        if self.shield_timer <= 0:
            for enemy in self.enemies:
                if self.player.collides_with(enemy):
                    self.player.health -= 20
                    enemy.health = 0  # Destroy enemy

        # Player vs asteroids
        if self.shield_timer <= 0:
            for asteroid in self.asteroids:
                if self.player.collides_with(asteroid):
                    self.player.health -= 30
                    asteroid.health -= 50

        # Player vs powerups
        for powerup in self.powerups[:]:
            if powerup.collides_with_point(self.player.x, self.player.y, 15):
                self._collect_powerup(powerup)
                self.powerups.remove(powerup)

        # Remove off-screen projectiles
        for projectile in self.weapon_system.projectiles[:]:
            if (projectile.x < -50 or projectile.x > self.screen_width + 50 or
                    projectile.y < -50 or projectile.y > self.screen_height + 50):
                self.weapon_system.remove_projectile(projectile)

    def _point_in_entity(self, x: float, y: float, entity: Entity) -> bool:
        """Check if a point is inside an entity."""
        ex, ey, w, h = entity.get_bounds()
        return ex <= x <= ex + w and ey <= y <= ey + h

    def _collect_powerup(self, powerup: PowerUp):
        """Handle powerup collection."""
        if powerup.type == PowerUpType.WEAPON_UPGRADE:
            self.weapon_system.upgrade_weapon()
            self.score += 50
        elif powerup.type == PowerUpType.HEALTH:
            self.player.health = min(self.player.max_health, self.player.health + 30)
            self.score += 30
        elif powerup.type == PowerUpType.SHIELD:
            self.shield_timer = 5.0
            self.score += 40
        elif powerup.type == PowerUpType.RAPID_FIRE:
            self.rapid_fire_timer = 10.0
            self.score += 40

        # Collect effect
        self.particle_system.create_collect_effect(
            (powerup.x, powerup.y),
            particle_count=15,
            color=POWERUP_GREEN + (255,)
        )

    def render(self, screen: pygame.Surface):
        """Render the game."""
        self.screen_width, self.screen_height = screen.get_size()

        # Render parallax background
        self.background.render(screen)

        # Draw stars
        self._draw_stars(screen)

        # Draw asteroids
        for asteroid in self.asteroids:
            self._draw_polygon(
                screen, asteroid, sides=random.randint(5, 8)
            )

        # Draw enemies
        for enemy in self.enemies:
            if enemy.type == EntityType.ENEMY_BASIC:
                self._draw_ship(screen, enemy)
            elif enemy.type == EntityType.ENEMY_FAST:
                self._draw_diamond(screen, enemy)
            else:  # TANK
                self._draw_hexagon(screen, enemy)

            # Health bar
            self._draw_health_bar(screen, enemy)

        # Draw boss
        if self.boss:
            self._draw_boss(screen, self.boss)
            self._draw_health_bar(screen, self.boss, large=True)

        # Draw player
        self._draw_player_ship(screen)

        # Draw projectiles
        for projectile in self.weapon_system.projectiles:
            color = LASER_CYAN if projectile.owner == "player" else LASER_YELLOW
            pygame.draw.circle(
                screen, color,
                (int(projectile.x), int(projectile.y)),
                int(projectile.size)
            )
            # Glow effect
            pygame.draw.circle(
                screen, color,
                (int(projectile.x), int(projectile.y)),
                int(projectile.size * 1.5),
                1
            )

        # Draw powerups
        for powerup in self.powerups:
            self._draw_powerup(screen, powerup)

        # Draw particles
        self.particle_system.render(lambda p: self._render_particle(screen, p))

        # Draw UI
        self._draw_ui(screen)

    def _draw_stars(self, screen: pygame.Surface):
        """Draw animated stars."""
        # Simple star field
        for i in range(50):
            x = (self.camera_x * (0.5 + i % 3 * 0.2) + i * 137) % self.screen_width
            y = (i * 73) % self.screen_height
            size = 1 + i % 3
            alpha = 150 + (i % 100)
            color = (alpha, alpha, alpha + 50)
            pygame.draw.circle(screen, color, (int(x), int(y)), size)

    def _draw_player_ship(self, screen: pygame.Surface):
        """Draw the player ship."""
        # Main body (triangle)
        points = [
            (self.player.x + 20, self.player.y),
            (self.player.x - 15, self.player.y - 12),
            (self.player.x - 15, self.player.y + 12)
        ]
        pygame.draw.polygon(screen, PLAYER_BLUE, points)
        pygame.draw.polygon(screen, LASER_CYAN, points, 2)

        # Shield effect
        if self.shield_timer > 0:
            pygame.draw.circle(
                screen, LASER_CYAN,
                (int(self.player.x), int(self.player.y)),
                25, 2
            )

        # Engine glow
        glow_color = (150, 200, 255)
        pygame.draw.circle(
            screen, glow_color,
            (int(self.player.x - 15), int(self.player.y)),
            6
        )

    def _draw_ship(self, screen: pygame.Surface, entity: Entity):
        """Draw enemy ship."""
        x, y = entity.x, entity.y
        points = [
            (x - 15, y),
            (x + 10, y - 10),
            (x + 10, y + 10)
        ]
        pygame.draw.polygon(screen, entity.color, points)
        pygame.draw.polygon(screen, (255, 255, 255), points, 1)

    def _draw_diamond(self, screen: pygame.Surface, entity: Entity):
        """Draw diamond-shaped enemy."""
        x, y = entity.x, entity.y
        w, h = entity.width / 2, entity.height / 2
        points = [
            (x, y - h),
            (x + w, y),
            (x, y + h),
            (x - w, y)
        ]
        pygame.draw.polygon(screen, entity.color, points)
        pygame.draw.polygon(screen, (255, 255, 255), points, 1)

    def _draw_hexagon(self, screen: pygame.Surface, entity: Entity):
        """Draw hexagonal enemy."""
        x, y = entity.x, entity.y
        size = entity.width / 2
        points = []
        for i in range(6):
            angle = math.radians(60 * i + entity.rotation)
            px = x + size * math.cos(angle)
            py = y + size * math.sin(angle)
            points.append((px, py))
        pygame.draw.polygon(screen, entity.color, points)
        pygame.draw.polygon(screen, (255, 255, 255), points, 2)

    def _draw_polygon(self, screen: pygame.Surface, entity: Entity, sides: int):
        """Draw a polygon (for asteroids)."""
        x, y = entity.x, entity.y
        size = entity.width / 2
        points = []
        for i in range(sides):
            angle = math.radians(360 * i / sides + entity.rotation)
            px = x + size * math.cos(angle)
            py = y + size * math.sin(angle)
            points.append((px, py))
        pygame.draw.polygon(screen, entity.color, points)
        pygame.draw.polygon(screen, (150, 150, 180), points, 2)

    def _draw_boss(self, screen: pygame.Surface, boss: Entity):
        """Draw boss enemy."""
        x, y = boss.x, boss.y
        w, h = boss.width / 2, boss.height / 2

        # Main body
        points = [
            (x - w, y - h),
            (x + w, y - h),
            (x + w, y + h),
            (x - w, y + h)
        ]
        pygame.draw.polygon(screen, boss.color, points)

        # Wings
        wing_points1 = [(x - w, y - h), (x - w - 20, y - h - 20), (x - w, y)]
        wing_points2 = [(x - w, y + h), (x - w - 20, y + h + 20), (x - w, y)]
        pygame.draw.polygon(screen, (255, 100, 50), wing_points1)
        pygame.draw.polygon(screen, (255, 100, 50), wing_points2)

        # Details
        pygame.draw.circle(screen, (255, 50, 50), (int(x), int(y)), 15)
        pygame.draw.polygon(screen, (255, 200, 100), points, 3)

    def _draw_powerup(self, screen: pygame.Surface, powerup: PowerUp):
        """Draw power-up."""
        colors = {
            PowerUpType.WEAPON_UPGRADE: (255, 255, 100),
            PowerUpType.HEALTH: (255, 100, 100),
            PowerUpType.SHIELD: (100, 200, 255),
            PowerUpType.RAPID_FIRE: (255, 150, 50)
        }
        color = colors.get(powerup.type, POWERUP_GREEN)

        # Pulsing effect
        pulse = 1.0 + 0.2 * math.sin(powerup.age * 5)
        size = int(powerup.size * pulse)

        pygame.draw.circle(screen, color, (int(powerup.x), int(powerup.y)), size)
        pygame.draw.circle(screen, (255, 255, 255), (int(powerup.x), int(powerup.y)), size, 2)

    def _draw_health_bar(self, screen: pygame.Surface, entity: Entity, large: bool = False):
        """Draw health bar above entity."""
        bar_width = 40 if not large else 80
        bar_height = 4 if not large else 6
        x = entity.x - bar_width / 2
        y = entity.y - entity.height / 2 - 10

        # Background
        pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height))

        # Health
        health_ratio = entity.health / entity.max_health
        health_width = bar_width * health_ratio
        health_color = (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0)
        pygame.draw.rect(screen, health_color, (x, y, health_width, bar_height))

    def _render_particle(self, screen: pygame.Surface, particle):
        """Render a single particle."""
        pygame.draw.circle(
            screen,
            particle.color[:3],
            (int(particle.x), int(particle.y)),
            max(1, int(particle.size))
        )

    def _draw_ui(self, screen: pygame.Surface):
        """Draw UI elements."""
        font = pygame.font.Font(None, 36)
        small_font = pygame.font.Font(None, 24)

        # Score
        score_text = font.render(f"Score: {self.score}", True, STAR_WHITE)
        screen.blit(score_text, (10, 10))

        # Wave
        wave_text = small_font.render(f"Wave: {self.wave}", True, STAR_WHITE)
        screen.blit(wave_text, (10, 50))

        # Health bar
        bar_x, bar_y = 10, self.screen_height - 40
        bar_width, bar_height = 200, 20

        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        health_ratio = max(0, self.player.health / self.player.max_health)
        health_width = bar_width * health_ratio
        health_color = (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0)
        pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_height))

        health_text = small_font.render(f"HP: {max(0, self.player.health)}/{self.player.max_health}", True, STAR_WHITE)
        screen.blit(health_text, (bar_x + 5, bar_y + 2))

        # Weapon
        weapon_names = {
            WeaponType.SINGLE: "SINGLE",
            WeaponType.DOUBLE: "DOUBLE",
            WeaponType.TRIPLE: "TRIPLE",
            WeaponType.SPREAD: "SPREAD"
        }
        weapon_text = small_font.render(
            f"Weapon: {weapon_names[self.weapon_system.current_weapon]}",
            True, LASER_CYAN
        )
        screen.blit(weapon_text, (self.screen_width - 200, 10))

        # Active effects
        y_offset = 40
        if self.shield_timer > 0:
            shield_text = small_font.render(f"SHIELD: {int(self.shield_timer)}s", True, LASER_CYAN)
            screen.blit(shield_text, (self.screen_width - 200, y_offset))
            y_offset += 30

        if self.rapid_fire_timer > 0:
            rapid_text = small_font.render(f"RAPID FIRE: {int(self.rapid_fire_timer)}s", True, LASER_YELLOW)
            screen.blit(rapid_text, (self.screen_width - 200, y_offset))

        # Boss warning
        if self.boss_active and self.boss:
            boss_text = font.render("!!! BOSS BATTLE !!!", True, BOSS_ORANGE)
            text_rect = boss_text.get_rect(center=(self.screen_width // 2, 30))
            screen.blit(boss_text, text_rect)

        # Game over
        if self.game_over:
            game_over_text = font.render("GAME OVER - Press R to Restart", True, (255, 50, 50))
            text_rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(game_over_text, text_rect)

        if self.win:
            win_text = font.render("VICTORY! - Press R to Restart", True, (100, 255, 100))
            text_rect = win_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(win_text, text_rect)
