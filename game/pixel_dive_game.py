"""
Pixel Dive - Underwater Adventure/Shooter
Ocean exploration with treasure hunting and combat

Features:
- Dive underwater and explore
- Collect treasure chests and items
- Shoot harpoon at hostile sea creatures
- Oxygen meter - surface to refill
- Deeper = more danger and treasure
- Upgrade diving suit
"""

import pygame
import random
import math
from typing import Dict, List, Tuple, Optional
from game.utils.swimming_physics import SwimmingPhysics
from game.utils.oxygen_system import OxygenSystem
from game.utils.treasure_hunting import TreasureSpawner, Treasure


# Ocean color palette
DEEP_BLUE = (10, 50, 100)
MEDIUM_BLUE = (30, 100, 180)
LIGHT_BLUE = (100, 180, 255)
SURFACE_BLUE = (180, 220, 255)
SAND_COLOR = (210, 180, 140)
CORAL_PINK = (255, 127, 80)
CORAL_PURPLE = (138, 43, 226)
FISH_ORANGE = (255, 140, 0)
FISH_YELLOW = (255, 215, 0)
FISH_BLUE = (0, 191, 255)
DANGER_RED = (255, 50, 50)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)

# Game constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
WORLD_WIDTH = 3000
MAX_DEPTH = 2000
SURFACE_Y = 100


class Harpoon:
    """Projectile weapon"""

    def __init__(self, x: float, y: float, vx: float, vy: float):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.active = True
        self.damage = 1
        self.length = 25

    def update(self, dt: float):
        """Update harpoon position"""
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Deactivate if off screen or out of bounds
        if self.y < 0 or self.y > MAX_DEPTH + 200 or self.x < -100 or self.x > WORLD_WIDTH + 100:
            self.active = False


class SeaCreature:
    """Hostile or neutral sea creature"""

    def __init__(self, x: float, y: float, creature_type: str):
        self.x = x
        self.y = y
        self.type = creature_type
        self.vx = random.uniform(-80, 80)
        self.vy = random.uniform(-40, 40)
        self.health = 2 if creature_type == 'jellyfish' else 1
        self.max_health = self.health
        self.hostile = creature_type in ['shark', 'jellyfish']
        self.damage = 20 if creature_type == 'shark' else 10
        self.size = 40 if creature_type == 'shark' else 25
        self.active = True
        self.swim_timer = 0.0
        self.color = self._get_color()

    def _get_color(self) -> Tuple[int, int, int]:
        """Get creature color"""
        colors = {
            'fish': random.choice([FISH_ORANGE, FISH_YELLOW, FISH_BLUE]),
            'shark': (100, 100, 120),
            'jellyfish': (200, 150, 255),
        }
        return colors.get(self.type, FISH_BLUE)

    def update(self, dt: float, player_x: float, player_y: float):
        """Update creature behavior"""
        self.swim_timer += dt

        if self.hostile and self.type == 'shark':
            # Sharks chase player
            dx = player_x - self.x
            dy = player_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)

            if dist > 0 and dist < 400:
                # Chase player
                self.vx += (dx / dist) * 200 * dt
                self.vy += (dy / dist) * 200 * dt
            else:
                # Wander
                if random.random() < 0.01:
                    self.vx = random.uniform(-100, 100)
                    self.vy = random.uniform(-50, 50)

            # Limit speed
            speed = math.sqrt(self.vx*self.vx + self.vy*self.vy)
            if speed > 150:
                self.vx = (self.vx / speed) * 150
                self.vy = (self.vy / speed) * 150

        elif self.type == 'jellyfish':
            # Jellyfish float slowly
            self.vy = math.sin(self.swim_timer * 2) * 30
            self.vx *= 0.98

        else:
            # Peaceful fish swim in patterns
            self.vx += math.sin(self.swim_timer * 3) * 50 * dt
            self.vy += math.cos(self.swim_timer * 2) * 30 * dt

        # Apply water drag
        self.vx *= 0.98
        self.vy *= 0.98

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Keep in bounds
        if self.x < 0 or self.x > WORLD_WIDTH:
            self.vx = -self.vx
            self.x = max(0, min(WORLD_WIDTH, self.x))

        if self.y < SURFACE_Y or self.y > MAX_DEPTH:
            self.vy = -self.vy
            self.y = max(SURFACE_Y, min(MAX_DEPTH, self.y))

    def take_damage(self, amount: int):
        """Take damage from harpoon"""
        self.health -= amount
        if self.health <= 0:
            self.active = False


