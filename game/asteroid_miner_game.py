"""
Asteroid Miner - Space resource collection with combat
Created by Claude Code for Error Boundaries engine

Mine asteroids for resources, fight off pirates, upgrade your ship, and sell resources at the station.
"""

import pygame
import math
import random
from typing import List, Tuple, Dict, Optional

# Import utilities
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from utils.mining_system import (
    Asteroid, AsteroidField, MiningLaser, RESOURCES,
    create_mining_particles
)
from utils.resource_management import (
    CargoHold, TradingStation, ResourceTracker, calculate_cargo_value
)
from utils.ship_upgrade import (
    ShipStats, ShipLoadout, UpgradeManager, UpgradeType
)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
GREEN = (50, 200, 50)
DARK_GREEN = (20, 100, 20)
RED = (255, 50, 50)
ORANGE = (255, 150, 50)
YELLOW = (255, 255, 50)
CYAN = (50, 200, 255)
BLUE = (100, 150, 255)
PURPLE = (200, 50, 255)


class PlayerShip:
    """Player's mining ship."""

    def __init__(self, x: float, y: float):
        """Initialize player ship."""
        self.x = x
        self.y = y
        self.angle = 0.0  # Facing angle in radians
        self.vx = 0.0
        self.vy = 0.0
        self.size = 15

        # Ship loadout and stats
        self.loadout = ShipLoadout()
        self.stats = self.loadout.stats

        # Cargo
        self.cargo = CargoHold(capacity=self.stats.cargo_capacity)

        # Mining
        self.mining_laser: Optional[MiningLaser] = None
        self.target_asteroid: Optional[Asteroid] = None

        # Combat
        self.fire_timer = 0.0
        self.projectiles: List['Projectile'] = []

        # Movement damping
        self.damping = 0.95

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int],
               asteroid_field: AsteroidField) -> None:
        """Update player ship."""
        # Rotation
        if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
            self.angle += self.stats.rotation_speed * dt
        if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
            self.angle -= self.stats.rotation_speed * dt

        # Forward/backward movement
        if keys.get(pygame.K_w) or keys.get(pygame.K_UP):
            # Move in facing direction
            self.vx += math.cos(self.angle) * self.stats.engine_speed * dt
            self.vy += math.sin(self.angle) * self.stats.engine_speed * dt
        if keys.get(pygame.K_s) or keys.get(pygame.K_DOWN):
            # Reverse
            self.vx -= math.cos(self.angle) * self.stats.engine_speed * 0.5 * dt
            self.vy -= math.sin(self.angle) * self.stats.engine_speed * 0.5 * dt

        # Apply damping
        self.vx *= self.damping
        self.vy *= self.damping

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Update fire timer
        if self.fire_timer > 0:
            self.fire_timer -= dt

        # Update shield regeneration
        self.loadout.update_shields(dt)

        # Mining with space key
        if keys.get(pygame.K_SPACE) and not self.cargo.is_full():
            # Find nearest asteroid in range
            target = asteroid_field.find_nearest_asteroid(
                self.x, self.y, self.stats.mining_range
            )

            if target:
                self.target_asteroid = target
                # Create or update laser
                if self.mining_laser is None:
                    self.mining_laser = MiningLaser(
                        self.x, self.y, target.x, target.y,
                        self.stats.mining_power, self.stats.mining_range
                    )
                else:
                    self.mining_laser.update(dt, self.x, self.y, target.x, target.y)

                # Mine the asteroid
                resources = target.mine(self.stats.mining_power, dt)
                if resources > 0:
                    self.cargo.add_resource(target.resource_type, resources)
            else:
                self.mining_laser = None
                self.target_asteroid = None
        else:
            self.mining_laser = None
            self.target_asteroid = None

        # Update cargo capacity from stats
        self.cargo.capacity = self.stats.cargo_capacity

    def fire_weapon(self, target_x: float, target_y: float) -> Optional['Projectile']:
        """Fire weapon at target."""
        if self.fire_timer > 0:
            return None

        # Calculate direction
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < 0.001:
            return None

        # Create projectile
        vx = (dx / distance) * self.stats.weapon_projectile_speed
        vy = (dy / distance) * self.stats.weapon_projectile_speed

        self.fire_timer = self.stats.weapon_fire_rate

        return Projectile(
            self.x, self.y, vx, vy, self.stats.weapon_damage,
            CYAN, owner='player'
        )

    def take_damage(self, damage: int) -> None:
        """Take damage."""
        self.loadout.take_damage(damage)


