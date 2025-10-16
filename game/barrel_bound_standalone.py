"""
Barrel Bound - Donkey Kong style platform climbing game
Industrial/construction theme with barrels rolling down platforms

This is a standalone version with all dependencies inlined.
"""

import pygame
import random
import math
from typing import List, Tuple, Optional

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


# Platform Utilities (inlined)
def check_platform_collision(
    x: float, y: float, width: float, height: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float
) -> bool:
    """Check if entity collides with platform."""
    return (x < plat_x + plat_width and
            x + width > plat_x and
            y < plat_y + plat_height and
            y + height > plat_y)


def check_platform_landing(
    x: float, y: float, width: float, height: float, vy: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float,
    threshold: float = 10.0
) -> bool:
    """Check if entity is landing on top of platform."""
    if vy < 0:
        return False
    if not (x < plat_x + plat_width and x + width > plat_x):
        return False
    entity_bottom = y + height
    dist_to_platform = plat_y - entity_bottom
    return -threshold <= dist_to_platform <= threshold


def check_ladder_at(
    x: float, y: float, width: float, height: float,
    ladder_x: float, ladder_y: float, ladder_width: float, ladder_height: float
) -> bool:
    """Check if entity is overlapping with ladder."""
    center_x = x + width / 2
    center_y = y + height / 2
    return (ladder_x <= center_x <= ladder_x + ladder_width and
            ladder_y <= center_y <= ladder_y + ladder_height)


def apply_gravity(vy: float, gravity: float, dt: float, max_fall_speed: float = 500.0) -> float:
    """Apply gravity to vertical velocity."""
    vy += gravity * dt
    return min(vy, max_fall_speed)


def resolve_platform_collision(
    x: float, y: float, width: float, height: float, vy: float,
    plat_x: float, plat_y: float, plat_width: float, plat_height: float
) -> Tuple[float, float, bool]:
    """Resolve collision with platform and update position."""
    entity_bottom = y + height
    entity_top = y
    platform_top = plat_y
    platform_bottom = plat_y + plat_height

    if not (x < plat_x + plat_width and x + width > plat_x):
        return y, vy, False

    if vy >= 0 and entity_bottom >= platform_top and entity_top < platform_top:
        new_y = platform_top - height
        return new_y, 0.0, True

    if vy < 0 and entity_top <= platform_bottom and entity_bottom > platform_bottom:
        new_y = platform_bottom
        return new_y, 0.0, False

    return y, vy, False


