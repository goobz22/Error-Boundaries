"""
Void Defenders - Protect planets from invading ships
Created by Claude Code for Error Boundaries engine

Circular defense game where you orbit a planet and shoot incoming enemies.
"""

import pygame
import math
import random
from typing import List, Tuple, Dict, Optional

# Import utilities
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from utils.orbital_mechanics import (
    calculate_orbit_position,
    calculate_orbital_velocity,
    calculate_angle_from_position,
    calculate_distance
)
from utils.planet_defense import Planet, Shield, calculate_interception_point
from utils.wave_spawner import WaveSpawner, EnemySpawn

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (50, 200, 50)
DARK_GREEN = (20, 100, 20)
RED = (255, 50, 50)
DARK_RED = (150, 20, 20)
YELLOW = (255, 255, 50)
CYAN = (50, 200, 255)
BLUE = (50, 100, 255)
PURPLE = (200, 50, 255)
ORANGE = (255, 150, 50)


class Player:
    """Player ship that orbits the planet."""

    def __init__(self, planet_x: float, planet_y: float, orbit_radius: float):
        """
        Initialize player.

        Args:
            planet_x: Planet X position
            planet_y: Planet Y position
            orbit_radius: Orbital radius
        """
        self.planet_x = planet_x
        self.planet_y = planet_y
        self.orbit_radius = orbit_radius
        self.angle = 0.0  # Current orbital angle
        self.angular_speed = 2.0  # Radians per second
        self.x = planet_x + orbit_radius
        self.y = planet_y

        # Combat stats
        self.fire_rate = 0.2  # Seconds between shots
        self.fire_timer = 0.0
        self.projectile_speed = 600.0
        self.damage = 1

        # Upgrades
        self.level = 1
        self.upgrade_points = 0

    def update(self, dt: float, keys: Dict) -> None:
        """
        Update player position and state.

        Args:
            dt: Delta time
            keys: Keyboard state
        """
        # Orbital movement (A/D or Left/Right)
        if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
            self.angle += self.angular_speed * dt
        if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
            self.angle -= self.angular_speed * dt

        # Update position on orbit
        self.x, self.y = calculate_orbit_position(
            self.planet_x,
            self.planet_y,
            self.orbit_radius,
            self.angle
        )

        # Update fire timer
        if self.fire_timer > 0:
            self.fire_timer -= dt

    def can_fire(self) -> bool:
        """Check if player can fire."""
        return self.fire_timer <= 0

    def fire(self, target_x: float, target_y: float) -> Optional['Projectile']:
        """
        Fire a projectile towards target.

        Args:
            target_x: Target X position
            target_y: Target Y position

        Returns:
            Projectile instance or None
        """
        if not self.can_fire():
            return None

        # Calculate direction to target
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < 0.001:
            return None

        # Normalize and scale by projectile speed
        vx = (dx / distance) * self.projectile_speed
        vy = (dy / distance) * self.projectile_speed

        # Reset fire timer
        self.fire_timer = self.fire_rate

        return Projectile(self.x, self.y, vx, vy, self.damage, CYAN)

    def apply_upgrade(self, upgrade_type: str) -> bool:
        """
        Apply an upgrade.

        Args:
            upgrade_type: Type of upgrade

        Returns:
            True if upgrade was applied
        """
        if self.upgrade_points <= 0:
            return False

        if upgrade_type == "fire_rate":
            self.fire_rate *= 0.85  # 15% faster
            self.upgrade_points -= 1
            return True
        elif upgrade_type == "damage":
            self.damage += 1
            self.upgrade_points -= 1
            return True
        elif upgrade_type == "speed":
            self.angular_speed *= 1.2
            self.upgrade_points -= 1
            return True

        return False


