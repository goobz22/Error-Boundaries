"""
Barrel Bound - Donkey Kong style platform climbing game
Industrial/construction theme with barrels rolling down platforms
"""

import pygame
import random
import math
from typing import List, Tuple, Optional
from game.utils.platform_utils import (
    check_platform_landing, check_ladder_at, apply_gravity,
    resolve_platform_collision, check_platform_collision
)

# Colors - Industrial/Construction Theme
BG_COLOR = (20, 20, 30)  # Dark background
PLATFORM_COLOR = (139, 90, 43)  # Brown wood
LADDER_COLOR = (180, 120, 60)  # Light brown
PLAYER_COLOR = (255, 200, 50)  # Yellow hard hat worker
BARREL_COLOR = (101, 67, 33)  # Dark brown barrel
BARREL_BAND_COLOR = (180, 120, 60)  # Barrel bands
ITEM_COLOR = (255, 215, 0)  # Gold collectible
TEXT_COLOR = (255, 255, 255)  # White text
WIN_COLOR = (50, 255, 50)  # Green win zone


class Platform:
    """A platform that the player can stand on"""
    def __init__(self, x: float, y: float, width: float, height: float):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def render(self, screen: pygame.Surface):
        pygame.draw.rect(screen, PLATFORM_COLOR, (self.x, self.y, self.width, self.height))
        # Add wood grain effect
        for i in range(int(self.height)):
            if i % 3 == 0:
                color = (min(255, PLATFORM_COLOR[0] + 10),
                        min(255, PLATFORM_COLOR[1] + 10),
                        min(255, PLATFORM_COLOR[2] + 10))
                pygame.draw.line(screen, color, (self.x, self.y + i),
                               (self.x + self.width, self.y + i))


class Ladder:
    """A ladder for climbing between platforms"""
    def __init__(self, x: float, y: float, width: float, height: float):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def render(self, screen: pygame.Surface):
        # Draw vertical rails
        rail_width = 4
        pygame.draw.rect(screen, LADDER_COLOR, (self.x, self.y, rail_width, self.height))
        pygame.draw.rect(screen, LADDER_COLOR,
                        (self.x + self.width - rail_width, self.y, rail_width, self.height))

        # Draw rungs
        rung_height = 3
        num_rungs = int(self.height / 20)
        for i in range(num_rungs):
            rung_y = self.y + i * 20
            pygame.draw.rect(screen, LADDER_COLOR,
                           (self.x, rung_y, self.width, rung_height))


