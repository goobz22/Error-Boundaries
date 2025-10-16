"""
Robot Rumble - Arena Combat Game
Futuristic robot battle arena with weapons, hazards, and power cores.
Created for Error Boundaries engine.
"""

import pygame
import random
import math
from typing import List, Tuple, Optional
from game.utils.robot_combat import (
    Robot, Projectile, ArenaHazard, PowerCore,
    check_collision, check_rect_collision,
    create_arena_hazards, spawn_power_cores
)


# Futuristic metal color palette
METAL_DARK = (40, 45, 50)
METAL_LIGHT = (120, 130, 140)
METAL_SHINE = (180, 190, 200)
ELECTRIC_BLUE = (0, 180, 255)
ELECTRIC_YELLOW = (255, 255, 100)
SPARK_ORANGE = (255, 150, 50)
ENERGY_CYAN = (0, 255, 255)
HEALTH_GREEN = (0, 255, 100)
HEALTH_RED = (255, 50, 50)
ARENA_FLOOR = (60, 65, 70)
ARENA_GRID = (80, 85, 90)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Robot colors
PLAYER_COLOR = (0, 200, 255)  # Cyan
AI_COLORS = [
    (255, 50, 50),    # Red
    (255, 150, 0),    # Orange
    (200, 0, 255),    # Purple
    (255, 255, 0),    # Yellow
]

# Arena size
ARENA_WIDTH = 1200
ARENA_HEIGHT = 700