class Projectile:
    """Player or enemy projectile."""

    def __init__(self, x: float, y: float, vx: float, vy: float, damage: int, color: Tuple[int, int, int]):
        """Initialize projectile."""
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.color = color
        self.radius = 3
        self.lifetime = 3.0  # Seconds
        self.age = 0.0
        self.is_active = True

    def update(self, dt: float) -> None:
        """Update projectile position."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt

        if self.age >= self.lifetime:
            self.is_active = False


class Enemy:
    """Enemy ship attacking the planet."""

    def __init__(self, x: float, y: float, vx: float, vy: float, enemy_type: str, health: int):
        """Initialize enemy."""
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.enemy_type = enemy_type
        self.max_health = health
        self.health = health
        self.radius = 10
        self.is_active = True
        self.damage_to_planet = 10

        # Type-specific properties
        if enemy_type == "fast":
            self.color = ORANGE
            self.radius = 8
            self.vx *= 1.5
            self.vy *= 1.5
        elif enemy_type == "tank":
            self.color = PURPLE
            self.radius = 14
            self.damage_to_planet = 20
        else:  # basic
            self.color = RED

    def update(self, dt: float, planet_x: float, planet_y: float) -> None:
        """
        Update enemy position.

        Args:
            dt: Delta time
            planet_x: Planet X position
            planet_y: Planet Y position
        """
        # Move towards planet
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Slight course correction towards planet
        dx = planet_x - self.x
        dy = planet_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 0:
            correction_force = 50.0 * dt
            self.vx += (dx / distance) * correction_force
            self.vy += (dy / distance) * correction_force

    def take_damage(self, damage: int) -> None:
        """Apply damage to enemy."""
        self.health -= damage
        if self.health <= 0:
            self.is_active = False

    def collides_with_point(self, x: float, y: float) -> bool:
        """Check collision with point."""
        distance = calculate_distance(self.x, self.y, x, y)
        return distance <= self.radius


class Particle:
    """Visual particle effect."""

    def __init__(self, x: float, y: float, vx: float, vy: float, color: Tuple[int, int, int], lifetime: float = 0.5):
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
        """
        Update particle.

        Returns:
            True if still alive
        """
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        self.vx *= 0.95  # Damping
        self.vy *= 0.95

        return self.age < self.lifetime

    def get_alpha(self) -> float:
        """Get alpha based on lifetime."""
        return 1.0 - (self.age / self.lifetime)


class VoidDefendersGame:
    """Main game controller for Void Defenders."""

    def __init__(self):
        """Initialize game."""
        # Game state
        self.game_over = False
        self.victory = False
        self.score = 0
        self.wave_number = 0
        self.between_waves = True
        self.wave_countdown = 3.0
        self.kills = 0

        # Planet (center of screen)
        self.planet_x = 400
        self.planet_y = 300
        self.planet = Planet(self.planet_x, self.planet_y, 50, max_health=100)
        self.shield = Shield(self.planet, capacity=50)

        # Player
        self.player = Player(self.planet_x, self.planet_y, orbit_radius=100)

        # Wave spawner
        self.wave_spawner = WaveSpawner(
            self.planet_x,
            self.planet_y,
            spawn_distance=500
        )

        # Game objects
        self.enemies: List[Enemy] = []
        self.projectiles: List[Projectile] = []
        self.particles: List[Particle] = []

        # Auto-fire
        self.auto_fire = True

    def start_next_wave(self) -> None:
        """Start the next wave."""
        self.wave_number += 1
        self.wave_spawner.start_wave(self.wave_number)
        self.between_waves = False
        self.wave_countdown = 3.0

        # Give upgrade point every wave
        self.player.upgrade_points += 1

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int]) -> None:
        """
        Update game state.

        Args:
            dt: Delta time
            keys: Keyboard state
            mouse_pos: Mouse position (x, y)
        """
        if self.game_over or self.victory:
            return

        # Check for wave start
        if self.between_waves:
            self.wave_countdown -= dt
            if self.wave_countdown <= 0:
                self.start_next_wave()

        # Update player
        self.player.update(dt, keys)

        # Update shield
        self.shield.update(dt)

        # Player shooting
        if keys.get(pygame.K_SPACE) or (self.auto_fire and len(self.enemies) > 0):
            if self.auto_fire:
                # Auto-target nearest enemy
                nearest_enemy = min(
                    self.enemies,
                    key=lambda e: calculate_distance(self.player.x, self.player.y, e.x, e.y),
                    default=None
                )
                if nearest_enemy:
                    # Lead the target
                    intercept = calculate_interception_point(
                        nearest_enemy.x, nearest_enemy.y,
                        nearest_enemy.vx, nearest_enemy.vy,
                        self.player.x, self.player.y,
                        self.player.projectile_speed
                    )
                    if intercept:
                        projectile = self.player.fire(intercept[0], intercept[1])
                        if projectile:
                            self.projectiles.append(projectile)
            else:
                # Manual aiming with mouse
                projectile = self.player.fire(mouse_pos[0], mouse_pos[1])
                if projectile:
                    self.projectiles.append(projectile)

        # Update wave spawner
        new_spawns = self.wave_spawner.update(dt)
        for spawn in new_spawns:
            enemy = Enemy(
                spawn.x, spawn.y,
                spawn.vx, spawn.vy,
                spawn.enemy_type,
                spawn.health
            )
            self.enemies.append(enemy)

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(dt, self.planet_x, self.planet_y)

            # Check collision with planet
            if self.planet.contains_point(enemy.x, enemy.y):
                # Damage planet
                remaining_damage = self.shield.absorb_damage(enemy.damage_to_planet)
                if remaining_damage > 0:
                    self.planet.take_damage(remaining_damage)

                # Remove enemy
                enemy.is_active = False
                self.enemies.remove(enemy)

                # Create explosion particles
                self._create_explosion(enemy.x, enemy.y, enemy.color, 15)

                # Check for planet destruction
                if self.planet.is_destroyed:
                    self.game_over = True

        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile.update(dt)

            if not projectile.is_active:
                self.projectiles.remove(projectile)
                continue

            # Check collision with enemies
            hit = False
            for enemy in self.enemies[:]:
                if enemy.collides_with_point(projectile.x, projectile.y):
                    enemy.take_damage(projectile.damage)
                    projectile.is_active = False
                    hit = True

                    # Create hit particles
                    self._create_explosion(projectile.x, projectile.y, YELLOW, 5)

                    if not enemy.is_active:
                        self.enemies.remove(enemy)
                        self.score += 100
                        self.kills += 1

                        # Create death explosion
                        self._create_explosion(enemy.x, enemy.y, enemy.color, 20)

                    break

            if hit and projectile in self.projectiles:
                self.projectiles.remove(projectile)

        # Update particles
        self.particles = [p for p in self.particles if p.update(dt)]

        # Check for wave completion
        if not self.between_waves and self.wave_spawner.is_wave_complete() and len(self.enemies) == 0:
            self.between_waves = True
            self.wave_countdown = 3.0

        # Check for victory (survived 10 waves)
        if self.wave_number >= 10 and self.between_waves and len(self.enemies) == 0:
            self.victory = True

    def _create_explosion(self, x: float, y: float, color: Tuple[int, int, int], count: int) -> None:
        """Create explosion particle effect."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, vx, vy, color))

    def render(self, screen: pygame.Surface) -> None:
        """
        Render the game.

        Args:
            screen: Pygame surface to render to
        """
        screen_width, screen_height = screen.get_size()

        # Update center position based on screen size
        self.planet_x = screen_width // 2
        self.planet_y = screen_height // 2
        self.planet.x = self.planet_x
        self.planet.y = self.planet_y
        self.player.planet_x = self.planet_x
        self.player.planet_y = self.planet_y
        self.wave_spawner.center_x = self.planet_x
        self.wave_spawner.center_y = self.planet_y

        # Clear screen (space background)
        screen.fill(BLACK)

        # Draw starfield effect
        for i in range(50):
            star_x = (i * 173) % screen_width
            star_y = (i * 241) % screen_height
            brightness = (i * 37) % 100 + 155
            pygame.draw.circle(screen, (brightness, brightness, brightness), (star_x, star_y), 1)

        # Draw orbit path
        pygame.draw.circle(screen, (30, 30, 30), (int(self.planet_x), int(self.planet_y)),
                          int(self.player.orbit_radius), 1)

        # Draw shield
        if self.shield.active and self.shield.capacity > 0:
            shield_alpha = int(100 * self.shield.get_capacity_percentage())
            shield_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            shield_color = (50, 150, 255, shield_alpha)
            pygame.draw.circle(shield_surface, shield_color,
                             (int(self.planet_x), int(self.planet_y)),
                             int(self.planet.radius + 10), 3)
            screen.blit(shield_surface, (0, 0))

        # Draw planet
        # Planet glow
        for i in range(3):
            glow_radius = int(self.planet.radius + 10 - i * 3)
            alpha = 30 - i * 10
            glow_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*GREEN, alpha),
                             (int(self.planet_x), int(self.planet_y)), glow_radius)
            screen.blit(glow_surface, (0, 0))

        # Planet body
        pygame.draw.circle(screen, GREEN, (int(self.planet_x), int(self.planet_y)), int(self.planet.radius))
        pygame.draw.circle(screen, DARK_GREEN, (int(self.planet_x), int(self.planet_y)), int(self.planet.radius), 2)

        # Draw planet health bar
        bar_width = 100
        bar_height = 10
        bar_x = int(self.planet_x - bar_width // 2)
        bar_y = int(self.planet_y + self.planet.radius + 20)
        health_width = int(bar_width * self.planet.get_health_percentage())

        pygame.draw.rect(screen, DARK_RED, (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)

        # Draw particles
        for particle in self.particles:
            alpha = particle.get_alpha()
            color = tuple(int(c * alpha) for c in particle.color)
            pygame.draw.circle(screen, color, (int(particle.x), int(particle.y)), int(particle.size))

        # Draw enemies
        for enemy in self.enemies:
            pygame.draw.circle(screen, enemy.color, (int(enemy.x), int(enemy.y)), enemy.radius)
            pygame.draw.circle(screen, DARK_RED, (int(enemy.x), int(enemy.y)), enemy.radius, 2)

            # Health bar for tanks
            if enemy.enemy_type == "tank" and enemy.health < enemy.max_health:
                hp_width = 20
                hp_height = 3
                hp_x = int(enemy.x - hp_width // 2)
                hp_y = int(enemy.y - enemy.radius - 5)
                hp_fill = int(hp_width * (enemy.health / enemy.max_health))
                pygame.draw.rect(screen, RED, (hp_x, hp_y, hp_fill, hp_height))

        # Draw projectiles
        for projectile in self.projectiles:
            pygame.draw.circle(screen, projectile.color, (int(projectile.x), int(projectile.y)), projectile.radius)
            # Trail effect
            pygame.draw.circle(screen, (*projectile.color[:3], 100), (int(projectile.x - projectile.vx * 0.02),
                                                                      int(projectile.y - projectile.vy * 0.02)), 2)

        # Draw player
        # Player ship (triangle pointing outward from planet)
        angle_to_planet = math.atan2(self.planet_y - self.player.y, self.planet_x - self.player.x)
        ship_angle = angle_to_planet + math.pi

        ship_size = 12
        point1_x = self.player.x + math.cos(ship_angle) * ship_size
        point1_y = self.player.y + math.sin(ship_angle) * ship_size
        point2_x = self.player.x + math.cos(ship_angle + 2.5) * (ship_size * 0.6)
        point2_y = self.player.y + math.sin(ship_angle + 2.5) * (ship_size * 0.6)
        point3_x = self.player.x + math.cos(ship_angle - 2.5) * (ship_size * 0.6)
        point3_y = self.player.y + math.sin(ship_angle - 2.5) * (ship_size * 0.6)

        points = [(point1_x, point1_y), (point2_x, point2_y), (point3_x, point3_y)]
        pygame.draw.polygon(screen, CYAN, points)
        pygame.draw.polygon(screen, WHITE, points, 2)

        # UI
        font = pygame.font.Font(None, 36)
        small_font = pygame.font.Font(None, 24)

        # Score
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        # Wave
        wave_text = font.render(f"Wave: {self.wave_number}", True, WHITE)
        screen.blit(wave_text, (10, 50))

        # Shield
        shield_pct = int(self.shield.get_capacity_percentage() * 100)
        shield_text = small_font.render(f"Shield: {shield_pct}%", True, CYAN)
        screen.blit(shield_text, (10, 90))

        # Upgrade points
        if self.player.upgrade_points > 0:
            upgrade_text = font.render(f"Upgrades: {self.player.upgrade_points}", True, YELLOW)
            screen.blit(upgrade_text, (screen_width - 200, 10))

            # Upgrade instructions
            inst_font = pygame.font.Font(None, 20)
            inst1 = inst_font.render("Press 1: Fire Rate", True, WHITE)
            inst2 = inst_font.render("Press 2: Damage", True, WHITE)
            inst3 = inst_font.render("Press 3: Speed", True, WHITE)
            screen.blit(inst1, (screen_width - 200, 50))
            screen.blit(inst2, (screen_width - 200, 70))
            screen.blit(inst3, (screen_width - 200, 90))

        # Wave countdown
        if self.between_waves and not self.victory:
            countdown_text = font.render(f"Next wave in: {int(self.wave_countdown) + 1}", True, YELLOW)
            text_rect = countdown_text.get_rect(center=(screen_width // 2, 100))
            screen.blit(countdown_text, text_rect)

        # Game over
        if self.game_over:
            big_font = pygame.font.Font(None, 72)
            game_over_text = big_font.render("PLANET DESTROYED", True, RED)
            text_rect = game_over_text.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(game_over_text, text_rect)

            restart_text = font.render("Press R to Restart", True, WHITE)
            restart_rect = restart_text.get_rect(center=(screen_width // 2, screen_height // 2 + 60))
            screen.blit(restart_text, restart_rect)

        # Victory
        if self.victory:
            big_font = pygame.font.Font(None, 72)
            victory_text = big_font.render("VICTORY!", True, GREEN)
            text_rect = victory_text.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(victory_text, text_rect)

            score_display = font.render(f"Final Score: {self.score}", True, YELLOW)
            score_rect = score_display.get_rect(center=(screen_width // 2, screen_height // 2 + 60))
            screen.blit(score_display, score_rect)

            restart_text = font.render("Press R to Restart", True, WHITE)
            restart_rect = restart_text.get_rect(center=(screen_width // 2, screen_height // 2 + 100))
            screen.blit(restart_text, restart_rect)

        # Controls help
        help_font = pygame.font.Font(None, 18)
        help_text = help_font.render("A/D or Arrow Keys: Orbit | Auto-fire enabled", True, (150, 150, 150))
        screen.blit(help_text, (10, screen_height - 25))


# Standalone game interface for HTTP API
def create_game():
    """Create a new game instance."""
    return VoidDefendersGame()


def game_update(game, dt, keys, mouse_pos):
    """Update game state."""
    # Handle upgrades
    if keys.get(pygame.K_1):
        game.player.apply_upgrade("fire_rate")
    if keys.get(pygame.K_2):
        game.player.apply_upgrade("damage")
    if keys.get(pygame.K_3):
        game.player.apply_upgrade("speed")

    # Handle restart
    if (game.game_over or game.victory) and keys.get(pygame.K_r):
        return VoidDefendersGame()

    game.update(dt, keys, mouse_pos)
    return game


def game_render(game, screen):
    """Render game."""
    game.render(screen)


# Standalone test
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Void Defenders")
    clock = pygame.time.Clock()

    game = VoidDefendersGame()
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
