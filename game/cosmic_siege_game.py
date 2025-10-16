"""
Cosmic Siege - Vertical Scrolling Space Shooter
A classic arcade-style space shooter with waves of alien enemies
"""

import pygame
import random
from typing import List, Tuple, Optional, Dict
from game.utils.cosmic_siege_utils import (
    Enemy, Bullet, PowerUp, EnemyType,
    WaveManager, BulletPattern, ScrollingBackground,
    create_player_sprite, create_enemy_sprite, create_powerup_sprite,
    check_collision_circle, check_collision_rect
)
from engine.subsystems.rendering.particle_system import ParticleSystem


class Player:
    """Player spaceship"""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.size = 30
        self.speed = 400
        self.health = 3
        self.max_health = 3
        self.shoot_cooldown = 0.2
        self.shoot_timer = 0.0
        self.has_shield = False
        self.shield_timer = 0.0
        self.multi_shot = False
        self.multi_shot_timer = 0.0
        self.rapid_fire = False
        self.rapid_fire_timer = 0.0

    def update(self, dt: float):
        """Update player state"""
        self.shoot_timer = max(0, self.shoot_timer - dt)

        # Update power-ups
        if self.shield_timer > 0:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.has_shield = False

        if self.multi_shot_timer > 0:
            self.multi_shot_timer -= dt
            if self.multi_shot_timer <= 0:
                self.multi_shot = False

        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer -= dt
            if self.rapid_fire_timer <= 0:
                self.rapid_fire = False

    def can_shoot(self) -> bool:
        """Check if player can shoot"""
        cooldown = 0.1 if self.rapid_fire else 0.2
        return self.shoot_timer <= 0

    def shoot(self) -> List[Bullet]:
        """Fire bullets"""
        cooldown = 0.1 if self.rapid_fire else 0.2
        self.shoot_timer = cooldown

        if self.multi_shot:
            return BulletPattern.player_multi(self.x, self.y)
        else:
            return BulletPattern.player_single(self.x, self.y)

    def apply_powerup(self, powerup_type: str):
        """Apply power-up effect"""
        if powerup_type == "shield":
            self.has_shield = True
            self.shield_timer = 10.0
        elif powerup_type == "multi_shot":
            self.multi_shot = True
            self.multi_shot_timer = 15.0
        elif powerup_type == "rapid_fire":
            self.rapid_fire = True
            self.rapid_fire_timer = 12.0

    def take_damage(self, damage: int) -> bool:
        """
        Take damage. Returns True if damaged, False if blocked by shield.
        """
        if self.has_shield:
            self.has_shield = False
            self.shield_timer = 0.0
            return False  # Shield absorbed damage

        self.health -= damage
        return True  # Took damage