class DivingUpgrade:
    """Diving suit upgrade"""

    def __init__(self, name: str, cost: int, description: str):
        self.name = name
        self.cost = cost
        self.description = description
        self.purchased = False


class PixelDiveGame:
    """Main Pixel Dive game controller"""

    def __init__(self):
        """Initialize game state"""
        # Game state
        self.state = "menu"  # menu, diving, shop, game_over
        self.score = 0
        self.coins = 0
        self.time_elapsed = 0.0

        # Player
        self.player = SwimmingPhysics(WORLD_WIDTH // 2, SURFACE_Y)
        self.oxygen = OxygenSystem()
        self.player_size = 30
        self.player_health = 100
        self.max_health = 100

        # Camera
        self.camera_x = 0.0
        self.camera_y = 0.0

        # Treasures
        self.treasure_spawner = TreasureSpawner()
        self.treasure_spawner.spawn_treasures(WORLD_WIDTH, MAX_DEPTH, 60)

        # Sea creatures
        self.creatures: List[SeaCreature] = []
        self._spawn_creatures()

        # Harpoons
        self.harpoons: List[Harpoon] = []
        self.harpoon_cooldown = 0.0
        self.harpoon_speed = 400.0

        # Particles
        self.particles = []

        # Upgrades
        self.upgrades = [
            DivingUpgrade("Oxygen Tank +", 100, "Increase oxygen capacity"),
            DivingUpgrade("Efficient Lungs", 150, "Reduce oxygen consumption"),
            DivingUpgrade("Reinforced Suit", 200, "Increase max health"),
            DivingUpgrade("Power Harpoon", 250, "Faster harpoon reload"),
            DivingUpgrade("Speed Fins", 180, "Swim faster"),
        ]

        # Background elements
        self.coral_positions = self._generate_coral()
        self.bubble_timer = 0.0

    def _spawn_creatures(self):
        """Spawn sea creatures"""
        self.creatures.clear()

        # Spawn various creatures
        for _ in range(15):
            x = random.uniform(100, WORLD_WIDTH - 100)
            y = random.uniform(SURFACE_Y + 100, MAX_DEPTH - 100)
            creature_type = random.choice(['fish', 'fish', 'fish', 'shark'])
            self.creatures.append(SeaCreature(x, y, creature_type))

        # Spawn jellyfish at deeper levels
        for _ in range(5):
            x = random.uniform(100, WORLD_WIDTH - 100)
            y = random.uniform(MAX_DEPTH * 0.6, MAX_DEPTH - 100)
            self.creatures.append(SeaCreature(x, y, 'jellyfish'))

    def _generate_coral(self) -> List[Dict]:
        """Generate coral reef decorations"""
        coral = []
        for _ in range(40):
            x = random.uniform(0, WORLD_WIDTH)
            y = random.uniform(MAX_DEPTH - 200, MAX_DEPTH)
            size = random.randint(20, 60)
            color = random.choice([CORAL_PINK, CORAL_PURPLE])
            coral.append({'x': x, 'y': y, 'size': size, 'color': color})
        return coral

    def reset(self):
        """Reset game for new dive"""
        self.state = "diving"
        self.time_elapsed = 0.0
        self.player = SwimmingPhysics(WORLD_WIDTH // 2, SURFACE_Y)
        self.oxygen = OxygenSystem()
        self.player_health = self.max_health
        self.harpoons.clear()
        self.particles.clear()
        self.treasure_spawner.spawn_treasures(WORLD_WIDTH, MAX_DEPTH, 60)
        self._spawn_creatures()

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """
        Update game state.

        Args:
            dt: Delta time in seconds
            keys: Dictionary of key states
            mouse_pos: Mouse position (x, y)
        """
        if self.state == "menu":
            self._update_menu(dt, keys)
        elif self.state == "diving":
            self._update_diving(dt, keys, mouse_pos)
        elif self.state == "shop":
            self._update_shop(dt, keys)
        elif self.state == "game_over":
            self._update_game_over(dt, keys)

    def _update_menu(self, dt: float, keys: dict):
        """Update menu state"""
        if keys.get(pygame.K_SPACE):
            self.reset()
        elif keys.get(pygame.K_s):
            self.state = "shop"

    def _update_diving(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update diving gameplay"""
        self.time_elapsed += dt

        # Convert keys to format swimming physics expects
        swim_keys = {
            'left': keys.get(pygame.K_LEFT) or keys.get(pygame.K_a),
            'right': keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d),
            'up': keys.get(pygame.K_UP) or keys.get(pygame.K_w),
            'down': keys.get(pygame.K_DOWN) or keys.get(pygame.K_s),
        }

        # Update player
        self.player.update(dt, swim_keys)

        # Update oxygen
        depth = self.player.get_depth()
        self.oxygen.update(dt, self.player.is_underwater, depth)

        # Check oxygen depletion
        if self.oxygen.is_empty():
            self.player_health -= 30 * dt
            if self.player_health <= 0:
                self.state = "game_over"

        # Update camera (smooth follow)
        target_camera_x = self.player.x - SCREEN_WIDTH // 2
        target_camera_y = self.player.y - SCREEN_HEIGHT // 2

        self.camera_x += (target_camera_x - self.camera_x) * 5 * dt
        self.camera_y += (target_camera_y - self.camera_y) * 5 * dt

        # Keep camera in bounds
        self.camera_x = max(0, min(WORLD_WIDTH - SCREEN_WIDTH, self.camera_x))
        self.camera_y = max(0, min(MAX_DEPTH + 200 - SCREEN_HEIGHT, self.camera_y))

        # Shooting harpoon
        self.harpoon_cooldown = max(0, self.harpoon_cooldown - dt)

        if keys.get(pygame.K_SPACE) and self.harpoon_cooldown <= 0:
            # Shoot harpoon in direction of mouse
            world_mouse_x = mouse_pos[0] + self.camera_x
            world_mouse_y = mouse_pos[1] + self.camera_y

            dx = world_mouse_x - self.player.x
            dy = world_mouse_y - self.player.y
            dist = math.sqrt(dx*dx + dy*dy)

            if dist > 0:
                harpoon = Harpoon(
                    self.player.x,
                    self.player.y,
                    (dx / dist) * self.harpoon_speed,
                    (dy / dist) * self.harpoon_speed
                )
                self.harpoons.append(harpoon)
                self.harpoon_cooldown = 0.5

        # Update harpoons
        for harpoon in self.harpoons[:]:
            harpoon.update(dt)
            if not harpoon.active:
                self.harpoons.remove(harpoon)

        # Update creatures
        for creature in self.creatures[:]:
            creature.update(dt, self.player.x, self.player.y)

            # Check harpoon hits
            for harpoon in self.harpoons:
                if harpoon.active:
                    dx = creature.x - harpoon.x
                    dy = creature.y - harpoon.y
                    if math.sqrt(dx*dx + dy*dy) < creature.size:
                        creature.take_damage(harpoon.damage)
                        harpoon.active = False

                        if not creature.active:
                            self.score += 50
                            self.coins += 10
                            # Create particles
                            for _ in range(8):
                                self._create_particle(creature.x, creature.y, creature.color)

            # Check player collision with hostile creatures
            if creature.hostile and creature.active:
                dx = creature.x - self.player.x
                dy = creature.y - self.player.y
                if math.sqrt(dx*dx + dy*dy) < (creature.size + self.player_size) / 2:
                    self.player_health -= creature.damage * dt
                    if self.player_health <= 0:
                        self.state = "game_over"

            if not creature.active:
                self.creatures.remove(creature)

        # Update treasures
        self.treasure_spawner.update_animations(dt)

        # Check treasure collection
        collected = self.treasure_spawner.check_collection(
            self.player.x, self.player.y, 40
        )

        for treasure in collected:
            self.score += treasure.value
            self.coins += treasure.value // 10
            # Create particles
            color = self.treasure_spawner.get_treasure_color(treasure.type)
            for _ in range(10):
                self._create_particle(treasure.x, treasure.y, color)

        # Update particles
        self._update_particles(dt)

        # Create air bubbles
        self.bubble_timer += dt
        if self.bubble_timer > 0.2 and self.player.is_underwater:
            self.bubble_timer = 0
            self._create_particle(
                self.player.x + random.randint(-10, 10),
                self.player.y + random.randint(-10, 10),
                (200, 230, 255),
                lifetime=2.0,
                vy=-100
            )

        # Return to surface to shop
        if keys.get(pygame.K_e) and not self.player.is_underwater:
            self.state = "shop"

    def _update_shop(self, dt: float, keys: dict):
        """Update shop state"""
        if keys.get(pygame.K_ESCAPE):
            self.state = "menu"
        elif keys.get(pygame.K_SPACE):
            self.reset()

    def _update_game_over(self, dt: float, keys: dict):
        """Update game over state"""
        if keys.get(pygame.K_r):
            self.score = 0
            self.coins = 0
            self.state = "menu"

    def _create_particle(self, x: float, y: float, color: Tuple[int, int, int],
                         lifetime: float = 1.0, vy: float = None):
        """Create particle effect"""
        self.particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-30, 30),
            'vy': vy if vy is not None else random.uniform(-50, -20),
            'color': color,
            'lifetime': lifetime,
            'max_lifetime': lifetime,
            'size': random.randint(3, 8)
        })

    def _update_particles(self, dt: float):
        """Update particle effects"""
        for particle in self.particles[:]:
            particle['lifetime'] -= dt
            particle['x'] += particle['vx'] * dt
            particle['y'] += particle['vy'] * dt

            if particle['lifetime'] <= 0:
                self.particles.remove(particle)

    def render(self, screen: pygame.Surface):
        """
        Render the game.

        Args:
            screen: Pygame surface to render to
        """
        if self.state == "menu":
            self._render_menu(screen)
        elif self.state == "diving":
            self._render_diving(screen)
        elif self.state == "shop":
            self._render_shop(screen)
        elif self.state == "game_over":
            self._render_game_over(screen)

    def _render_menu(self, screen: pygame.Surface):
        """Render menu screen"""
        screen_width, screen_height = screen.get_size()

        # Gradient background
        for y in range(screen_height):
            ratio = y / screen_height
            color = (
                int(LIGHT_BLUE[0] * (1-ratio) + DEEP_BLUE[0] * ratio),
                int(LIGHT_BLUE[1] * (1-ratio) + DEEP_BLUE[1] * ratio),
                int(LIGHT_BLUE[2] * (1-ratio) + DEEP_BLUE[2] * ratio)
            )
            pygame.draw.line(screen, color, (0, y), (screen_width, y))

        # Title
        font_large = pygame.font.Font(None, 100)
        title = font_large.render("PIXEL DIVE", True, WHITE)
        title_rect = title.get_rect(center=(screen_width // 2, 150))
        screen.blit(title, title_rect)

        # Subtitle
        font_medium = pygame.font.Font(None, 45)
        subtitle = font_medium.render("Underwater Adventure", True, FISH_YELLOW)
        subtitle_rect = subtitle.get_rect(center=(screen_width // 2, 230))
        screen.blit(subtitle, subtitle_rect)

        # Stats
        font_small = pygame.font.Font(None, 36)
        y_offset = 330
        stats = [
            f"Total Score: {self.score}",
            f"Coins: {self.coins}",
        ]
        for stat in stats:
            text = font_small.render(stat, True, WHITE)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 50

        # Instructions
        y_offset = 480
        instructions = [
            "SPACE - Start Diving",
            "S - Visit Shop",
            "",
            "Controls:",
            "WASD/Arrows - Swim",
            "SPACE - Shoot Harpoon",
            "E at Surface - Shop",
        ]

        for instruction in instructions:
            color = FISH_YELLOW if instruction in ["SPACE - Start Diving", "S - Visit Shop"] else WHITE
            text = font_small.render(instruction, True, color)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 40

    def _render_diving(self, screen: pygame.Surface):
        """Render diving gameplay"""
        screen_width, screen_height = screen.get_size()

        # Ocean gradient based on depth
        for y in range(screen_height):
            world_y = self.camera_y + y
            depth_ratio = min(1.0, world_y / MAX_DEPTH)

            color = (
                int(SURFACE_BLUE[0] * (1-depth_ratio) + DEEP_BLUE[0] * depth_ratio),
                int(SURFACE_BLUE[1] * (1-depth_ratio) + DEEP_BLUE[1] * depth_ratio),
                int(SURFACE_BLUE[2] * (1-depth_ratio) + DEEP_BLUE[2] * depth_ratio)
            )
            pygame.draw.line(screen, color, (0, y), (screen_width, y))

        # Draw water surface
        if self.camera_y < SURFACE_Y + 100:
            surface_screen_y = SURFACE_Y - self.camera_y
            pygame.draw.line(screen, WHITE, (0, surface_screen_y), (screen_width, surface_screen_y), 3)

        # Draw ocean floor
        floor_y = MAX_DEPTH - self.camera_y
        if floor_y < screen_height:
            pygame.draw.rect(screen, SAND_COLOR, (0, floor_y, screen_width, screen_height - floor_y))

        # Draw coral
        for coral in self.coral_positions:
            screen_x = coral['x'] - self.camera_x
            screen_y = coral['y'] - self.camera_y

            if -100 <= screen_x <= screen_width + 100 and -100 <= screen_y <= screen_height + 100:
                # Simple coral shape
                points = [
                    (screen_x, screen_y),
                    (screen_x - coral['size']//3, screen_y - coral['size']),
                    (screen_x, screen_y - coral['size']//2),
                    (screen_x + coral['size']//3, screen_y - coral['size']),
                ]
                pygame.draw.polygon(screen, coral['color'], points)

        # Draw treasures
        visible_treasures = self.treasure_spawner.get_visible_treasures(
            self.camera_x, self.camera_y, screen_width, screen_height
        )

        for treasure in visible_treasures:
            screen_x = treasure.x - self.camera_x
            screen_y = treasure.y - self.camera_y + math.sin(treasure.bob_offset) * 5

            color = self.treasure_spawner.get_treasure_color(treasure.type)

            if treasure.type == 'chest':
                # Draw chest
                pygame.draw.rect(screen, color, (screen_x - 15, screen_y - 10, 30, 20))
                pygame.draw.rect(screen, FISH_YELLOW, (screen_x - 12, screen_y - 7, 24, 14))
            else:
                # Draw gem/coin
                pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), 10)
                pygame.draw.circle(screen, WHITE, (int(screen_x), int(screen_y)), 6)

        # Draw sea creatures
        for creature in self.creatures:
            screen_x = creature.x - self.camera_x
            screen_y = creature.y - self.camera_y

            if -100 <= screen_x <= screen_width + 100 and -100 <= screen_y <= screen_height + 100:
                if creature.type == 'shark':
                    # Draw shark
                    body_points = [
                        (screen_x + 30, screen_y),
                        (screen_x - 30, screen_y - 10),
                        (screen_x - 30, screen_y + 10),
                    ]
                    pygame.draw.polygon(screen, creature.color, body_points)
                    # Fin
                    pygame.draw.polygon(screen, creature.color, [
                        (screen_x, screen_y - 15),
                        (screen_x - 10, screen_y - 5),
                        (screen_x + 10, screen_y - 5),
                    ])
                elif creature.type == 'jellyfish':
                    # Draw jellyfish
                    pygame.draw.circle(screen, creature.color, (int(screen_x), int(screen_y)), 15)
                    for i in range(4):
                        pygame.draw.line(screen, creature.color,
                                       (screen_x + i*8 - 12, screen_y + 15),
                                       (screen_x + i*8 - 12, screen_y + 30), 2)
                else:
                    # Draw fish
                    body_points = [
                        (screen_x + 15, screen_y),
                        (screen_x - 10, screen_y - 8),
                        (screen_x - 10, screen_y + 8),
                    ]
                    pygame.draw.polygon(screen, creature.color, body_points)
                    # Tail
                    tail_points = [
                        (screen_x - 10, screen_y),
                        (screen_x - 20, screen_y - 8),
                        (screen_x - 20, screen_y + 8),
                    ]
                    pygame.draw.polygon(screen, creature.color, tail_points)

                # Health bar for damaged creatures
                if creature.health < creature.max_health:
                    health_ratio = creature.health / creature.max_health
                    pygame.draw.rect(screen, DANGER_RED, (screen_x - 15, screen_y - 25, 30, 4))
                    pygame.draw.rect(screen, GREEN, (screen_x - 15, screen_y - 25, 30 * health_ratio, 4))

        # Draw harpoons
        for harpoon in self.harpoons:
            screen_x = harpoon.x - self.camera_x
            screen_y = harpoon.y - self.camera_y
            # Calculate end point
            angle = math.atan2(harpoon.vy, harpoon.vx)
            end_x = screen_x - math.cos(angle) * harpoon.length
            end_y = screen_y - math.sin(angle) * harpoon.length
            pygame.draw.line(screen, (150, 150, 150), (end_x, end_y), (screen_x, screen_y), 3)
            pygame.draw.circle(screen, (100, 100, 100), (int(screen_x), int(screen_y)), 4)

        # Draw particles
        for particle in self.particles:
            screen_x = particle['x'] - self.camera_x
            screen_y = particle['y'] - self.camera_y
            alpha = particle['lifetime'] / particle['max_lifetime']
            size = int(particle['size'] * alpha)
            if size > 0:
                color = tuple(int(c * alpha) for c in particle['color'])
                pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), size)

        # Draw player (diver)
        player_screen_x = self.player.x - self.camera_x
        player_screen_y = self.player.y - self.camera_y

        # Body
        pygame.draw.circle(screen, (50, 50, 50), (int(player_screen_x), int(player_screen_y)), self.player_size // 2)
        # Helmet
        pygame.draw.circle(screen, (200, 200, 50), (int(player_screen_x), int(player_screen_y - 5)), 12)
        # Glass
        pygame.draw.circle(screen, (100, 200, 255), (int(player_screen_x), int(player_screen_y - 5)), 8)
        # Arms
        pygame.draw.line(screen, (50, 50, 50),
                        (player_screen_x - 15, player_screen_y),
                        (player_screen_x - 20, player_screen_y + 15), 4)
        pygame.draw.line(screen, (50, 50, 50),
                        (player_screen_x + 15, player_screen_y),
                        (player_screen_x + 20, player_screen_y + 15), 4)

        # Draw UI
        self._render_ui(screen)

    def _render_shop(self, screen: pygame.Surface):
        """Render shop screen"""
        screen_width, screen_height = screen.get_size()

        # Background
        screen.fill(MEDIUM_BLUE)

        # Title
        font_large = pygame.font.Font(None, 70)
        title = font_large.render("DIVING SHOP", True, WHITE)
        title_rect = title.get_rect(center=(screen_width // 2, 60))
        screen.blit(title, title_rect)

        # Coins
        font_medium = pygame.font.Font(None, 45)
        coins_text = font_medium.render(f"Coins: {self.coins}", True, FISH_YELLOW)
        screen.blit(coins_text, (screen_width - 250, 20))

        # Upgrades
        font_small = pygame.font.Font(None, 32)
        y_offset = 150

        for i, upgrade in enumerate(self.upgrades):
            color = (100, 100, 100) if upgrade.purchased else WHITE
            cost_color = GREEN if self.coins >= upgrade.cost and not upgrade.purchased else DANGER_RED

            name_text = font_small.render(upgrade.name, True, color)
            screen.blit(name_text, (100, y_offset))

            desc_text = font_small.render(upgrade.description, True, color)
            screen.blit(desc_text, (100, y_offset + 35))

            if not upgrade.purchased:
                cost_text = font_small.render(f"Cost: {upgrade.cost}", True, cost_color)
                screen.blit(cost_text, (screen_width - 250, y_offset + 15))

                # Buy button (placeholder - would need click handling)
                if self.coins >= upgrade.cost:
                    buy_text = font_small.render("[BUY]", True, GREEN)
                    screen.blit(buy_text, (screen_width - 350, y_offset + 15))
            else:
                owned_text = font_small.render("[OWNED]", True, GREEN)
                screen.blit(owned_text, (screen_width - 250, y_offset + 15))

            y_offset += 100

        # Instructions
        inst_text = font_small.render("SPACE - Continue Diving  |  ESC - Main Menu", True, WHITE)
        inst_rect = inst_text.get_rect(center=(screen_width // 2, screen_height - 40))
        screen.blit(inst_text, inst_rect)

    def _render_game_over(self, screen: pygame.Surface):
        """Render game over screen"""
        screen_width, screen_height = screen.get_size()

        # Dark overlay
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(200)
        overlay.fill(DEEP_BLUE)
        screen.blit(overlay, (0, 0))

        # Game Over text
        font_large = pygame.font.Font(None, 90)
        game_over = font_large.render("OUT OF OXYGEN!", True, DANGER_RED)
        game_over_rect = game_over.get_rect(center=(screen_width // 2, screen_height // 2 - 100))
        screen.blit(game_over, game_over_rect)

        # Final stats
        font_medium = pygame.font.Font(None, 40)
        y_offset = screen_height // 2

        stats = [
            f"Final Score: {self.score}",
            f"Coins Earned: {self.coins}",
            f"Time Survived: {int(self.time_elapsed)}s",
        ]

        for stat in stats:
            text = font_medium.render(stat, True, WHITE)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 50

        # Retry instruction
        retry_text = font_medium.render("Press R to Return to Menu", True, FISH_YELLOW)
        retry_rect = retry_text.get_rect(center=(screen_width // 2, screen_height - 80))
        screen.blit(retry_text, retry_rect)

    def _render_ui(self, screen: pygame.Surface):
        """Render UI overlay during diving"""
        screen_width, screen_height = screen.get_size()
        font = pygame.font.Font(None, 32)

        # Oxygen bar
        bar_width = 200
        bar_height = 25
        bar_x = 20
        bar_y = 20

        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        oxygen_width = int(bar_width * (self.oxygen.get_percentage() / 100))
        oxygen_color = GREEN if self.oxygen.get_percentage() > 50 else FISH_YELLOW if self.oxygen.get_percentage() > 25 else DANGER_RED
        pygame.draw.rect(screen, oxygen_color, (bar_x, bar_y, oxygen_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

        oxygen_text = font.render("Oxygen", True, WHITE)
        screen.blit(oxygen_text, (bar_x, bar_y - 25))

        # Health bar
        bar_y = 60
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        health_width = int(bar_width * (self.player_health / self.max_health))
        health_color = GREEN if self.player_health > 50 else FISH_YELLOW if self.player_health > 25 else DANGER_RED
        pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

        health_text = font.render("Health", True, WHITE)
        screen.blit(health_text, (bar_x, bar_y - 25))

        # Depth indicator
        depth = int(self.player.get_depth())
        depth_text = font.render(f"Depth: {depth}m", True, WHITE)
        screen.blit(depth_text, (bar_x, 110))

        # Score
        score_text = font.render(f"Score: {self.score}", True, FISH_YELLOW)
        screen.blit(score_text, (screen_width - 200, 20))

        # Coins
        coins_text = font.render(f"Coins: {self.coins}", True, FISH_YELLOW)
        screen.blit(coins_text, (screen_width - 200, 55))

        # Warning messages
        if self.oxygen.running_out:
            warning = font.render("LOW OXYGEN! Surface now!", True, DANGER_RED)
            warning_rect = warning.get_rect(center=(screen_width // 2, 50))
            screen.blit(warning, warning_rect)

        # Surface hint
        if not self.player.is_underwater:
            hint = font.render("Press E for Shop", True, WHITE)
            hint_rect = hint.get_rect(center=(screen_width // 2, screen_height - 40))
            screen.blit(hint, hint_rect)