class Projectile:
    """Weapon projectile."""

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 damage: int, color: Tuple[int, int, int], owner: str = 'player'):
        """Initialize projectile."""
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.color = color
        self.owner = owner
        self.radius = 4
        self.lifetime = 3.0
        self.age = 0.0
        self.is_active = True

    def update(self, dt: float) -> None:
        """Update projectile."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt

        if self.age >= self.lifetime:
            self.is_active = False

    def collides_with_point(self, x: float, y: float, radius: float) -> bool:
        """Check collision with circular object."""
        dx = x - self.x
        dy = y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= (self.radius + radius)


class Pirate:
    """Pirate ship that attacks the player."""

    def __init__(self, x: float, y: float, pirate_type: str = "basic"):
        """Initialize pirate."""
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.size = 12
        self.pirate_type = pirate_type

        # Combat stats
        self.max_health = 5
        self.health = 5
        self.damage = 10
        self.speed = 150.0
        self.fire_rate = 1.5
        self.fire_timer = 0.0
        self.attack_range = 300.0

        # Type variations
        if pirate_type == "fast":
            self.color = ORANGE
            self.speed = 250.0
            self.max_health = 3
            self.health = 3
            self.fire_rate = 1.0
        elif pirate_type == "tank":
            self.color = PURPLE
            self.speed = 100.0
            self.max_health = 12
            self.health = 12
            self.damage = 20
            self.size = 16
        else:  # basic
            self.color = RED

        self.is_active = True

    def update(self, dt: float, target_x: float, target_y: float) -> None:
        """Update pirate AI."""
        # Move towards target
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 100:  # Keep some distance
            # Normalize and move
            if distance > 0:
                self.vx = (dx / distance) * self.speed
                self.vy = (dy / distance) * self.speed

            self.x += self.vx * dt
            self.y += self.vy * dt

        # Update angle to face target
        if distance > 0:
            self.angle = math.atan2(dy, dx)

        # Update fire timer
        if self.fire_timer > 0:
            self.fire_timer -= dt

    def can_fire(self) -> bool:
        """Check if can fire."""
        return self.fire_timer <= 0

    def fire_at_target(self, target_x: float, target_y: float) -> Optional[Projectile]:
        """Fire at target."""
        if not self.can_fire():
            return None

        # Check range
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > self.attack_range:
            return None

        # Fire
        if distance > 0:
            vx = (dx / distance) * 400.0
            vy = (dy / distance) * 400.0

            self.fire_timer = self.fire_rate

            return Projectile(
                self.x, self.y, vx, vy, self.damage,
                ORANGE, owner='pirate'
            )

        return None

    def take_damage(self, damage: int) -> None:
        """Take damage."""
        self.health -= damage
        if self.health <= 0:
            self.is_active = False


class Particle:
    """Visual particle effect."""

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 color: Tuple[int, int, int], lifetime: float = 0.5):
        """Initialize particle."""
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.age = 0.0
        self.size = random.uniform(2, 5)

    def update(self, dt: float) -> bool:
        """Update particle. Returns True if still alive."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        self.vx *= 0.95
        self.vy *= 0.95
        return self.age < self.lifetime

    def get_alpha(self) -> float:
        """Get alpha based on lifetime."""
        return 1.0 - (self.age / self.lifetime)