class CosmicSiegeGame:
    """Main Cosmic Siege game controller"""

    def __init__(self):
        # Game state
        self.screen_width = 800
        self.screen_height = 600
        self.game_over = False
        self.paused = False
        self.score = 0

        # Player
        self.player = Player(self.screen_width // 2, self.screen_height - 80)

        # Game objects
        self.enemies: List[Enemy] = []
        self.bullets: List[Bullet] = []
        self.powerups: List[PowerUp] = []

        # Systems
        self.wave_manager = WaveManager()
        self.background = ScrollingBackground(self.screen_width, self.screen_height)
        self.particle_system = ParticleSystem()

        # Sprites
        self.player_sprite = create_player_sprite(self.player.size)
        self.enemy_sprites: Dict[EnemyType, pygame.Surface] = {}
        self.powerup_sprites: Dict[str, pygame.Surface] = {}

        # Enemy movement patterns
        self.pattern_amplitude = 50  # Pixels for sine wave
        self.pattern_frequency = 2.0  # Cycles per second

        # Power-up spawn
        self.powerup_spawn_timer = 0.0
        self.powerup_spawn_interval = 15.0  # Every 15 seconds

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over:
            # Check for restart
            if keys.get(pygame.K_r):
                self.__init__()  # Reset game
            return

        if keys.get(pygame.K_ESCAPE):
            self.paused = not self.paused

        if self.paused:
            return

        # Update background
        self.background.update(dt)

        # Update player
        self.player.update(dt)

        # Player movement
        if keys.get(pygame.K_LEFT) or keys.get(pygame.K_a):
            self.player.x -= self.player.speed * dt
        if keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d):
            self.player.x += self.player.speed * dt
        if keys.get(pygame.K_UP) or keys.get(pygame.K_w):
            self.player.y -= self.player.speed * dt
        if keys.get(pygame.K_DOWN) or keys.get(pygame.K_s):
            self.player.y += self.player.speed * dt

        # Clamp player to screen
        self.player.x = max(self.player.size // 2,
                          min(self.screen_width - self.player.size // 2, self.player.x))
        self.player.y = max(self.player.size // 2,
                          min(self.screen_height - self.player.size // 2, self.player.y))

        # Player shooting
        if keys.get(pygame.K_SPACE):
            if self.player.can_shoot():
                new_bullets = self.player.shoot()
                self.bullets.extend(new_bullets)

        # Update wave manager
        self.wave_manager.update(dt)

        # Spawn enemies
        if self.wave_manager.should_spawn():
            enemy = self.wave_manager.spawn_enemy(self.screen_width)
            self.enemies.append(enemy)

            # Create sprite if not exists
            if enemy.enemy_type not in self.enemy_sprites:
                self.enemy_sprites[enemy.enemy_type] = create_enemy_sprite(
                    enemy.enemy_type, enemy.size
                )

        # Check wave completion
        if self.wave_manager.is_wave_complete(len(self.enemies)):
            self.wave_manager.next_wave()
            self.score += 100  # Wave completion bonus

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.time += dt

            # Apply movement pattern
            if enemy.pattern == "straight":
                enemy.y += enemy.speed * dt

            elif enemy.pattern == "sine":
                enemy.y += enemy.speed * dt
                # Sine wave motion
                offset = self.pattern_amplitude * pygame.math.Vector2(
                    1, 0
                ).rotate(enemy.time * self.pattern_frequency * 360).x
                enemy.x += offset * dt

            elif enemy.pattern == "zigzag":
                enemy.y += enemy.speed * dt
                # Zigzag motion
                zigzag_speed = 100
                if int(enemy.time * 2) % 2 == 0:
                    enemy.x += zigzag_speed * dt
                else:
                    enemy.x -= zigzag_speed * dt

            # Keep enemies on screen horizontally
            enemy.x = max(enemy.size, min(self.screen_width - enemy.size, enemy.x))

            # Enemy shooting
            enemy.shoot_timer -= dt
            if enemy.shoot_timer <= 0:
                enemy.shoot_timer = enemy.shoot_cooldown

                # Different shooting patterns based on type
                if enemy.enemy_type == EnemyType.SCOUT:
                    new_bullets = BulletPattern.enemy_single(
                        enemy.x, enemy.y, self.player.x, self.player.y
                    )
                elif enemy.enemy_type == EnemyType.FIGHTER:
                    new_bullets = BulletPattern.enemy_single(
                        enemy.x, enemy.y, self.player.x, self.player.y
                    )
                elif enemy.enemy_type == EnemyType.BOMBER:
                    new_bullets = BulletPattern.enemy_spread(enemy.x, enemy.y)
                else:  # BOSS
                    new_bullets = BulletPattern.enemy_circle(enemy.x, enemy.y, 12)

                self.bullets.extend(new_bullets)

            # Remove if off screen
            if enemy.y > self.screen_height + enemy.size:
                self.enemies.remove(enemy)

        # Update bullets
        for bullet in self.bullets[:]:
            bullet.x += bullet.vx * dt
            bullet.y += bullet.vy * dt

            # Remove if off screen
            if (bullet.x < -10 or bullet.x > self.screen_width + 10 or
                bullet.y < -10 or bullet.y > self.screen_height + 10):
                self.bullets.remove(bullet)

        # Update power-ups
        for powerup in self.powerups[:]:
            powerup.y += powerup.vy * dt

            # Remove if off screen
            if powerup.y > self.screen_height + powerup.size:
                self.powerups.remove(powerup)

        # Power-up spawning
        self.powerup_spawn_timer += dt
        if self.powerup_spawn_timer >= self.powerup_spawn_interval:
            self.powerup_spawn_timer = 0.0
            self.spawn_powerup()

        # Collision detection
        self.check_collisions()

        # Update particle system
        self.particle_system.update(dt)

        # Check game over
        if self.player.health <= 0:
            self.game_over = True

    def spawn_powerup(self):
        """Spawn a random power-up"""
        powerup_type = random.choice(["shield", "multi_shot", "rapid_fire"])
        x = random.randint(50, self.screen_width - 50)
        y = -20

        if powerup_type == "shield":
            color = (100, 200, 255)
        elif powerup_type == "multi_shot":
            color = (255, 255, 100)
        else:  # rapid_fire
            color = (255, 200, 50)

        powerup = PowerUp(
            x=x,
            y=y,
            type=powerup_type,
            color=color,
            size=20,
            vy=150
        )

        self.powerups.append(powerup)

        # Create sprite if not exists
        if powerup_type not in self.powerup_sprites:
            self.powerup_sprites[powerup_type] = create_powerup_sprite(
                powerup_type, powerup.size
            )

    def check_collisions(self):
        """Check all collision types"""
        # Player bullets vs enemies
        for bullet in self.bullets[:]:
            if not bullet.is_player:
                continue

            for enemy in self.enemies[:]:
                if check_collision_circle(
                    bullet.x, bullet.y, bullet.size,
                    enemy.x, enemy.y, enemy.size // 2
                ):
                    # Damage enemy
                    enemy.health -= bullet.damage

                    # Remove bullet
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)

                    # Create hit effect
                    self.particle_system.create_sparks(
                        (enemy.x, enemy.y),
                        particle_count=8,
                        angle=270,
                        spread=180
                    )

                    # Check if enemy destroyed
                    if enemy.health <= 0:
                        self.score += enemy.points
                        self.enemies.remove(enemy)

                        # Create explosion
                        self.particle_system.create_explosion(
                            (enemy.x, enemy.y),
                            particle_count=30,
                            color=enemy.color + (255,)
                        )

                        # Chance to drop power-up
                        if random.random() < 0.15:  # 15% chance
                            powerup_type = random.choice(["shield", "multi_shot", "rapid_fire"])
                            if powerup_type == "shield":
                                color = (100, 200, 255)
                            elif powerup_type == "multi_shot":
                                color = (255, 255, 100)
                            else:
                                color = (255, 200, 50)

                            powerup = PowerUp(
                                x=enemy.x,
                                y=enemy.y,
                                type=powerup_type,
                                color=color,
                                size=20,
                                vy=150
                            )
                            self.powerups.append(powerup)

                            if powerup_type not in self.powerup_sprites:
                                self.powerup_sprites[powerup_type] = create_powerup_sprite(
                                    powerup_type, powerup.size
                                )

                    break

        # Enemy bullets vs player
        for bullet in self.bullets[:]:
            if bullet.is_player:
                continue

            if check_collision_circle(
                bullet.x, bullet.y, bullet.size,
                self.player.x, self.player.y, self.player.size // 2
            ):
                # Damage player
                took_damage = self.player.take_damage(bullet.damage)

                # Remove bullet
                if bullet in self.bullets:
                    self.bullets.remove(bullet)

                # Create hit effect if damaged
                if took_damage:
                    self.particle_system.create_sparks(
                        (self.player.x, self.player.y),
                        particle_count=10,
                        angle=90,
                        spread=180
                    )

        # Player vs enemies (collision damage)
        for enemy in self.enemies[:]:
            if check_collision_circle(
                self.player.x, self.player.y, self.player.size // 2,
                enemy.x, enemy.y, enemy.size // 2
            ):
                # Damage both
                took_damage = self.player.take_damage(1)
                enemy.health -= 2

                # Create explosion effect
                if took_damage:
                    self.particle_system.create_sparks(
                        ((self.player.x + enemy.x) / 2, (self.player.y + enemy.y) / 2),
                        particle_count=15,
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
            if check_collision_circle(
                self.player.x, self.player.y, self.player.size // 2,
                powerup.x, powerup.y, powerup.size
            ):
                # Apply power-up
                self.player.apply_powerup(powerup.type)
                self.powerups.remove(powerup)

                # Create collection effect
                self.particle_system.create_collect_effect(
                    (powerup.x, powerup.y),
                    particle_count=15,
                    color=powerup.color + (255,)
                )

                self.score += 20

    def render(self, screen: pygame.Surface):
        """Render the game"""
        # Update screen size if changed
        screen_width, screen_height = screen.get_size()
        if screen_width != self.screen_width or screen_height != self.screen_height:
            self.screen_width = screen_width
            self.screen_height = screen_height
            self.background = ScrollingBackground(screen_width, screen_height)

        # Clear screen (space black)
        screen.fill((0, 0, 10))

        # Render background stars
        self.background.render(screen)

        # Render particles (behind everything)
        self.particle_system.render(lambda p: pygame.draw.circle(
            screen, p.color, (int(p.x), int(p.y)), int(p.size)
        ))

        # Render enemies
        for enemy in self.enemies:
            sprite = self.enemy_sprites.get(enemy.enemy_type)
            if sprite:
                rect = sprite.get_rect(center=(int(enemy.x), int(enemy.y)))
                screen.blit(sprite, rect)

            # Health bar for tougher enemies
            if enemy.max_health > 3:
                health_width = enemy.size
                health_height = 4
                health_x = enemy.x - health_width // 2
                health_y = enemy.y - enemy.size // 2 - 10

                # Background
                pygame.draw.rect(screen, (50, 50, 50),
                               (health_x, health_y, health_width, health_height))

                # Health
                health_ratio = enemy.health / enemy.max_health
                pygame.draw.rect(screen, (255, 50, 50),
                               (health_x, health_y, health_width * health_ratio, health_height))

        # Render bullets
        for bullet in self.bullets:
            pygame.draw.circle(screen, bullet.color, (int(bullet.x), int(bullet.y)), bullet.size)

        # Render power-ups
        for powerup in self.powerups:
            sprite = self.powerup_sprites.get(powerup.type)
            if sprite:
                rect = sprite.get_rect(center=(int(powerup.x), int(powerup.y)))
                screen.blit(sprite, rect)

        # Render player
        rect = self.player_sprite.get_rect(center=(int(self.player.x), int(self.player.y)))
        screen.blit(self.player_sprite, rect)

        # Shield effect
        if self.player.has_shield:
            shield_radius = int(self.player.size * 0.8)
            pygame.draw.circle(screen, (100, 200, 255),
                             (int(self.player.x), int(self.player.y)), shield_radius, 3)

        # Render UI
        self.render_ui(screen)

        # Render game over
        if self.game_over:
            font = pygame.font.Font(None, 64)
            text = font.render("GAME OVER", True, (255, 0, 0))
            rect = text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(text, rect)

            font_small = pygame.font.Font(None, 32)
            restart_text = font_small.render("Press R to Restart", True, (255, 255, 255))
            rect = restart_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 60))
            screen.blit(restart_text, rect)

        # Render pause
        if self.paused:
            font = pygame.font.Font(None, 48)
            text = font.render("PAUSED", True, (255, 255, 0))
            rect = text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            screen.blit(text, rect)

    def render_ui(self, screen: pygame.Surface):
        """Render UI elements"""
        font = pygame.font.Font(None, 28)

        # Score
        score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        # Wave
        wave_text = font.render(f"Wave: {self.wave_manager.wave_number}", True, (255, 255, 255))
        screen.blit(wave_text, (10, 40))

        # Health
        health_text = font.render(f"Health: {self.player.health}/{self.player.max_health}",
                                 True, (255, 100, 100))
        screen.blit(health_text, (self.screen_width - 150, 10))

        # Power-up indicators
        y_offset = 40
        if self.player.has_shield:
            shield_text = font.render(f"Shield: {int(self.player.shield_timer)}s",
                                     True, (100, 200, 255))
            screen.blit(shield_text, (self.screen_width - 150, y_offset))
            y_offset += 30

        if self.player.multi_shot:
            multi_text = font.render(f"Multi-Shot: {int(self.player.multi_shot_timer)}s",
                                    True, (255, 255, 100))
            screen.blit(multi_text, (self.screen_width - 200, y_offset))
            y_offset += 30

        if self.player.rapid_fire:
            rapid_text = font.render(f"Rapid Fire: {int(self.player.rapid_fire_timer)}s",
                                    True, (255, 200, 50))
            screen.blit(rapid_text, (self.screen_width - 200, y_offset))