# Game Classes
class Platform:
    """A platform that the player can stand on"""
    def __init__(self, x: float, y: float, width: float, height: float):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def render(self, screen: pygame.Surface):
        pygame.draw.rect(screen, PLATFORM_COLOR, (self.x, self.y, self.width, self.height))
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
        rail_width = 4
        pygame.draw.rect(screen, LADDER_COLOR, (self.x, self.y, rail_width, self.height))
        pygame.draw.rect(screen, LADDER_COLOR,
                        (self.x + self.width - rail_width, self.y, rail_width, self.height))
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
        self.on_ladder = False
        for ladder in ladders:
            if check_ladder_at(self.x, self.y, self.width, self.height,
                             ladder.x, ladder.y, ladder.width, ladder.height):
                self.on_ladder = True
                break

        self.vx = 0.0

        if self.on_ladder:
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
            if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
                self.vx = -self.speed
            if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
                self.vx = self.speed

            if (keys.get(pygame.K_w) or keys.get(pygame.K_UP) or keys.get(pygame.K_SPACE)) and self.on_ground:
                self.vy = self.jump_force
                self.on_ground = False

            self.vy = apply_gravity(self.vy, gravity, dt)

        self.x += self.vx * dt
        self.x = max(0, min(screen_width - self.width, self.x))

        self.y += self.vy * dt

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
        pygame.draw.rect(screen, PLAYER_COLOR, (self.x, self.y, self.width, self.height))
        hat_color = (255, 150, 0)
        pygame.draw.rect(screen, hat_color, (self.x - 2, self.y, self.width + 4, 8))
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
        self.vy = apply_gravity(self.vy, gravity, dt)
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rotation += self.vx * dt * 0.05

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

        if self.on_ground:
            on_any_platform = False
            for platform in platforms:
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
        pygame.draw.circle(screen, BARREL_COLOR, (center_x, center_y), self.width // 2)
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
            if check_platform_collision(
                self.x, self.y, self.width, self.height,
                player.x, player.y, player.width, player.height
            ):
                self.collected = True

    def render(self, screen: pygame.Surface):
        if not self.collected:
            offset_y = math.sin(self.bob_time) * 3
            center_x = int(self.x + self.width // 2)
            center_y = int(self.y + self.height // 2 + offset_y)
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
        self.win_zone: Tuple[float, float, float, float] = (0, 0, 0, 0)
        self._generate_level(screen_width, screen_height)

    def _generate_level(self, screen_width: int, screen_height: int):
        """Generate level layout"""
        platform_height = 15

        if self.level_num == 1:
            levels_y = [screen_height - 50, screen_height - 150, screen_height - 250,
                       screen_height - 350, screen_height - 450]

            for i, y in enumerate(levels_y):
                if i % 2 == 0:
                    self.platforms.append(Platform(0, y, screen_width, platform_height))
                else:
                    gap_size = 100
                    left_width = screen_width - gap_size - 50
                    self.platforms.append(Platform(0, y, left_width, platform_height))
                    self.platforms.append(Platform(screen_width - 50, y, 50, platform_height))

                if i < len(levels_y) - 1:
                    if i % 2 == 0:
                        ladder_x = screen_width - 70
                    else:
                        ladder_x = 30
                    ladder_height = levels_y[i] - levels_y[i + 1] + platform_height
                    self.ladders.append(Ladder(ladder_x, levels_y[i + 1], 20, ladder_height))

            for i, y in enumerate(levels_y[1:-1], 1):
                item_x = screen_width // 2 if i % 2 == 0 else 100
                self.items.append(Item(item_x, y - 30))

            self.barrel_spawn_pos = (20, levels_y[-1] - 30)
            self.win_zone = (screen_width - 100, levels_y[-1] - 50, 80, 40)

        elif self.level_num == 2:
            num_levels = 7
            for i in range(num_levels):
                y = screen_height - 80 - i * 80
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

                if i < num_levels - 1:
                    next_y = screen_height - 80 - (i + 1) * 80
                    ladder_height = y - next_y + platform_height
                    self.ladders.append(Ladder(ladder_x, next_y, 20, ladder_height))

                if i > 0 and i < num_levels - 1:
                    self.items.append(Item(screen_width * 0.2 + i * 40, y - 30))

            top_y = screen_height - 80 - (num_levels - 1) * 80
            self.barrel_spawn_pos = (20, top_y - 30)
            self.win_zone = (screen_width - 100, top_y - 50, 80, 40)

        else:
            num_levels = 6 + self.level_num
            for i in range(num_levels):
                y = screen_height - 60 - i * 70
                if i % 2 == 0:
                    plat_width = screen_width * 0.6
                    self.platforms.append(Platform(0, y, plat_width, platform_height))
                    ladder_x = plat_width - 40
                else:
                    plat_x = screen_width * 0.4
                    plat_width = screen_width * 0.6
                    self.platforms.append(Platform(plat_x, y, plat_width, platform_height))
                    ladder_x = plat_x + 20

                if i < num_levels - 1:
                    next_y = screen_height - 60 - (i + 1) * 70
                    ladder_height = y - next_y + platform_height
                    self.ladders.append(Ladder(ladder_x, next_y, 20, ladder_height))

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
            if keys.get(pygame.K_r):
                self.__init__()
            return

        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt

        self.player.update(dt, keys, self.level.platforms, self.level.ladders,
                          self.screen_width, self.gravity)

        self.barrel_spawn_timer += dt
        if self.barrel_spawn_timer >= self.barrel_spawn_interval:
            self.barrel_spawn_timer = 0.0
            direction = random.choice([-1, 1])
            self.barrels.append(Barrel(self.level.barrel_spawn_pos[0],
                                      self.level.barrel_spawn_pos[1], direction))

        for barrel in self.barrels[:]:
            barrel.update(dt, self.level.platforms, self.gravity)

            if barrel.y > self.screen_height + 50:
                self.barrels.remove(barrel)

            if self.invincibility_timer <= 0 and barrel.collides_with(self.player):
                self.lives -= 1
                self.invincibility_timer = self.invincibility_duration
                self.barrels.remove(barrel)

                if self.lives <= 0:
                    self.game_over = True
                else:
                    self.player.x = 50
                    self.player.y = self.screen_height - 100
                    self.player.vx = 0
                    self.player.vy = 0

        for item in self.level.items:
            item.update(dt, self.player)
            if item.collected:
                self.score += 100

        wx, wy, ww, wh = self.level.win_zone
        if check_platform_collision(self.player.x, self.player.y, self.player.width,
                                   self.player.height, wx, wy, ww, wh):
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

        for platform in self.level.platforms:
            platform.render(screen)

        for ladder in self.level.ladders:
            ladder.render(screen)

        wx, wy, ww, wh = self.level.win_zone
        pygame.draw.rect(screen, WIN_COLOR, (wx, wy, ww, wh))
        font = pygame.font.Font(None, 20)
        win_text = font.render("GOAL", True, (0, 0, 0))
        screen.blit(win_text, (wx + ww//2 - 20, wy + wh//2 - 10))

        for item in self.level.items:
            item.render(screen)

        for barrel in self.barrels:
            barrel.render(screen)

        if self.invincibility_timer <= 0 or int(self.invincibility_timer * 10) % 2 == 0:
            self.player.render(screen)

        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, TEXT_COLOR)
        lives_text = font.render(f"Lives: {self.lives}", True, TEXT_COLOR)
        level_text = font.render(f"Level: {self.current_level}", True, TEXT_COLOR)

        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (10, 50))
        screen.blit(level_text, (self.screen_width - 150, 10))

        small_font = pygame.font.Font(None, 24)
        inst_text = small_font.render("WASD/Arrows: Move | Space: Jump", True, TEXT_COLOR)
        screen.blit(inst_text, (self.screen_width // 2 - 150, self.screen_height - 30))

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