class AsteroidMinerGame:
    """Main game controller."""

    def __init__(self):
        """Initialize game."""
        # Game state
        self.game_over = False
        self.paused = False
        self.credits = 500  # Starting credits
        self.score = 0
        self.wave = 0
        self.pirates_killed = 0

        # Screen dimensions (updated in render)
        self.screen_width = 800
        self.screen_height = 600

        # Player
        self.player = PlayerShip(400, 300)

        # Asteroid field
        self.asteroid_field = AsteroidField(800, 600, asteroid_count=40)

        # Trading station
        self.station = TradingStation(400, 300, radius=100, name="Mining Station Alpha")

        # Resource tracker
        self.tracker = ResourceTracker()

        # Pirates
        self.pirates: List[Pirate] = []
        self.pirate_spawn_timer = 0.0
        self.pirate_spawn_interval = 15.0  # Spawn every 15 seconds
        self.difficulty_multiplier = 1.0

        # Projectiles
        self.projectiles: List[Projectile] = []

        # Particles
        self.particles: List[Particle] = []

        # UI state
        self.at_station = False
        self.show_upgrades = False

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int]) -> None:
        """Update game state."""
        if self.game_over or self.paused:
            return

        # Update player
        self.player.update(dt, keys, mouse_pos, self.asteroid_field)

        # Player shooting (mouse click handled separately, use left shift for auto-fire)
        if keys.get(pygame.K_LSHIFT):
            # Auto-fire at nearest pirate
            if self.pirates:
                nearest = min(
                    self.pirates,
                    key=lambda p: math.hypot(p.x - self.player.x, p.y - self.player.y)
                )
                projectile = self.player.fire_weapon(nearest.x, nearest.y)
                if projectile:
                    self.projectiles.append(projectile)

        # Update asteroid field
        self.asteroid_field.update(dt)

        # Replenish asteroids if needed
        self.asteroid_field.replenish_field(min_asteroids=25)

        # Check if at station
        self.at_station = self.station.contains_point(self.player.x, self.player.y)

        # Sell all cargo at station (press E)
        if self.at_station and keys.get(pygame.K_e) and not self.player.cargo.is_empty():
            self._sell_all_cargo()

        # Toggle upgrade menu (press U at station)
        if self.at_station and keys.get(pygame.K_u):
            self.show_upgrades = not self.show_upgrades

        # Pirate spawning
        self.pirate_spawn_timer += dt
        if self.pirate_spawn_timer >= self.pirate_spawn_interval:
            self._spawn_pirates()
            self.pirate_spawn_timer = 0.0
            self.wave += 1
            self.difficulty_multiplier += 0.1

        # Update pirates
        for pirate in self.pirates[:]:
            pirate.update(dt, self.player.x, self.player.y)

            # Pirate shooting
            projectile = pirate.fire_at_target(self.player.x, self.player.y)
            if projectile:
                self.projectiles.append(projectile)

            # Remove dead pirates
            if not pirate.is_active:
                self.pirates.remove(pirate)
                self.pirates_killed += 1
                self.score += 100
                self._create_explosion(pirate.x, pirate.y, pirate.color, 20)

        # Update projectiles
        for proj in self.projectiles[:]:
            proj.update(dt)

            if not proj.is_active:
                self.projectiles.remove(proj)
                continue

            # Check collisions
            if proj.owner == 'player':
                # Hit pirates
                for pirate in self.pirates:
                    if proj.collides_with_point(pirate.x, pirate.y, pirate.size):
                        pirate.take_damage(proj.damage)
                        proj.is_active = False
                        self._create_explosion(proj.x, proj.y, YELLOW, 8)
                        break
            else:  # pirate projectile
                # Hit player
                if proj.collides_with_point(self.player.x, self.player.y, self.player.size):
                    self.player.take_damage(proj.damage)
                    proj.is_active = False
                    self._create_explosion(proj.x, proj.y, ORANGE, 10)

        # Update particles
        self.particles = [p for p in self.particles if p.update(dt)]

        # Check for game over
        if self.player.loadout.is_destroyed():
            self.game_over = True

        # Wrap player position
        self._wrap_position()

    def _sell_all_cargo(self) -> None:
        """Sell all cargo at station."""
        total_earned = 0

        for resource_type, amount in list(self.player.cargo.contents.items()):
            value = self.station.sell_resource_to_station(resource_type, amount)
            total_earned += value
            self.tracker.record_sale(resource_type, amount, value)
            self.player.cargo.remove_resource(resource_type, amount)

        self.credits += total_earned
        self.score += total_earned

    def _spawn_pirates(self) -> None:
        """Spawn a wave of pirates."""
        # Spawn 1-3 pirates based on difficulty
        count = min(3, 1 + int(self.wave / 3))

        for _ in range(count):
            # Spawn at random edge
            edge = random.choice(['top', 'bottom', 'left', 'right'])

            if edge == 'top':
                x = random.uniform(0, self.screen_width)
                y = -50
            elif edge == 'bottom':
                x = random.uniform(0, self.screen_width)
                y = self.screen_height + 50
            elif edge == 'left':
                x = -50
                y = random.uniform(0, self.screen_height)
            else:  # right
                x = self.screen_width + 50
                y = random.uniform(0, self.screen_height)

            # Random pirate type
            types = ["basic", "basic", "fast", "tank"]
            pirate_type = random.choice(types)

            pirate = Pirate(x, y, pirate_type)
            self.pirates.append(pirate)

    def _create_explosion(self, x: float, y: float, color: Tuple[int, int, int],
                         count: int) -> None:
        """Create explosion particles."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, vx, vy, color))

    def _wrap_position(self) -> None:
        """Wrap player position around screen edges."""
        if self.player.x < -20:
            self.player.x = self.screen_width + 20
        elif self.player.x > self.screen_width + 20:
            self.player.x = -20

        if self.player.y < -20:
            self.player.y = self.screen_height + 20
        elif self.player.y > self.screen_height + 20:
            self.player.y = -20

    def render(self, screen: pygame.Surface) -> None:
        """Render the game."""
        self.screen_width, self.screen_height = screen.get_size()

        # Update field size
        self.asteroid_field.width = self.screen_width
        self.asteroid_field.height = self.screen_height

        # Clear screen (space background)
        screen.fill(BLACK)

        # Draw starfield
        for i in range(100):
            star_x = (i * 173) % self.screen_width
            star_y = (i * 241) % self.screen_height
            brightness = (i * 37) % 100 + 155
            pygame.draw.circle(screen, (brightness, brightness, brightness), (star_x, star_y), 1)

        # Draw trading station
        self._render_station(screen)

        # Draw asteroids
        for asteroid in self.asteroid_field.asteroids:
            self._render_asteroid(screen, asteroid)

        # Draw mining laser
        if self.player.mining_laser:
            laser = self.player.mining_laser
            pygame.draw.line(
                screen, laser.get_color_with_pulse(),
                (int(laser.start_x), int(laser.start_y)),
                (int(laser.end_x), int(laser.end_y)),
                laser.width
            )

        # Draw particles
        for particle in self.particles:
            alpha = particle.get_alpha()
            color = tuple(int(c * alpha) for c in particle.color)
            pygame.draw.circle(screen, color, (int(particle.x), int(particle.y)), int(particle.size))

        # Draw projectiles
        for proj in self.projectiles:
            pygame.draw.circle(screen, proj.color, (int(proj.x), int(proj.y)), proj.radius)

        # Draw pirates
        for pirate in self.pirates:
            self._render_pirate(screen, pirate)

        # Draw player
        self._render_player(screen)

        # Draw UI
        self._render_ui(screen)

    def _render_asteroid(self, screen: pygame.Surface, asteroid: Asteroid) -> None:
        """Render an asteroid."""
        # Draw asteroid shape
        if asteroid.vertices:
            points = []
            for vx, vy in asteroid.vertices:
                # Rotate vertices
                angle = math.radians(asteroid.rotation)
                rx = vx * math.cos(angle) - vy * math.sin(angle)
                ry = vx * math.sin(angle) + vy * math.cos(angle)
                points.append((asteroid.x + rx, asteroid.y + ry))

            pygame.draw.polygon(screen, GRAY, points)
            pygame.draw.polygon(screen, asteroid.resource.color, points, 2)

    def _render_station(self, screen: pygame.Surface) -> None:
        """Render trading station."""
        # Station body
        pygame.draw.circle(screen, BLUE, (int(self.station.x), int(self.station.y)),
                          int(self.station.radius))
        pygame.draw.circle(screen, CYAN, (int(self.station.x), int(self.station.y)),
                          int(self.station.radius), 3)

        # Station details
        for i in range(8):
            angle = (i / 8) * 2 * math.pi
            x1 = self.station.x + math.cos(angle) * (self.station.radius - 10)
            y1 = self.station.y + math.sin(angle) * (self.station.radius - 10)
            x2 = self.station.x + math.cos(angle) * self.station.radius
            y2 = self.station.y + math.sin(angle) * self.station.radius
            pygame.draw.line(screen, CYAN, (x1, y1), (x2, y2), 2)

    def _render_player(self, screen: pygame.Surface) -> None:
        """Render player ship."""
        # Ship triangle
        size = self.player.size
        points = [
            (self.player.x + math.cos(self.player.angle) * size,
             self.player.y + math.sin(self.player.angle) * size),
            (self.player.x + math.cos(self.player.angle + 2.5) * size * 0.6,
             self.player.y + math.sin(self.player.angle + 2.5) * size * 0.6),
            (self.player.x + math.cos(self.player.angle - 2.5) * size * 0.6,
             self.player.y + math.sin(self.player.angle - 2.5) * size * 0.6),
        ]
        pygame.draw.polygon(screen, GREEN, points)
        pygame.draw.polygon(screen, WHITE, points, 2)

        # Shield effect
        if self.player.loadout.shield > 0:
            shield_alpha = int(100 * self.player.loadout.get_shield_percentage())
            shield_surf = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, (50, 150, 255, shield_alpha),
                             (int(self.player.x), int(self.player.y)), size + 5, 2)
            screen.blit(shield_surf, (0, 0))

    def _render_pirate(self, screen: pygame.Surface, pirate: Pirate) -> None:
        """Render pirate ship."""
        size = pirate.size
        points = [
            (pirate.x + math.cos(pirate.angle) * size,
             pirate.y + math.sin(pirate.angle) * size),
            (pirate.x + math.cos(pirate.angle + 2.3) * size * 0.7,
             pirate.y + math.sin(pirate.angle + 2.3) * size * 0.7),
            (pirate.x + math.cos(pirate.angle - 2.3) * size * 0.7,
             pirate.y + math.sin(pirate.angle - 2.3) * size * 0.7),
        ]
        pygame.draw.polygon(screen, pirate.color, points)
        pygame.draw.polygon(screen, DARK_GRAY, points, 2)

        # Health bar
        if pirate.health < pirate.max_health:
            bar_width = 30
            bar_height = 4
            bar_x = int(pirate.x - bar_width // 2)
            bar_y = int(pirate.y - size - 10)
            fill_width = int(bar_width * (pirate.health / pirate.max_health))

            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, RED, (bar_x, bar_y, fill_width, bar_height))

    def _render_ui(self, screen: pygame.Surface) -> None:
        """Render UI elements."""
        font = pygame.font.Font(None, 28)
        small_font = pygame.font.Font(None, 20)

        # Credits
        credits_text = font.render(f"Credits: {self.credits}", True, YELLOW)
        screen.blit(credits_text, (10, 10))

        # Score
        score_text = small_font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 40))

        # Cargo
        cargo_pct = int(self.player.cargo.get_fill_percentage() * 100)
        cargo_text = small_font.render(
            f"Cargo: {self.player.cargo.get_used_space()}/{self.player.cargo.capacity} ({cargo_pct}%)",
            True, CYAN
        )
        screen.blit(cargo_text, (10, 65))

        # Hull and Shield
        hull_pct = int(self.player.loadout.get_hull_percentage() * 100)
        shield_pct = int(self.player.loadout.get_shield_percentage() * 100)

        hull_text = small_font.render(f"Hull: {hull_pct}%", True, GREEN if hull_pct > 50 else RED)
        screen.blit(hull_text, (10, 90))

        shield_text = small_font.render(f"Shield: {shield_pct}%", True, CYAN)
        screen.blit(shield_text, (10, 110))

        # Wave
        wave_text = small_font.render(f"Wave: {self.wave}", True, WHITE)
        screen.blit(wave_text, (10, 135))

        # At station message
        if self.at_station:
            msg = font.render("AT STATION - Press E to sell | Press U for upgrades", True, YELLOW)
            rect = msg.get_rect(center=(self.screen_width // 2, 50))
            screen.blit(msg, rect)

        # Controls
        help_font = pygame.font.Font(None, 18)
        controls = [
            "WASD/Arrows: Move | Space: Mine | Shift: Auto-fire",
            "E: Sell at station | U: Upgrades | R: Restart"
        ]
        for i, text in enumerate(controls):
            help_text = help_font.render(text, True, GRAY)
            screen.blit(help_text, (10, self.screen_height - 40 + i * 20))

        # Game over
        if self.game_over:
            big_font = pygame.font.Font(None, 72)
            game_over_text = big_font.render("SHIP DESTROYED", True, RED)
            rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(game_over_text, rect)

            final_score = font.render(f"Final Score: {self.score}", True, YELLOW)
            rect2 = final_score.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 60))
            screen.blit(final_score, rect2)

            restart = font.render("Press R to Restart", True, WHITE)
            rect3 = restart.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 100))
            screen.blit(restart, rect3)


# Standalone game interface for HTTP API
def create_game():
    """Create a new game instance."""
    return AsteroidMinerGame()


def game_update(game, dt, keys, mouse_pos):
    """Update game state."""
    # Handle restart
    if game.game_over and keys.get(pygame.K_r):
        return AsteroidMinerGame()

    # Handle upgrades (number keys 1-8 at station)
    if game.at_station and game.show_upgrades:
        upgrade_keys = [
            (pygame.K_1, "mining_power"),
            (pygame.K_2, "mining_range"),
            (pygame.K_3, "cargo_capacity"),
            (pygame.K_4, "engine_speed"),
            (pygame.K_5, "weapon_damage"),
            (pygame.K_6, "weapon_fire_rate"),
            (pygame.K_7, "shield_capacity"),
            (pygame.K_8, "hull_armor"),
        ]

        for key, upgrade_id in upgrade_keys:
            if keys.get(key):
                success, remaining = game.player.loadout.upgrade_manager.purchase_upgrade(
                    upgrade_id, game.credits
                )
                if success:
                    game.credits = remaining

    game.update(dt, keys, mouse_pos)
    return game


def game_render(game, screen):
    """Render game."""
    game.render(screen)


# Standalone test
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("Asteroid Miner")
    clock = pygame.time.Clock()

    game = AsteroidMinerGame()
    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        # Get input
        keys_pressed = pygame.key.get_pressed()
        keys_dict = {k: keys_pressed[k] for k in range(len(keys_pressed))}
        mouse_pos = pygame.mouse.get_pos()

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Update
        game = game_update(game, dt, keys_dict, mouse_pos)

        # Render
        game.render(screen)

        pygame.display.flip()

    pygame.quit()