class RobotRumbleGame:
    """Main Robot Rumble game controller."""

    def __init__(self):
        """Initialize game state."""
        # Game state
        self.state = "menu"  # menu, battle, victory, defeat
        self.wave = 1
        self.score = 0
        self.kills = 0
        self.time_elapsed = 0.0

        # Arena
        self.hazards = create_arena_hazards(ARENA_WIDTH, ARENA_HEIGHT)

        # Player robot
        self.player = Robot(
            ARENA_WIDTH // 2,
            ARENA_HEIGHT // 2,
            PLAYER_COLOR,
            is_player=True,
            robot_id=0
        )

        # AI robots
        self.ai_robots: List[Robot] = []
        self.next_robot_id = 1

        # Projectiles
        self.projectiles: List[Projectile] = []

        # Power cores
        self.power_cores: List[PowerCore] = []
        self.next_core_spawn = 5.0

        # Particles (sparks and effects)
        self.particles = []

        # Camera shake
        self.camera_shake = 0.0

        # Input tracking for weapon switching
        self.weapon_switch_pressed = False

    def reset(self):
        """Reset game for new battle."""
        self.state = "battle"
        self.wave = 1
        self.score = 0
        self.kills = 0
        self.time_elapsed = 0.0

        # Reset player
        self.player = Robot(
            ARENA_WIDTH // 2,
            ARENA_HEIGHT // 2,
            PLAYER_COLOR,
            is_player=True,
            robot_id=0
        )

        # Reset arena
        self.hazards = create_arena_hazards(ARENA_WIDTH, ARENA_HEIGHT)
        self.power_cores.clear()
        self.projectiles.clear()
        self.particles.clear()

        # Spawn initial AI robots
        self._spawn_wave()

    def _spawn_wave(self):
        """Spawn new wave of AI robots."""
        ai_count = 2 + self.wave
        self.ai_robots.clear()

        for i in range(ai_count):
            # Spawn at random positions around edges
            if random.random() < 0.5:
                x = random.choice([100, ARENA_WIDTH - 100])
                y = random.randint(100, ARENA_HEIGHT - 100)
            else:
                x = random.randint(100, ARENA_WIDTH - 100)
                y = random.choice([100, ARENA_HEIGHT - 100])

            color = random.choice(AI_COLORS)
            robot = Robot(x, y, color, is_player=False, robot_id=self.next_robot_id)
            self.next_robot_id += 1
            self.ai_robots.append(robot)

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
        elif self.state == "battle":
            self._update_battle(dt, keys, mouse_pos)
        elif self.state in ["victory", "defeat"]:
            self._update_end_screen(dt, keys)

    def _update_menu(self, dt: float, keys: dict):
        """Update menu state."""
        if keys.get(pygame.K_SPACE):
            self.reset()

    def _update_battle(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update battle state."""
        self.time_elapsed += dt

        # Update camera shake
        if self.camera_shake > 0:
            self.camera_shake -= dt

        # Player movement
        dx = 0.0
        dy = 0.0
        if keys.get(pygame.K_w) or keys.get(pygame.K_UP):
            dy -= 1.0
        if keys.get(pygame.K_s) or keys.get(pygame.K_DOWN):
            dy += 1.0
        if keys.get(pygame.K_a) or keys.get(pygame.K_LEFT):
            dx -= 1.0
        if keys.get(pygame.K_d) or keys.get(pygame.K_RIGHT):
            dx += 1.0

        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707

        # Move player
        old_x, old_y = self.player.x, self.player.y
        self.player.move(dx, dy, dt)

        # Keep player in bounds
        half_size = self.player.size / 2
        self.player.x = max(half_size + 20, min(ARENA_WIDTH - half_size - 20, self.player.x))
        self.player.y = max(half_size + 20, min(ARENA_HEIGHT - half_size - 20, self.player.y))

        # Update player rotation to face mouse
        self.player.rotation = math.atan2(
            mouse_pos[1] - self.player.y,
            mouse_pos[0] - self.player.x
        )

        # Weapon switching
        if keys.get(pygame.K_q):
            if not self.weapon_switch_pressed:
                self.player.cycle_weapon(-1)
                self.weapon_switch_pressed = True
        elif keys.get(pygame.K_e):
            if not self.weapon_switch_pressed:
                self.player.cycle_weapon(1)
                self.weapon_switch_pressed = True
        else:
            self.weapon_switch_pressed = False

        # Player firing (left mouse button)
        if keys.get(pygame.K_SPACE) or keys.get('mouse_left'):
            projectiles = self.player.fire_weapon(mouse_pos[0], mouse_pos[1])
            self.projectiles.extend(projectiles)

        # Player melee (right click or F key)
        if keys.get(pygame.K_f) or keys.get('mouse_right'):
            if self.player.melee_attack():
                self._check_melee_hits(self.player, self.ai_robots)

        # Update player
        self.player.update(dt)

        # Update AI robots
        for robot in self.ai_robots[:]:
            self._update_ai_robot(robot, dt)
            robot.update(dt)

        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile.update(dt)
            if not projectile.is_alive():
                self.projectiles.remove(projectile)

        # Update hazards
        for hazard in self.hazards:
            hazard.update(dt)

        # Update power cores
        for core in self.power_cores[:]:
            core.update(dt)

        # Spawn new power cores
        self.next_core_spawn -= dt
        if self.next_core_spawn <= 0:
            self.next_core_spawn = random.uniform(8.0, 15.0)
            new_cores = spawn_power_cores(ARENA_WIDTH, ARENA_HEIGHT, 1)
            self.power_cores.extend(new_cores)

        # Check collisions
        self._check_collisions()

        # Update particles
        self._update_particles(dt)

        # Check win/loss conditions
        if not self.player.is_alive():
            self.state = "defeat"
        elif len(self.ai_robots) == 0:
            # Wave complete
            self.wave += 1
            self.score += 1000 * self.wave
            self._spawn_wave()
            # Heal player slightly
            self.player.health = min(self.player.max_health, self.player.health + 30)

    def _update_ai_robot(self, robot: Robot, dt: float):
        """Update AI robot behavior."""
        robot.ai_timer += dt

        # Simple AI: move toward player and shoot
        dx = self.player.x - robot.x
        dy = self.player.y - robot.y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            # Normalize direction
            dx /= dist
            dy /= dist

            # Move toward player if far, away if too close
            if dist > 300:
                robot.move(dx, dy, dt)
            elif dist < 150:
                robot.move(-dx, -dy, dt)

            # Keep in bounds
            half_size = robot.size / 2
            robot.x = max(half_size + 20, min(ARENA_WIDTH - half_size - 20, robot.x))
            robot.y = max(half_size + 20, min(ARENA_HEIGHT - half_size - 20, robot.y))

            # Fire at player periodically
            if robot.ai_timer > 1.5:
                robot.ai_timer = 0.0
                projectiles = robot.fire_weapon(self.player.x, self.player.y)
                self.projectiles.extend(projectiles)

            # Update rotation to face player
            robot.rotation = math.atan2(dy, dx)

    def _check_collisions(self):
        """Check all game collisions."""
        # Projectile vs robot collisions
        for projectile in self.projectiles[:]:
            # Check hit on player
            if projectile.owner_id != 0:  # Not player's projectile
                if check_collision(
                    projectile.x, projectile.y, projectile.size,
                    self.player.x, self.player.y, self.player.size
                ):
                    self.player.take_damage(projectile.damage)
                    self.projectiles.remove(projectile)
                    self._create_impact_particles(projectile.x, projectile.y, projectile.color)
                    self.camera_shake = 0.15
                    continue

            # Check hits on AI robots
            if projectile.owner_id == 0:  # Player's projectile
                for robot in self.ai_robots[:]:
                    if check_collision(
                        projectile.x, projectile.y, projectile.size,
                        robot.x, robot.y, robot.size
                    ):
                        robot.take_damage(projectile.damage)
                        self.projectiles.remove(projectile)
                        self._create_impact_particles(projectile.x, projectile.y, projectile.color)
                        self.score += 10

                        if not robot.is_alive():
                            self._destroy_robot(robot)
                        break

        # Hazard collisions
        for hazard in self.hazards:
            if not hazard.active:
                continue

            # Player vs hazard
            px, py, pw, ph = self.player.get_bounds()
            if check_rect_collision(px, py, pw, ph, hazard.x, hazard.y, hazard.width, hazard.height):
                if hazard.type == "electric_wall":
                    self.player.take_damage(hazard.damage * 0.5)  # Reduced damage per frame
                    self._create_spark_particles(self.player.x, self.player.y)

            # AI robots vs hazards
            for robot in self.ai_robots[:]:
                rx, ry, rw, rh = robot.get_bounds()
                if check_rect_collision(rx, ry, rw, rh, hazard.x, hazard.y, hazard.width, hazard.height):
                    robot.take_damage(hazard.damage * 0.5)
                    if not robot.is_alive():
                        self._destroy_robot(robot)

        # Power core collection
        for core in self.power_cores[:]:
            if core.collected:
                continue

            if check_collision(
                core.x, core.y, core.size,
                self.player.x, self.player.y, self.player.size
            ):
                core.collected = True
                self.player.restore_energy(core.energy_restore)
                self.score += 100
                self._create_collect_particles(core.x, core.y)
                self.power_cores.remove(core)

    def _check_melee_hits(self, attacker: Robot, targets: List[Robot]):
        """Check melee attack hits."""
        for target in targets[:]:
            dist = math.sqrt(
                (target.x - attacker.x) ** 2 +
                (target.y - attacker.y) ** 2
            )
            if dist < attacker.melee_range:
                target.take_damage(attacker.melee_damage)
                self._create_impact_particles(target.x, target.y, SPARK_ORANGE)
                self.camera_shake = 0.2
                self.score += 20

                if not target.is_alive():
                    self._destroy_robot(target)

    def _destroy_robot(self, robot: Robot):
        """Destroy AI robot."""
        if robot in self.ai_robots:
            self.ai_robots.remove(robot)
            self.kills += 1
            self.score += 500
            self._create_explosion_particles(robot.x, robot.y)
            self.camera_shake = 0.3

    def _create_impact_particles(self, x: float, y: float, color: Tuple[int, int, int]):
        """Create impact particles."""
        for _ in range(8):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(50, 150)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color': color,
                'lifetime': random.uniform(0.3, 0.6),
                'max_lifetime': 0.6,
                'size': random.randint(2, 5)
            })

    def _create_spark_particles(self, x: float, y: float):
        """Create electric spark particles."""
        for _ in range(5):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(100, 200)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color': ELECTRIC_YELLOW,
                'lifetime': random.uniform(0.2, 0.4),
                'max_lifetime': 0.4,
                'size': random.randint(2, 4)
            })

    def _create_explosion_particles(self, x: float, y: float):
        """Create explosion particles."""
        for _ in range(30):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(100, 300)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color': random.choice([SPARK_ORANGE, ELECTRIC_YELLOW, (255, 255, 255)]),
                'lifetime': random.uniform(0.5, 1.5),
                'max_lifetime': 1.5,
                'size': random.randint(3, 8)
            })

    def _create_collect_particles(self, x: float, y: float):
        """Create collection effect particles."""
        for _ in range(15):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(50, 150)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - 50,  # Upward bias
                'color': ENERGY_CYAN,
                'lifetime': random.uniform(0.5, 1.0),
                'max_lifetime': 1.0,
                'size': random.randint(3, 6)
            })

    def _update_particles(self, dt: float):
        """Update particle effects."""
        for particle in self.particles[:]:
            particle['lifetime'] -= dt
            particle['x'] += particle['vx'] * dt
            particle['y'] += particle['vy'] * dt
            particle['vy'] += 200 * dt  # Gravity

            if particle['lifetime'] <= 0:
                self.particles.remove(particle)

    def _update_end_screen(self, dt: float, keys: dict):
        """Update victory/defeat screen."""
        if keys.get(pygame.K_SPACE):
            self.reset()
        elif keys.get(pygame.K_ESCAPE):
            self.state = "menu"

    def render(self, screen: pygame.Surface):
        """
        Render the game.

        Args:
            screen: Pygame surface to render to
        """
        screen_width, screen_height = screen.get_size()

        if self.state == "menu":
            self._render_menu(screen)
        elif self.state == "battle":
            self._render_battle(screen)
        elif self.state in ["victory", "defeat"]:
            self._render_end_screen(screen)

    def _render_menu(self, screen: pygame.Surface):
        """Render menu screen."""
        screen_width, screen_height = screen.get_size()
        screen.fill(METAL_DARK)

        # Title
        font_large = pygame.font.Font(None, 90)
        title = font_large.render("ROBOT RUMBLE", True, ELECTRIC_BLUE)
        title_rect = title.get_rect(center=(screen_width // 2, 150))
        screen.blit(title, title_rect)

        # Subtitle
        font_medium = pygame.font.Font(None, 45)
        subtitle = font_medium.render("Arena Combat", True, ELECTRIC_YELLOW)
        subtitle_rect = subtitle.get_rect(center=(screen_width // 2, 230))
        screen.blit(subtitle, subtitle_rect)

        # Instructions
        font_small = pygame.font.Font(None, 32)
        y_offset = 320

        instructions = [
            "CONTROLS:",
            "",
            "WASD / Arrow Keys - Move",
            "Mouse - Aim",
            "SPACE / Left Click - Fire Weapon",
            "F / Right Click - Melee Attack",
            "Q / E - Cycle Weapons",
            "",
            "OBJECTIVE:",
            "Destroy all enemy robots to advance waves!",
            "Collect power cores to restore energy.",
            "Avoid arena hazards!",
            "",
            "Press SPACE to Start"
        ]

        for line in instructions:
            color = ELECTRIC_YELLOW if "CONTROLS" in line or "OBJECTIVE" in line else WHITE
            color = ENERGY_CYAN if "Press SPACE" in line else color
            text = font_small.render(line, True, color)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 35

    def _render_battle(self, screen: pygame.Surface):
        """Render battle screen."""
        screen_width, screen_height = screen.get_size()

        # Camera shake offset
        shake_x = 0
        shake_y = 0
        if self.camera_shake > 0:
            shake_x = random.randint(-5, 5)
            shake_y = random.randint(-5, 5)

        # Fill background
        screen.fill(ARENA_FLOOR)

        # Draw grid pattern
        grid_size = 50
        for x in range(0, ARENA_WIDTH, grid_size):
            pygame.draw.line(screen, ARENA_GRID, (x + shake_x, 0 + shake_y), (x + shake_x, ARENA_HEIGHT + shake_y))
        for y in range(0, ARENA_HEIGHT, grid_size):
            pygame.draw.line(screen, ARENA_GRID, (0 + shake_x, y + shake_y), (ARENA_WIDTH + shake_x, y + shake_y))

        # Draw hazards
        for hazard in self.hazards:
            self._render_hazard(screen, hazard, shake_x, shake_y)

        # Draw power cores
        for core in self.power_cores:
            if not core.collected:
                self._render_power_core(screen, core, shake_x, shake_y)

        # Draw particles
        for particle in self.particles:
            alpha = particle['lifetime'] / particle['max_lifetime']
            size = int(particle['size'] * alpha)
            if size > 0:
                color = tuple(int(c * alpha) for c in particle['color'])
                pygame.draw.circle(screen, color,
                                 (int(particle['x']) + shake_x, int(particle['y']) + shake_y), size)

        # Draw projectiles
        for projectile in self.projectiles:
            self._render_projectile(screen, projectile, shake_x, shake_y)

        # Draw robots
        self._render_robot(screen, self.player, shake_x, shake_y)
        for robot in self.ai_robots:
            self._render_robot(screen, robot, shake_x, shake_y)

        # Draw UI
        self._render_ui(screen)

    def _render_hazard(self, screen: pygame.Surface, hazard: ArenaHazard, ox: int, oy: int):
        """Render arena hazard."""
        if hazard.type == "electric_wall":
            # Electric wall effect
            pygame.draw.rect(screen, METAL_LIGHT,
                           (hazard.x + ox, hazard.y + oy, hazard.width, hazard.height))
            # Electric arcs
            if random.random() < 0.3:
                if hazard.width > hazard.height:  # Horizontal wall
                    x1 = random.randint(int(hazard.x), int(hazard.x + hazard.width))
                    pygame.draw.line(screen, ELECTRIC_BLUE,
                                   (x1 + ox, hazard.y + oy),
                                   (x1 + ox, hazard.y + hazard.height + oy), 2)
                else:  # Vertical wall
                    y1 = random.randint(int(hazard.y), int(hazard.y + hazard.height))
                    pygame.draw.line(screen, ELECTRIC_BLUE,
                                   (hazard.x + ox, y1 + oy),
                                   (hazard.x + hazard.width + ox, y1 + oy), 2)
        elif hazard.type == "pit":
            # Pit
            pygame.draw.rect(screen, BLACK, (hazard.x + ox, hazard.y + oy, hazard.width, hazard.height))
            pygame.draw.rect(screen, METAL_DARK, (hazard.x + ox, hazard.y + oy, hazard.width, hazard.height), 3)

    def _render_power_core(self, screen: pygame.Surface, core: PowerCore, ox: int, oy: int):
        """Render power core."""
        # Pulsing effect
        pulse = 1.0 + math.sin(core.pulse_timer) * 0.3
        size = int(core.size * pulse)

        # Outer glow
        pygame.draw.circle(screen, ENERGY_CYAN, (int(core.x) + ox, int(core.y) + oy), size + 5)
        # Core
        pygame.draw.circle(screen, WHITE, (int(core.x) + ox, int(core.y) + oy), size)
        # Inner highlight
        pygame.draw.circle(screen, ENERGY_CYAN, (int(core.x) + ox, int(core.y) + oy), size // 2)

    def _render_projectile(self, screen: pygame.Surface, proj: Projectile, ox: int, oy: int):
        """Render projectile."""
        # Trail effect
        trail_length = 3
        for i in range(trail_length):
            alpha = 1.0 - (i / trail_length)
            size = int(proj.size * alpha)
            offset_x = -proj.vx * 0.01 * i
            offset_y = -proj.vy * 0.01 * i
            color = tuple(int(c * alpha) for c in proj.color)
            pygame.draw.circle(screen, color,
                             (int(proj.x + offset_x) + ox, int(proj.y + offset_y) + oy), size)

        # Main projectile
        pygame.draw.circle(screen, proj.color, (int(proj.x) + ox, int(proj.y) + oy), int(proj.size))
        pygame.draw.circle(screen, WHITE, (int(proj.x) + ox, int(proj.y) + oy), int(proj.size // 2))

    def _render_robot(self, screen: pygame.Surface, robot: Robot, ox: int, oy: int):
        """Render robot."""
        x = int(robot.x) + ox
        y = int(robot.y) + oy

        # Flash when damaged
        color = robot.color
        if robot.damaged_flash > 0:
            flash_amount = int((robot.damaged_flash / 0.2) * 100)
            color = tuple(min(255, c + flash_amount) for c in color)

        # Robot body (hexagon)
        size = robot.size / 2
        points = []
        for i in range(6):
            angle = robot.rotation + (i * math.pi / 3)
            px = x + math.cos(angle) * size
            py = y + math.sin(angle) * size
            points.append((px, py))

        pygame.draw.polygon(screen, METAL_DARK, points)
        pygame.draw.polygon(screen, color, points, 3)

        # Weapon indicator (barrel)
        barrel_length = size + 10
        barrel_x = x + math.cos(robot.rotation) * barrel_length
        barrel_y = y + math.sin(robot.rotation) * barrel_length
        pygame.draw.line(screen, color, (x, y), (barrel_x, barrel_y), 4)
        pygame.draw.circle(screen, WHITE, (int(barrel_x), int(barrel_y)), 3)

        # Center core
        pygame.draw.circle(screen, METAL_LIGHT, (x, y), int(size * 0.4))
        pygame.draw.circle(screen, color, (x, y), int(size * 0.2))

        # Health bar
        bar_width = robot.size
        bar_height = 5
        bar_x = x - bar_width / 2
        bar_y = y - robot.size / 2 - 15

        # Background
        pygame.draw.rect(screen, METAL_DARK, (bar_x, bar_y, bar_width, bar_height))
        # Health
        health_width = (robot.health / robot.max_health) * bar_width
        health_color = HEALTH_GREEN if robot.health > 50 else HEALTH_RED
        pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)

        # Energy bar (for player)
        if robot.is_player:
            bar_y += 8
            pygame.draw.rect(screen, METAL_DARK, (bar_x, bar_y, bar_width, bar_height))
            energy_width = (robot.energy / robot.max_energy) * bar_width
            pygame.draw.rect(screen, ENERGY_CYAN, (bar_x, bar_y, energy_width, bar_height))
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)

    def _render_ui(self, screen: pygame.Surface):
        """Render UI overlay."""
        screen_width, screen_height = screen.get_size()
        font = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 28)

        # Wave
        wave_text = font.render(f"Wave: {self.wave}", True, ELECTRIC_YELLOW)
        screen.blit(wave_text, (10, 10))

        # Score
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 50))

        # Kills
        kills_text = font.render(f"Kills: {self.kills}", True, HEALTH_RED)
        screen.blit(kills_text, (10, 90))

        # Enemies remaining
        enemies_text = font_small.render(f"Enemies: {len(self.ai_robots)}", True, WHITE)
        screen.blit(enemies_text, (10, 130))

        # Current weapon
        weapon_names = ["LASER", "MISSILE", "PLASMA"]
        weapon_name = weapon_names[self.player.current_weapon]
        weapon_text = font.render(f"Weapon: {weapon_name}", True, ELECTRIC_BLUE)
        weapon_rect = weapon_text.get_rect(topright=(screen_width - 10, 10))
        screen.blit(weapon_text, weapon_rect)

        # Controls reminder
        controls_text = font_small.render("Q/E: Switch Weapon | F: Melee", True, METAL_SHINE)
        controls_rect = controls_text.get_rect(bottomleft=(10, screen_height - 10))
        screen.blit(controls_text, controls_rect)

    def _render_end_screen(self, screen: pygame.Surface):
        """Render victory/defeat screen."""
        screen_width, screen_height = screen.get_size()

        # Render battle state in background
        self._render_battle(screen)

        # Dark overlay
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Title
        font_large = pygame.font.Font(None, 80)
        font_medium = pygame.font.Font(None, 50)
        font_small = pygame.font.Font(None, 35)

        if self.state == "defeat":
            title = font_large.render("DEFEATED", True, HEALTH_RED)
        else:
            title = font_large.render("VICTORY", True, HEALTH_GREEN)

        title_rect = title.get_rect(center=(screen_width // 2, 200))
        screen.blit(title, title_rect)

        # Stats
        y_offset = 320
        stats = [
            f"Wave Reached: {self.wave}",
            f"Total Kills: {self.kills}",
            f"Final Score: {self.score}",
        ]

        for stat in stats:
            text = font_medium.render(stat, True, WHITE)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(text, text_rect)
            y_offset += 60

        # Instructions
        y_offset += 50
        restart_text = font_small.render("SPACE: Play Again  |  ESC: Main Menu", True, ELECTRIC_BLUE)
        restart_rect = restart_text.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(restart_text, restart_rect)
