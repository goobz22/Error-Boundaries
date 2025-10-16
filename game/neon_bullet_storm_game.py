"""
Neon Bullet Storm - Twin-Stick Shooter
Dodge bullet patterns, fight waves of enemies, collect power-ups
"""

import pygame
import math
import random
from typing import List, Tuple, Dict
from game.utils.twin_stick_utils import (
    Bullet, Enemy, PowerUp, BulletPatterns, WaveSpawner,
    check_circle_collision, angle_to_target, move_towards,
    create_neon_glow
)
from engine.subsystems.rendering.particle_system import ParticleSystem


class Player:
    """Player character with twin-stick controls"""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.size = 20
        self.speed = 250
        self.health = 5
        self.max_health = 5

        # Shooting
        self.shoot_cooldown = 0.15
        self.shoot_timer = 0.0

        # Power-ups
        self.rapid_fire = False
        self.rapid_fire_timer = 0.0
        self.shield = False
        self.shield_timer = 0.0
        self.triple_shot = False
        self.triple_shot_timer = 0.0

    def update(self, dt: float):
        """Update player state"""
        self.shoot_timer = max(0, self.shoot_timer - dt)

        # Update power-ups
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer -= dt
            if self.rapid_fire_timer <= 0:
                self.rapid_fire = False

        if self.shield_timer > 0:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.shield = False

        if self.triple_shot_timer > 0:
            self.triple_shot_timer -= dt
            if self.triple_shot_timer <= 0:
                self.triple_shot = False

    def can_shoot(self) -> bool:
        """Check if player can shoot"""
        cooldown = 0.08 if self.rapid_fire else 0.15
        return self.shoot_timer <= 0

    def shoot(self, target_x: float, target_y: float) -> List[Bullet]:
        """Fire bullets towards target"""
        cooldown = 0.08 if self.rapid_fire else 0.15
        self.shoot_timer = cooldown

        angle = angle_to_target(self.x, self.y, target_x, target_y)

        if self.triple_shot:
            return BulletPatterns.triple_shot(
                self.x, self.y, angle, spread=12,
                color=(0, 255, 255), is_player=True
            )
        else:
            return BulletPatterns.single_shot(
                self.x, self.y, angle,
                color=(0, 255, 255), is_player=True
            )

    def apply_powerup(self, powerup_type: str):
        """Apply power-up effect"""
        if powerup_type == "rapid_fire":
            self.rapid_fire = True
            self.rapid_fire_timer = 8.0
        elif powerup_type == "shield":
            self.shield = True
            self.shield_timer = 10.0
        elif powerup_type == "triple_shot":
            self.triple_shot = True
            self.triple_shot_timer = 12.0

    def take_damage(self, damage: int) -> bool:
        """Take damage. Returns True if damaged, False if blocked."""
        if self.shield:
            self.shield = False
            self.shield_timer = 0.0
            return False

        self.health -= damage
        return True


