"""
Tower Scramble - Vertical climbing platformer with enemies
A fantasy tower theme with purple/blue colors
"""

import pygame
import random
from typing import List, Tuple, Dict, Optional

# Import utilities
from game.utils.vertical_scrolling import VerticalCamera
from game.utils.platform_generation import PlatformGenerator, Platform
from game.utils.simple_enemy_ai import PatrolEnemy


# Fantasy tower colors - purple/blue theme
DARK_PURPLE = (40, 20, 60)
PURPLE = (100, 50, 150)
LIGHT_PURPLE = (150, 100, 200)
BLUE = (60, 100, 200)
LIGHT_BLUE = (100, 150, 255)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
WHITE = (255, 255, 255)
RED = (200, 50, 50)
GREEN = (50, 200, 100)


class Collectible:
    """Coins/gems to collect"""

    def __init__(self, x: float, y: float, value: int = 10):
        self.x = x
        self.y = y
        self.value = value
        self.radius = 8
        self.collected = False
        self.is_gem = value > 10  # Gems are worth more

    def collides_with(self, x: float, y: float, width: float, height: float) -> bool:
        """Check collision with player"""
        # Circle-rectangle collision
        closest_x = max(x, min(self.x, x + width))
        closest_y = max(y, min(self.y, y + height))
        dx = self.x - closest_x
        dy = self.y - closest_y
        return (dx * dx + dy * dy) < (self.radius * self.radius)