class Player:
    """The player character"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 30
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.on_ladder = False
        self.speed = 150.0
        self.climb_speed = 100.0
        self.jump_force = -350.0

    def update(self, dt: float, keys: dict, platforms: List[Platform], ladders: List[Ladder],
               screen_width: int, gravity: float):
        """Update player physics and movement"""
        # Check ladder collision
        was_on_ladder = self.on_ladder
        self.on_ladder = False
        for ladder in ladders:
            if check_ladder_at(self.x, self.y, self.width, self.height,
                             ladder.x, ladder.y, ladder.width, ladder.height):
                self.on_ladder = True
                break

        # Handle input
        self.vx = 0.0

        if self.on_ladder:
            # On ladder - can move up/down
            self.vy = 0.0
            if keys.get(pygame.K_w) or keys.get(pygame.K_UP):
                self.vy = -self.climb_speed
            if keys.get(pygame.K_s) or keys.get(pygame.K_DOWN):
                self.vy = self.climb_speed
            if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
                self.vx = -self.speed
            if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
                self.vx = self.speed
        else:
            # Normal platform movement
            if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
                self.vx = -self.speed
            if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
                self.vx = self.speed

            # Jump
            if (keys.get(pygame.K_w) or keys.get(pygame.K_UP) or keys.get(pygame.K_SPACE)) and self.on_ground:
                self.vy = self.jump_force
                self.on_ground = False

            # Apply gravity
            self.vy = apply_gravity(self.vy, gravity, dt)

        # Update horizontal position
        self.x += self.vx * dt
        self.x = max(0, min(screen_width - self.width, self.x))

        # Update vertical position
        self.y += self.vy * dt

        # Platform collision
        if not self.on_ladder:
            self.on_ground = False
            for platform in platforms:
                if check_platform_landing(self.x, self.y, self.width, self.height, self.vy,
                                         platform.x, platform.y, platform.width, platform.height):
                    new_y, new_vy, on_ground = resolve_platform_collision(
                        self.x, self.y, self.width, self.height, self.vy,
                        platform.x, platform.y, platform.width, platform.height
                    )
                    self.y = new_y
                    self.vy = new_vy
                    self.on_ground = on_ground
                    if self.on_ground:
                        break

    def render(self, screen: pygame.Surface):
        # Draw player body
        pygame.draw.rect(screen, PLAYER_COLOR, (self.x, self.y, self.width, self.height))
        # Draw hard hat
        hat_color = (255, 150, 0)
        pygame.draw.rect(screen, hat_color, (self.x - 2, self.y, self.width + 4, 8))
        # Draw face
        pygame.draw.circle(screen, (255, 220, 180),
                          (int(self.x + self.width // 2), int(self.y + 15)), 7)


class Barrel:
    """Rolling barrel obstacle"""
    def __init__(self, x: float, y: float, direction: int = 1):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.vx = direction * random.uniform(80, 120)
        self.vy = 0.0
        self.rotation = 0.0
        self.on_ground = False

    def update(self, dt: float, platforms: List[Platform], gravity: float):
        """Update barrel physics"""
        # Apply gravity
        self.vy = apply_gravity(self.vy, gravity, dt)

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Update rotation based on horizontal speed
        self.rotation += self.vx * dt * 0.05

        # Platform collision
        self.on_ground = False
        for platform in platforms:
            if check_platform_landing(self.x, self.y, self.width, self.height, self.vy,
                                     platform.x, platform.y, platform.width, platform.height):
                new_y, new_vy, on_ground = resolve_platform_collision(
                    self.x, self.y, self.width, self.height, self.vy,
                    platform.x, platform.y, platform.width, platform.height
                )
                self.y = new_y
                self.vy = new_vy
                self.on_ground = on_ground
                if self.on_ground:
                    break

        # Fall off platform edges - check if we should fall
        if self.on_ground:
            on_any_platform = False
            for platform in platforms:
                # Check if barrel center is over platform
                barrel_center_x = self.x + self.width / 2
                if (platform.x <= barrel_center_x <= platform.x + platform.width and
                    abs(self.y + self.height - platform.y) < 5):
                    on_any_platform = True
                    break

            if not on_any_platform:
                self.on_ground = False

    def render(self, screen: pygame.Surface):
        center_x = int(self.x + self.width // 2)
        center_y = int(self.y + self.height // 2)

        # Draw barrel
        pygame.draw.circle(screen, BARREL_COLOR, (center_x, center_y), self.width // 2)

        # Draw barrel bands
        for angle_offset in [0, 120, 240]:
            angle = self.rotation + angle_offset
            end_x = center_x + int(self.width // 2 * math.cos(math.radians(angle)))
            end_y = center_y + int(self.width // 2 * math.sin(math.radians(angle)))
            pygame.draw.line(screen, BARREL_BAND_COLOR, (center_x, center_y), (end_x, end_y), 2)

    def collides_with(self, player: Player) -> bool:
        """Check collision with player"""
        return check_platform_collision(
            self.x, self.y, self.width, self.height,
            player.x, player.y, player.width, player.height
        )


class Item:
    """Collectible item"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 15
        self.height = 15
        self.collected = False
        self.bob_time = 0.0

    def update(self, dt: float, player: Player):
        """Update item"""
        if not self.collected:
            self.bob_time += dt * 3

            # Check collection
            if check_platform_collision(
                self.x, self.y, self.width, self.height,
                player.x, player.y, player.width, player.height
            ):
                self.collected = True

    def render(self, screen: pygame.Surface):
        if not self.collected:
            # Bobbing animation
            offset_y = math.sin(self.bob_time) * 3
            center_x = int(self.x + self.width // 2)
            center_y = int(self.y + self.height // 2 + offset_y)

            # Draw star shape
            points = []
            for i in range(5):
                angle = math.radians(i * 144 - 90)
                px = center_x + int(self.width // 2 * math.cos(angle))
                py = center_y + int(self.height // 2 * math.sin(angle))
                points.append((px, py))

            pygame.draw.polygon(screen, ITEM_COLOR, points)


class Level:
    """A single level layout"""
    def __init__(self, level_num: int, screen_width: int, screen_height: int):
        self.level_num = level_num
        self.platforms: List[Platform] = []
        self.ladders: List[Ladder] = []
        self.items: List[Item] = []
        self.barrel_spawn_pos: Tuple[float, float] = (0, 0)
        self.win_zone: Tuple[float, float, float, float] = (0, 0, 0, 0)  # x, y, width, height

        self._generate_level(screen_width, screen_height)

    def _generate_level(self, screen_width: int, screen_height: int):
        """Generate level layout"""
        platform_height = 15

        if self.level_num == 1:
            # Classic Donkey Kong style - diagonal platforms
            levels_y = [screen_height - 50, screen_height - 150, screen_height - 250,
                       screen_height - 350, screen_height - 450]

            for i, y in enumerate(levels_y):
                # Alternating platform positions
                if i % 2 == 0:
                    self.platforms.append(Platform(0, y, screen_width, platform_height))
                else:
                    # Gaps for falling barrels
                    gap_size = 100
                    left_width = screen_width - gap_size - 50
                    self.platforms.append(Platform(0, y, left_width, platform_height))
                    self.platforms.append(Platform(screen_width - 50, y, 50, platform_height))

                # Add ladders
                if i < len(levels_y) - 1:
                    if i % 2 == 0:
                        # Ladder on right
                        ladder_x = screen_width - 70
                    else:
                        # Ladder on left
                        ladder_x = 30

                    ladder_height = levels_y[i] - levels_y[i + 1] + platform_height
                    self.ladders.append(Ladder(ladder_x, levels_y[i + 1], 20, ladder_height))

            # Add items
            for i, y in enumerate(levels_y[1:-1], 1):
                item_x = screen_width // 2 if i % 2 == 0 else 100
                self.items.append(Item(item_x, y - 30))

            # Barrel spawn at top left
            self.barrel_spawn_pos = (20, levels_y[-1] - 30)

            # Win zone at top
            self.win_zone = (screen_width - 100, levels_y[-1] - 50, 80, 40)

        elif self.level_num == 2:
            # More complex layout with shorter platforms
            num_levels = 7
            for i in range(num_levels):
                y = screen_height - 80 - i * 80

                # Create platforms with varying widths
                if i % 3 == 0:
                    self.platforms.append(Platform(0, y, screen_width * 0.7, platform_height))
                    ladder_x = screen_width * 0.65
                elif i % 3 == 1:
                    self.platforms.append(Platform(screen_width * 0.3, y,
                                                  screen_width * 0.7, platform_height))
                    ladder_x = screen_width * 0.35
                else:
                    self.platforms.append(Platform(0, y, screen_width, platform_height))
                    ladder_x = screen_width * 0.5

                # Add ladder
                if i < num_levels - 1:
                    next_y = screen_height - 80 - (i + 1) * 80
                    ladder_height = y - next_y + platform_height
                    self.ladders.append(Ladder(ladder_x, next_y, 20, ladder_height))

                # Add items
                if i > 0 and i < num_levels - 1:
                    self.items.append(Item(screen_width * 0.2 + i * 40, y - 30))

            top_y = screen_height - 80 - (num_levels - 1) * 80
            self.barrel_spawn_pos = (20, top_y - 30)
            self.win_zone = (screen_width - 100, top_y - 50, 80, 40)

        else:
            # Level 3+ - zigzag pattern
            num_levels = 6 + self.level_num
            for i in range(num_levels):
                y = screen_height - 60 - i * 70

                # Zigzag platforms
                if i % 2 == 0:
                    plat_width = screen_width * 0.6
                    self.platforms.append(Platform(0, y, plat_width, platform_height))
                    ladder_x = plat_width - 40
                else:
                    plat_x = screen_width * 0.4
                    plat_width = screen_width * 0.6
                    self.platforms.append(Platform(plat_x, y, plat_width, platform_height))
                    ladder_x = plat_x + 20

                # Add ladder
                if i < num_levels - 1:
                    next_y = screen_height - 60 - (i + 1) * 70
                    ladder_height = y - next_y + platform_height
                    self.ladders.append(Ladder(ladder_x, next_y, 20, ladder_height))

                # Add items
                if i > 0 and i % 2 == 0:
                    self.items.append(Item(screen_width * 0.3, y - 30))

            top_y = screen_height - 60 - (num_levels - 1) * 70
            self.barrel_spawn_pos = (40, top_y - 30)
            self.win_zone = (screen_width - 120, top_y - 50, 100, 40)


class BarrelBoundGame:
    """Main game class"""

    def __init__(self):
        self.screen_width = 800
        self.screen_height = 600
        self.gravity = 800.0

        self.current_level = 1
        self.level: Optional[Level] = None
        self.player: Optional[Player] = None
        self.barrels: List[Barrel] = []

        self.score = 0
        self.lives = 3
        self.game_over = False
        self.win = False

        self.barrel_spawn_timer = 0.0
        self.barrel_spawn_interval = 2.5

        self.invincibility_timer = 0.0
        self.invincibility_duration = 2.0

        self._init_level()

    def _init_level(self):
        """Initialize current level"""
        self.level = Level(self.current_level, self.screen_width, self.screen_height)
        self.player = Player(50, self.screen_height - 100)
        self.barrels.clear()
        self.barrel_spawn_timer = 0.0

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over or self.win:
            # Check for restart
            if keys.get(pygame.K_r):
                self.__init__()
            return

        # Update invincibility
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt

        # Update player
        self.player.update(dt, keys, self.level.platforms, self.level.ladders,
                          self.screen_width, self.gravity)

        # Update barrels
        self.barrel_spawn_timer += dt
        if self.barrel_spawn_timer >= self.barrel_spawn_interval:
            self.barrel_spawn_timer = 0.0
            # Spawn barrel at top
            direction = random.choice([-1, 1])
            self.barrels.append(Barrel(self.level.barrel_spawn_pos[0],
                                      self.level.barrel_spawn_pos[1], direction))

        # Update existing barrels
        for barrel in self.barrels[:]:
            barrel.update(dt, self.level.platforms, self.gravity)

            # Remove barrels that fall off screen
            if barrel.y > self.screen_height + 50:
                self.barrels.remove(barrel)

            # Check collision with player
            if self.invincibility_timer <= 0 and barrel.collides_with(self.player):
                self.lives -= 1
                self.invincibility_timer = self.invincibility_duration
                self.barrels.remove(barrel)

                if self.lives <= 0:
                    self.game_over = True
                else:
                    # Reset player position
                    self.player.x = 50
                    self.player.y = self.screen_height - 100
                    self.player.vx = 0
                    self.player.vy = 0

        # Update items
        for item in self.level.items:
            item.update(dt, self.player)
            if item.collected:
                self.score += 100

        # Check win condition
        wx, wy, ww, wh = self.level.win_zone
        if check_platform_collision(self.player.x, self.player.y, self.player.width,
                                   self.player.height, wx, wy, ww, wh):
            # Check if all items collected
            all_collected = all(item.collected for item in self.level.items)
            if all_collected:
                self.score += 500
                self.current_level += 1

                if self.current_level > 5:
                    self.win = True
                else:
                    self._init_level()

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen.fill(BG_COLOR)

        # Draw platforms
        for platform in self.level.platforms:
            platform.render(screen)

        # Draw ladders
        for ladder in self.level.ladders:
            ladder.render(screen)

        # Draw win zone
        wx, wy, ww, wh = self.level.win_zone
        pygame.draw.rect(screen, WIN_COLOR, (wx, wy, ww, wh))
        font = pygame.font.Font(None, 20)
        win_text = font.render("GOAL", True, (0, 0, 0))
        screen.blit(win_text, (wx + ww//2 - 20, wy + wh//2 - 10))

        # Draw items
        for item in self.level.items:
            item.render(screen)

        # Draw barrels
        for barrel in self.barrels:
            barrel.render(screen)

        # Draw player (with flashing when invincible)
        if self.invincibility_timer <= 0 or int(self.invincibility_timer * 10) % 2 == 0:
            self.player.render(screen)

        # Draw UI
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, TEXT_COLOR)
        lives_text = font.render(f"Lives: {self.lives}", True, TEXT_COLOR)
        level_text = font.render(f"Level: {self.current_level}", True, TEXT_COLOR)

        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (10, 50))
        screen.blit(level_text, (self.screen_width - 150, 10))

        # Draw instructions
        small_font = pygame.font.Font(None, 24)
        inst_text = small_font.render("WASD/Arrows: Move | Space: Jump", True, TEXT_COLOR)
        screen.blit(inst_text, (self.screen_width // 2 - 150, self.screen_height - 30))

        # Draw game over / win
        if self.game_over:
            big_font = pygame.font.Font(None, 72)
            game_over_text = big_font.render("GAME OVER", True, (255, 0, 0))
            restart_text = font.render("Press R to Restart", True, TEXT_COLOR)
            screen.blit(game_over_text,
                       (self.screen_width // 2 - 180, self.screen_height // 2 - 50))
            screen.blit(restart_text,
                       (self.screen_width // 2 - 120, self.screen_height // 2 + 20))

        elif self.win:
            big_font = pygame.font.Font(None, 72)
            win_text = big_font.render("YOU WIN!", True, WIN_COLOR)
            final_score = font.render(f"Final Score: {self.score}", True, TEXT_COLOR)
            restart_text = font.render("Press R to Play Again", True, TEXT_COLOR)
            screen.blit(win_text,
                       (self.screen_width // 2 - 150, self.screen_height // 2 - 80))
            screen.blit(final_score,
                       (self.screen_width // 2 - 120, self.screen_height // 2))
            screen.blit(restart_text,
                       (self.screen_width // 2 - 130, self.screen_height // 2 + 40))