class NeonBulletStormGame:
    """Main game controller for Neon Bullet Storm"""

    def __init__(self):
        # Screen settings
        self.screen_width = 800
        self.screen_height = 600

        # Game state
        self.game_over = False
        self.paused = False
        self.score = 0
        self.high_score = 0

        # Arena bounds
        self.arena_margin = 50
        self.arena_x = self.arena_margin
        self.arena_y = self.arena_margin
        self.arena_width = self.screen_width - self.arena_margin * 2
        self.arena_height = self.screen_height - self.arena_margin * 2

        # Player
        self.player = Player(
            self.screen_width // 2,
            self.screen_height // 2
        )

        # Game objects
        self.enemies: List[Enemy] = []
        self.bullets: List[Bullet] = []
        self.powerups: List[PowerUp] = []

        # Systems
        self.wave_spawner = WaveSpawner(self.screen_width, self.screen_height)
        self.particle_system = ParticleSystem()
        self.particle_system.gravity = (0.0, 0.0)  # No gravity in space

        # Power-up spawning
        self.powerup_timer = 0.0
        self.powerup_interval = 15.0

        # Background effects
        self.grid_alpha = 50
        self.grid_color = (0, 200, 255)

        # Enemy AI timers
        self.enemy_pattern_rotation = 0.0

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over:
            # Check for restart
            if keys.get(pygame.K_r):
                self.__init__()
            return

        # Toggle pause
        if keys.get(pygame.K_ESCAPE):
            self.paused = not self.paused
            keys[pygame.K_ESCAPE] = False  # Prevent multiple toggles

        if self.paused:
            return

        # Update player
        self.player.update(dt)

        # Player movement (WASD)
        move_x, move_y = 0, 0
        if keys.get(pygame.K_w):
            move_y -= 1
        if keys.get(pygame.K_s):
            move_y += 1
        if keys.get(pygame.K_a):
            move_x -= 1
        if keys.get(pygame.K_d):
            move_x += 1

        # Normalize diagonal movement
        if move_x != 0 and move_y != 0:
            move_x *= 0.707
            move_y *= 0.707

        self.player.x += move_x * self.player.speed * dt
        self.player.y += move_y * self.player.speed * dt

        # Keep player in arena
        self.player.x = max(
            self.arena_x + self.player.size,
            min(self.arena_x + self.arena_width - self.player.size, self.player.x)
        )
        self.player.y = max(
            self.arena_y + self.player.size,
            min(self.arena_y + self.arena_height - self.player.size, self.player.y)
        )

        # Player shooting (mouse aim and click)
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0]:  # Left click
            if self.player.can_shoot():
                new_bullets = self.player.shoot(mouse_pos[0], mouse_pos[1])
                self.bullets.extend(new_bullets)

        # Update wave spawner
        self.wave_spawner.update(dt, len(self.enemies))

        # Spawn enemies
        if self.wave_spawner.should_spawn():
            enemy = self.wave_spawner.spawn_enemy()
            self.enemies.append(enemy)

        # Check wave completion
        if self.wave_spawner.wave_complete:
            self.wave_spawner.next_wave()
            self.score += 200  # Wave bonus

        # Update enemies
        self.enemy_pattern_rotation += dt * 50  # Rotate spiral patterns

        for enemy in self.enemies[:]:
            # Move towards player
            enemy.x, enemy.y = move_towards(
                enemy.x, enemy.y,
                self.player.x, self.player.y,
                enemy.speed, dt
            )

            # Shooting
            enemy.shoot_timer -= dt
            if enemy.shoot_timer <= 0:
                enemy.shoot_timer = enemy.shoot_cooldown

                # Different patterns for different enemy types
                if enemy.enemy_type == "basic":
                    new_bullets = BulletPatterns.aimed_shot(
                        enemy.x, enemy.y,
                        self.player.x, self.player.y,
                        speed=200,
                        color=(255, 100, 100)
                    )
                elif enemy.enemy_type == "fast":
                    new_bullets = BulletPatterns.aimed_shot(
                        enemy.x, enemy.y,
                        self.player.x, self.player.y,
                        speed=250,
                        color=(255, 150, 0)
                    )
                elif enemy.enemy_type == "elite":
                    new_bullets = BulletPatterns.spiral_burst(
                        enemy.x, enemy.y,
                        count=8,
                        rotation=self.enemy_pattern_rotation,
                        color=(255, 50, 255)
                    )
                else:
                    new_bullets = []

                self.bullets.extend(new_bullets)

        # Update bullets
        for bullet in self.bullets[:]:
            bullet.age += dt
            bullet.x += bullet.vx * dt
            bullet.y += bullet.vy * dt

            # Remove if expired or off screen
            if (bullet.age > bullet.lifetime or
                bullet.x < -50 or bullet.x > self.screen_width + 50 or
                bullet.y < -50 or bullet.y > self.screen_height + 50):
                self.bullets.remove(bullet)

        # Update power-ups
        for powerup in self.powerups[:]:
            powerup.age += dt
            if powerup.age > powerup.lifetime:
                self.powerups.remove(powerup)

        # Spawn power-ups
        self.powerup_timer += dt
        if self.powerup_timer >= self.powerup_interval:
            self.powerup_timer = 0.0
            self.spawn_powerup()

        # Collision detection
        self.check_collisions()

        # Update particle system
        self.particle_system.update(dt)

        # Check game over
        if self.player.health <= 0:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score

    def spawn_powerup(self):
        """Spawn a random power-up in the arena"""
        powerup_type = random.choice(["rapid_fire", "shield", "triple_shot"])

        if powerup_type == "rapid_fire":
            color = (255, 200, 50)
        elif powerup_type == "shield":
            color = (100, 200, 255)
        else:  # triple_shot
            color = (150, 255, 150)

        x = random.uniform(
            self.arena_x + 50,
            self.arena_x + self.arena_width - 50
        )
        y = random.uniform(
            self.arena_y + 50,
            self.arena_y + self.arena_height - 50
        )

        powerup = PowerUp(x=x, y=y, type=powerup_type, color=color)
        self.powerups.append(powerup)

    def check_collisions(self):
        """Check all collision types"""
        # Player bullets vs enemies
        for bullet in self.bullets[:]:
            if not bullet.is_player:
                continue

            for enemy in self.enemies[:]:
                if check_circle_collision(
                    bullet.x, bullet.y, bullet.size,
                    enemy.x, enemy.y, enemy.size / 2
                ):
                    # Damage enemy
                    enemy.health -= bullet.damage

                    # Remove bullet
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)

                    # Hit effect
                    self.particle_system.create_sparks(
                        (enemy.x, enemy.y),
                        particle_count=5,
                        angle=0,
                        spread=360
                    )

                    # Check if destroyed
                    if enemy.health <= 0:
                        self.score += enemy.points
                        self.enemies.remove(enemy)

                        # Explosion
                        self.particle_system.create_explosion(
                            (enemy.x, enemy.y),
                            particle_count=25,
                            color=enemy.color + (255,)
                        )

                    break

        # Enemy bullets vs player
        for bullet in self.bullets[:]:
            if bullet.is_player:
                continue

            if check_circle_collision(
                bullet.x, bullet.y, bullet.size,
                self.player.x, self.player.y, self.player.size
            ):
                # Damage player
                took_damage = self.player.take_damage(bullet.damage)

                # Remove bullet
                if bullet in self.bullets:
                    self.bullets.remove(bullet)

                # Hit effect
                if took_damage:
                    self.particle_system.create_sparks(
                        (self.player.x, self.player.y),
                        particle_count=8,
                        angle=0,
                        spread=360
                    )

        # Player vs enemies (collision damage)
        for enemy in self.enemies[:]:
            if check_circle_collision(
                self.player.x, self.player.y, self.player.size,
                enemy.x, enemy.y, enemy.size / 2
            ):
                # Damage both
                took_damage = self.player.take_damage(1)
                enemy.health -= 1

                # Collision effect
                if took_damage:
                    self.particle_system.create_sparks(
                        ((self.player.x + enemy.x) / 2,
                         (self.player.y + enemy.y) / 2),
                        particle_count=10,
                        angle=0,
                        spread=360
                    )

                # Check if enemy destroyed
                if enemy.health <= 0:
                    self.score += enemy.points
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)

                    self.particle_system.create_explosion(
                        (enemy.x, enemy.y),
                        particle_count=20,
                        color=enemy.color + (255,)
                    )

        # Player vs power-ups
        for powerup in self.powerups[:]:
            if check_circle_collision(
                self.player.x, self.player.y, self.player.size,
                powerup.x, powerup.y, powerup.size
            ):
                # Apply power-up
                self.player.apply_powerup(powerup.type)
                self.powerups.remove(powerup)

                # Collection effect
                self.particle_system.create_collect_effect(
                    (powerup.x, powerup.y),
                    particle_count=12,
                    color=powerup.color + (255,)
                )

                self.score += 50

    def render(self, screen: pygame.Surface):
        """Render the game"""
        # Update screen size if changed
        screen_width, screen_height = screen.get_size()
        if screen_width != self.screen_width or screen_height != self.screen_height:
            self.screen_width = screen_width
            self.screen_height = screen_height
            self.arena_width = screen_width - self.arena_margin * 2
            self.arena_height = screen_height - self.arena_margin * 2

        # Clear screen (dark background)
        screen.fill((5, 5, 20))

        # Draw neon grid background
        self.draw_neon_grid(screen)

        # Draw arena bounds
        pygame.draw.rect(
            screen,
            (0, 150, 200),
            (self.arena_x, self.arena_y, self.arena_width, self.arena_height),
            2
        )

        # Render particles (behind gameplay)
        self.particle_system.render(lambda p: pygame.draw.circle(
            screen, p.color, (int(p.x), int(p.y)), max(1, int(p.size))
        ))

        # Render bullets with glow
        for bullet in self.bullets:
            # Glow layers
            for i in range(3, 0, -1):
                alpha = 50 + i * 30
                size = bullet.size + i * 2
                glow_color = (
                    min(255, bullet.color[0] + i * 20),
                    min(255, bullet.color[1] + i * 20),
                    min(255, bullet.color[2] + i * 20)
                )
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*glow_color, alpha), (size, size), size)
                screen.blit(s, (int(bullet.x - size), int(bullet.y - size)))

            # Core bullet
            pygame.draw.circle(
                screen, bullet.color,
                (int(bullet.x), int(bullet.y)),
                int(bullet.size)
            )

        # Render enemies with glow
        for enemy in self.enemies:
            # Outer glow
            for i in range(3, 0, -1):
                alpha = 40 + i * 20
                size = enemy.size / 2 + i * 3
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*enemy.color, alpha), (size, size), size)
                screen.blit(s, (int(enemy.x - size), int(enemy.y - size)))

            # Enemy body
            pygame.draw.circle(
                screen, enemy.color,
                (int(enemy.x), int(enemy.y)),
                int(enemy.size / 2)
            )

            # Health bar
            if enemy.max_health > 1:
                bar_width = enemy.size
                bar_height = 4
                bar_x = enemy.x - bar_width / 2
                bar_y = enemy.y - enemy.size / 2 - 10

                # Background
                pygame.draw.rect(
                    screen, (50, 50, 50),
                    (bar_x, bar_y, bar_width, bar_height)
                )

                # Health
                health_ratio = enemy.health / enemy.max_health
                pygame.draw.rect(
                    screen, (255, 50, 50),
                    (bar_x, bar_y, bar_width * health_ratio, bar_height)
                )

        # Render power-ups with glow
        for powerup in self.powerups:
            # Pulse effect
            pulse = 1.0 + 0.2 * math.sin(powerup.age * 5)
            size = powerup.size * pulse

            # Glow
            for i in range(3, 0, -1):
                alpha = 60 + i * 30
                glow_size = size + i * 4
                s = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*powerup.color, alpha), (glow_size, glow_size), glow_size)
                screen.blit(s, (int(powerup.x - glow_size), int(powerup.y - glow_size)))

            # Core
            pygame.draw.circle(
                screen, powerup.color,
                (int(powerup.x), int(powerup.y)),
                int(size)
            )

        # Render player with glow
        # Outer glow
        for i in range(4, 0, -1):
            alpha = 30 + i * 15
            size = self.player.size + i * 3
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (0, 255, 255, alpha), (size, size), size)
            screen.blit(s, (int(self.player.x - size), int(self.player.y - size)))

        # Player body
        pygame.draw.circle(
            screen, (0, 255, 255),
            (int(self.player.x), int(self.player.y)),
            self.player.size
        )

        # Shield effect
        if self.player.shield:
            shield_pulse = 1.0 + 0.15 * math.sin(self.player.shield_timer * 8)
            shield_radius = int(self.player.size * 1.6 * shield_pulse)
            pygame.draw.circle(
                screen, (100, 200, 255),
                (int(self.player.x), int(self.player.y)),
                shield_radius, 3
            )

        # Render UI
        self.render_ui(screen)

        # Game over screen
        if self.game_over:
            # Overlay
            overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            # Text
            font_large = pygame.font.Font(None, 72)
            font_medium = pygame.font.Font(None, 36)

            game_over_text = font_large.render("GAME OVER", True, (255, 50, 100))
            rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
            screen.blit(game_over_text, rect)

            score_text = font_medium.render(f"Score: {self.score}", True, (0, 255, 255))
            rect = score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 20))
            screen.blit(score_text, rect)

            high_score_text = font_medium.render(f"High Score: {self.high_score}", True, (255, 255, 100))
            rect = high_score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 60))
            screen.blit(high_score_text, rect)

            restart_text = font_medium.render("Press R to Restart", True, (150, 255, 150))
            rect = restart_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 110))
            screen.blit(restart_text, rect)

        # Pause screen
        if self.paused:
            font = pygame.font.Font(None, 64)
            pause_text = font.render("PAUSED", True, (255, 255, 0))
            rect = pause_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(pause_text, rect)

    def draw_neon_grid(self, screen: pygame.Surface):
        """Draw cyberpunk neon grid background"""
        grid_size = 40
        color = (0, 100, 150, self.grid_alpha)

        # Create grid surface
        s = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)

        # Vertical lines
        for x in range(0, self.screen_width, grid_size):
            pygame.draw.line(s, color, (x, 0), (x, self.screen_height), 1)

        # Horizontal lines
        for y in range(0, self.screen_height, grid_size):
            pygame.draw.line(s, color, (0, y), (self.screen_width, y), 1)

        screen.blit(s, (0, 0))

    def render_ui(self, screen: pygame.Surface):
        """Render UI elements"""
        font = pygame.font.Font(None, 32)

        # Score
        score_text = font.render(f"Score: {self.score}", True, (0, 255, 255))
        screen.blit(score_text, (10, 10))

        # Wave
        wave_text = font.render(f"Wave: {self.wave_spawner.wave}", True, (255, 200, 50))
        screen.blit(wave_text, (10, 45))

        # Health
        health_text = font.render(f"Health: {self.player.health}/{self.player.max_health}",
                                 True, (255, 100, 100))
        screen.blit(health_text, (self.screen_width - 180, 10))

        # Power-up indicators
        y_offset = 45
        if self.player.rapid_fire:
            text = font.render(f"Rapid Fire: {int(self.player.rapid_fire_timer)}s",
                             True, (255, 200, 50))
            screen.blit(text, (self.screen_width - 230, y_offset))
            y_offset += 35

        if self.player.shield:
            text = font.render(f"Shield: {int(self.player.shield_timer)}s",
                             True, (100, 200, 255))
            screen.blit(text, (self.screen_width - 180, y_offset))
            y_offset += 35

        if self.player.triple_shot:
            text = font.render(f"Triple Shot: {int(self.player.triple_shot_timer)}s",
                             True, (150, 255, 150))
            screen.blit(text, (self.screen_width - 230, y_offset))