class Player:
    """Player character with jumping physics"""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.speed = 200  # Horizontal speed
        self.jump_power = -400  # Negative = up
        self.gravity = 1200  # Gravity acceleration
        self.max_fall_speed = 600
        self.highest_y = y  # Track highest point reached
        self.invincible_timer = 0  # Invincibility after hit
        self.invincible_duration = 2.0

    def update(self, dt: float, keys: Dict[str, bool]):
        """Update player physics and movement"""
        # Horizontal movement
        self.velocity_x = 0
        if keys.get('left', False):
            self.velocity_x = -self.speed
        if keys.get('right', False):
            self.velocity_x = self.speed

        self.x += self.velocity_x * dt

        # Vertical movement (gravity)
        if not self.on_ground:
            self.velocity_y += self.gravity * dt
            self.velocity_y = min(self.velocity_y, self.max_fall_speed)

        self.y += self.velocity_y * dt

        # Track highest point
        if self.y < self.highest_y:
            self.highest_y = self.y

        # Update invincibility
        if self.invincible_timer > 0:
            self.invincible_timer -= dt

    def jump(self):
        """Make player jump if on ground"""
        if self.on_ground:
            self.velocity_y = self.jump_power
            self.on_ground = False

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get player bounding box"""
        return (self.x, self.y, self.width, self.height)

    def hit(self):
        """Player was hit by enemy"""
        if self.invincible_timer <= 0:
            self.invincible_timer = self.invincible_duration
            return True
        return False

    def is_invincible(self) -> bool:
        """Check if player is currently invincible"""
        return self.invincible_timer > 0


class TowerScrambleGame:
    """Main game controller for Tower Scramble"""

    def __init__(self):
        # Game dimensions (will be scaled to fit screen)
        self.game_width = 600
        self.game_height = 800

        # Player
        self.player = Player(self.game_width // 2 - 15, 100)

        # Camera
        self.camera = VerticalCamera(self.game_height, world_start_y=0)

        # Platform generation
        self.platform_gen = PlatformGenerator(self.game_width, min_gap=80, max_gap=140)
        self.platform_gen.generate_initial_platforms(15)

        # Enemies
        self.enemies: List[PatrolEnemy] = []
        self._spawn_initial_enemies()

        # Collectibles
        self.collectibles: List[Collectible] = []
        self._spawn_initial_collectibles()

        # Game state
        self.score = 0
        self.height_score = 0  # Score from climbing
        self.lives = 3
        self.game_over = False
        self.death_line = 100  # How far below camera before death

        # Timing
        self.move_timer = 0
        self.move_interval = 0.15  # Delay between grid moves

        # Star field background
        self.stars = self._generate_stars(100)

    def _generate_stars(self, count: int) -> List[Tuple[float, float, float]]:
        """Generate star positions and sizes for background"""
        stars = []
        for _ in range(count):
            x = random.randint(0, self.game_width)
            y = random.randint(-2000, 1000)
            size = random.uniform(1, 3)
            stars.append((x, y, size))
        return stars

    def _spawn_initial_enemies(self):
        """Spawn enemies on platforms"""
        for platform in self.platform_gen.platforms[1:]:  # Skip ground
            if platform.has_enemy:
                enemy = PatrolEnemy(platform.x, platform.y, platform.width)
                self.enemies.append(enemy)

    def _spawn_initial_collectibles(self):
        """Spawn collectibles near platforms"""
        for platform in self.platform_gen.platforms[1:]:  # Skip ground
            # 60% chance of collectible
            if random.random() < 0.6:
                # Place above platform
                x = platform.x + random.uniform(20, platform.width - 20)
                y = platform.y - random.randint(40, 80)
                # 20% chance for gem (worth more)
                value = 50 if random.random() < 0.2 else 10
                self.collectibles.append(Collectible(x, y, value))

    def _check_platform_collision(self):
        """Check and handle platform collisions"""
        px, py, pw, ph = self.player.get_bounds()
        player_bottom = py + ph

        # Only check platforms near player
        nearby_platforms = self.platform_gen.get_platforms_in_range(
            py - 50, py + 100
        )

        self.player.on_ground = False

        for platform in nearby_platforms:
            # Check if player is falling onto platform
            if (self.player.velocity_y >= 0 and
                platform.x <= px + pw and platform.x + platform.width >= px and
                abs(player_bottom - platform.y) < 15):

                # Land on platform
                self.player.y = platform.y - ph
                self.player.velocity_y = 0
                self.player.on_ground = True
                break

    def _check_collectible_collision(self):
        """Check and collect collectibles"""
        px, py, pw, ph = self.player.get_bounds()

        for collectible in self.collectibles:
            if not collectible.collected:
                if collectible.collides_with(px, py, pw, ph):
                    collectible.collected = True
                    self.score += collectible.value

    def _check_enemy_collision(self):
        """Check collision with enemies"""
        if self.player.is_invincible():
            return

        px, py, pw, ph = self.player.get_bounds()

        for enemy in self.enemies:
            if enemy.collides_with(px, py, pw, ph):
                if self.player.hit():
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                break

    def _check_fall_death(self):
        """Check if player fell off screen"""
        camera_bottom = self.camera.y + self.game_height
        if self.player.y > camera_bottom + self.death_line:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                # Respawn at a safe platform
                safe_platforms = [p for p in self.platform_gen.platforms
                                 if p.y < self.camera.y - 200]
                if safe_platforms:
                    spawn_platform = safe_platforms[0]
                    self.player.x = spawn_platform.x + spawn_platform.width / 2
                    self.player.y = spawn_platform.y - self.player.height - 10
                    self.player.velocity_y = 0
                    self.player.invincible_timer = self.player.invincible_duration

    def _update_score_from_height(self):
        """Update score based on height climbed"""
        # Convert height climbed to score
        new_height_score = max(0, int(-self.player.highest_y / 10))
        if new_height_score > self.height_score:
            self.score += (new_height_score - self.height_score)
            self.height_score = new_height_score

    def update(self, dt: float, keys: Dict[str, bool], mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over:
            # Check for restart
            if keys.get('r', False):
                self.__init__()
            return

        # Handle jump
        if keys.get('space', False) or keys.get('up', False):
            self.player.jump()

        # Update player
        self.player.update(dt, keys)

        # Keep player in bounds horizontally
        self.player.x = max(0, min(self.player.x, self.game_width - self.player.width))

        # Check collisions
        self._check_platform_collision()
        self._check_collectible_collision()
        self._check_enemy_collision()
        self._check_fall_death()

        # Update camera
        self.camera.update(self.player.y, dt)

        # Update platform generation
        self.platform_gen.update(self.camera.y)

        # Spawn enemies on new platforms
        camera_top = self.camera.y
        for platform in self.platform_gen.platforms:
            if (platform.has_enemy and platform.y < camera_top - 200 and
                not any(e.platform_y == platform.y for e in self.enemies)):
                enemy = PatrolEnemy(platform.x, platform.y, platform.width)
                self.enemies.append(enemy)

        # Spawn collectibles on new platforms
        for platform in self.platform_gen.platforms:
            if (platform.y < camera_top - 300 and
                not any(c.y > platform.y - 100 and c.y < platform.y for c in self.collectibles)):
                if random.random() < 0.6:
                    x = platform.x + random.uniform(20, max(21, platform.width - 20))
                    y = platform.y - random.randint(40, 80)
                    value = 50 if random.random() < 0.2 else 10
                    self.collectibles.append(Collectible(x, y, value))

        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt)

        # Clean up enemies far below camera
        cleanup_y = self.camera.y + self.game_height + 500
        self.enemies = [e for e in self.enemies if e.y < cleanup_y]

        # Clean up collected collectibles and those far below
        self.collectibles = [c for c in self.collectibles
                            if not c.collected and c.y < cleanup_y]

        # Update score from height
        self._update_score_from_height()

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen_width, screen_height = screen.get_size()

        # Calculate scaling
        scale_x = screen_width / self.game_width
        scale_y = screen_height / self.game_height
        scale = min(scale_x, scale_y)

        # Calculate offsets to center
        offset_x = (screen_width - self.game_width * scale) / 2
        offset_y = (screen_height - self.game_height * scale) / 2

        # Clear screen with dark purple background
        screen.fill(DARK_PURPLE)

        # Draw starfield background
        for star_x, star_y, star_size in self.stars:
            # Parallax effect - stars move slower than foreground
            screen_y = self.camera.world_to_screen(star_y * 0.5)
            if -10 <= screen_y <= self.game_height + 10:
                sx = offset_x + star_x * scale
                sy = offset_y + screen_y * scale
                star_color = (200, 200, 255) if star_size > 2 else (150, 150, 200)
                pygame.draw.circle(screen, star_color, (int(sx), int(sy)),
                                  max(1, int(star_size * scale)))

        # Draw platforms
        for platform in self.platform_gen.platforms:
            screen_y = self.camera.world_to_screen(platform.y)
            if self.camera.is_visible(platform.y, 20):
                px = offset_x + platform.x * scale
                py = offset_y + screen_y * scale
                pw = platform.width * scale
                ph = 15 * scale

                # Platform gradient effect
                color = PURPLE if platform.y != 0 else BLUE
                pygame.draw.rect(screen, color,
                               (px, py, pw, ph))
                # Highlight edge
                pygame.draw.rect(screen, LIGHT_PURPLE,
                               (px, py, pw, 3 * scale))

        # Draw collectibles
        for collectible in self.collectibles:
            if not collectible.collected and self.camera.is_visible(collectible.y, 20):
                screen_y = self.camera.world_to_screen(collectible.y)
                cx = offset_x + collectible.x * scale
                cy = offset_y + screen_y * scale
                radius = int(collectible.radius * scale)

                color = GOLD if collectible.is_gem else SILVER
                pygame.draw.circle(screen, color, (int(cx), int(cy)), radius)
                # Shine effect
                pygame.draw.circle(screen, WHITE, (int(cx - radius//3), int(cy - radius//3)),
                                  max(1, radius // 3))

        # Draw enemies
        for enemy in self.enemies:
            if self.camera.is_visible(enemy.y, enemy.height):
                screen_y = self.camera.world_to_screen(enemy.y)
                ex, ey, ew, eh = enemy.get_bounds()
                ex = offset_x + ex * scale
                ey = offset_y + screen_y * scale - eh * scale / 2
                ew = ew * scale
                eh = eh * scale

                # Draw enemy as red creature
                pygame.draw.ellipse(screen, RED, (ex, ey, ew, eh))
                # Eyes
                eye_size = max(2, int(4 * scale))
                eye_y = int(ey + eh * 0.3)
                pygame.draw.circle(screen, WHITE,
                                  (int(ex + ew * 0.3), eye_y), eye_size)
                pygame.draw.circle(screen, WHITE,
                                  (int(ex + ew * 0.7), eye_y), eye_size)

        # Draw player
        screen_y = self.camera.world_to_screen(self.player.y)
        px = offset_x + self.player.x * scale
        py = offset_y + screen_y * scale
        pw = self.player.width * scale
        ph = self.player.height * scale

        # Blink when invincible
        if not self.player.is_invincible() or int(self.player.invincible_timer * 10) % 2 == 0:
            # Player body
            pygame.draw.rect(screen, LIGHT_BLUE, (px, py, pw, ph))
            # Player cape (fantasy element)
            cape_points = [
                (px + pw/2, py + ph * 0.2),
                (px - pw * 0.3, py + ph * 0.6),
                (px + pw/2, py + ph * 0.8)
            ]
            pygame.draw.polygon(screen, PURPLE, cape_points)
            # Player head
            head_radius = int(pw * 0.4)
            pygame.draw.circle(screen, GREEN, (int(px + pw/2), int(py + head_radius)),
                             head_radius)

        # UI overlay
        font_size = max(20, int(24 * scale))
        font = pygame.font.Font(None, font_size)

        # Score
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        # Lives
        lives_text = font.render(f"Lives: {self.lives}", True, WHITE)
        screen.blit(lives_text, (10, 40))

        # Height
        height_meters = int(-self.player.highest_y / 10)
        height_text = font.render(f"Height: {height_meters}m", True, WHITE)
        screen.blit(height_text, (10, 70))

        # Controls hint
        hint_font = pygame.font.Font(None, max(16, int(18 * scale)))
        hint_text = hint_font.render("Arrow Keys / WASD to move, SPACE/UP to jump", True, (200, 200, 200))
        screen.blit(hint_text, (10, screen_height - 30))

        # Game over
        if self.game_over:
            font_large = pygame.font.Font(None, max(36, int(48 * scale)))
            game_over_text = font_large.render("GAME OVER", True, RED)
            restart_text = font.render("Press R to Restart", True, WHITE)

            go_rect = game_over_text.get_rect(center=(screen_width // 2, screen_height // 2 - 30))
            r_rect = restart_text.get_rect(center=(screen_width // 2, screen_height // 2 + 30))

            screen.blit(game_over_text, go_rect)
            screen.blit(restart_text, r_rect)
