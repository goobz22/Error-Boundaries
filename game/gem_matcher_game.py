"""
Gem Matcher Deluxe - Match-3 Puzzle Game
A sparkly, vibrant match-3 game with cascading effects and special gems
"""

import pygame
import random
import math
from typing import List, Tuple, Optional, Set
from game.utils.match_detection import (
    GemType, MatchDetector, CascadeManager, SpecialGemHandler
)


# Grid configuration
GRID_SIZE = 8
CELL_SIZE = 60

# Colors - Vibrant and sparkly
COLORS = {
    GemType.RED: (255, 50, 50),
    GemType.BLUE: (50, 150, 255),
    GemType.GREEN: (50, 255, 100),
    GemType.YELLOW: (255, 255, 50),
    GemType.PURPLE: (200, 50, 255),
    GemType.ORANGE: (255, 150, 50),
    GemType.BOMB: (100, 100, 100),
    GemType.LIGHTNING: (255, 255, 255),
    GemType.EMPTY: (0, 0, 0)
}

# UI Colors
BG_COLOR = (20, 20, 40)
GRID_COLOR = (40, 40, 60)
SELECTED_COLOR = (255, 255, 255)
TEXT_COLOR = (255, 255, 255)
HIGHLIGHT_COLOR = (255, 255, 100)

# Scoring
MATCH_3_SCORE = 100
MATCH_4_SCORE = 200
MATCH_5_SCORE = 400
BOMB_SCORE = 50
LIGHTNING_SCORE = 100
COMBO_MULTIPLIER = 1.5


class Particle:
    """Sparkle particle for visual effects"""

    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.vx = random.uniform(-100, 100)
        self.vy = random.uniform(-150, -50)
        self.color = color
        self.lifetime = random.uniform(0.3, 0.8)
        self.age = 0.0
        self.size = random.randint(2, 5)

    def update(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 300 * dt  # Gravity
        self.age += dt

    def is_alive(self) -> bool:
        return self.age < self.lifetime

    def render(self, screen: pygame.Surface, offset_x: float, offset_y: float):
        alpha = 1.0 - (self.age / self.lifetime)
        size = int(self.size * alpha)
        if size > 0:
            color = tuple(int(c * alpha) for c in self.color)
            pygame.draw.circle(
                screen, color,
                (int(self.x + offset_x), int(self.y + offset_y)),
                size
            )


class Gem:
    """Represents a gem in the grid with animation"""

    def __init__(self, x: int, y: int, gem_type: GemType):
        self.grid_x = x
        self.grid_y = y
        self.gem_type = gem_type
        self.visual_y = float(y)  # For falling animation
        self.target_y = float(y)
        self.falling = False
        self.sparkle_timer = random.uniform(0, 2.0)
        self.scale = 1.0
        self.rotation = 0.0

    def update(self, dt: float):
        # Falling animation
        if self.falling:
            self.visual_y += (self.target_y - self.visual_y) * 10 * dt
            if abs(self.visual_y - self.target_y) < 0.01:
                self.visual_y = self.target_y
                self.falling = False

        # Sparkle animation
        self.sparkle_timer += dt
        self.rotation += dt * 30

    def set_target_position(self, y: int):
        self.target_y = float(y)
        self.grid_y = y
        if abs(self.visual_y - self.target_y) > 0.1:
            self.falling = True

    def render(self, screen: pygame.Surface, offset_x: float, offset_y: float, selected: bool = False):
        cell_x = offset_x + self.grid_x * CELL_SIZE
        cell_y = offset_y + self.visual_y * CELL_SIZE
        center_x = cell_x + CELL_SIZE // 2
        center_y = cell_y + CELL_SIZE // 2

        # Draw selection highlight
        if selected:
            pygame.draw.rect(
                screen, SELECTED_COLOR,
                (cell_x - 2, cell_y - 2, CELL_SIZE + 4, CELL_SIZE + 4),
                3
            )

        # Draw gem based on type
        color = COLORS[self.gem_type]

        if self.gem_type == GemType.BOMB:
            # Draw bomb as octagon
            radius = int((CELL_SIZE // 2 - 5) * self.scale)
            points = []
            for i in range(8):
                angle = math.radians(i * 45 + self.rotation)
                px = center_x + radius * math.cos(angle)
                py = center_y + radius * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, color, points)
            # Draw inner circle
            pygame.draw.circle(screen, (200, 200, 200), (int(center_x), int(center_y)), radius // 2)

        elif self.gem_type == GemType.LIGHTNING:
            # Draw lightning as star
            radius = int((CELL_SIZE // 2 - 5) * self.scale)
            points = []
            for i in range(10):
                angle = math.radians(i * 36 + self.rotation)
                r = radius if i % 2 == 0 else radius // 2
                px = center_x + r * math.cos(angle)
                py = center_y + r * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, color, points)

        else:
            # Draw regular gem as hexagon with gradient effect
            radius = int((CELL_SIZE // 2 - 5) * self.scale)
            points = []
            for i in range(6):
                angle = math.radians(i * 60 + self.rotation)
                px = center_x + radius * math.cos(angle)
                py = center_y + radius * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(screen, color, points)

            # Inner highlight for sparkle effect
            sparkle_intensity = (math.sin(self.sparkle_timer * 3) + 1) / 2
            highlight_color = tuple(min(255, int(c + (255 - c) * sparkle_intensity * 0.3)) for c in color)
            inner_radius = int(radius * 0.5)
            inner_points = []
            for i in range(6):
                angle = math.radians(i * 60 + self.rotation)
                px = center_x + inner_radius * math.cos(angle)
                py = center_y + inner_radius * math.sin(angle)
                inner_points.append((px, py))
            pygame.draw.polygon(screen, highlight_color, inner_points)


class GemMatcherGame:
    """Main game class for Gem Matcher Deluxe"""

    def __init__(self):
        # Game state
        self.grid: List[List[int]] = []
        self.gems: List[List[Optional[Gem]]] = []
        self.score = 0
        self.level = 1
        self.moves = 30
        self.target_score = 1000
        self.combo_count = 0

        # Input state
        self.selected_gem: Optional[Tuple[int, int]] = None
        self.mouse_grid_pos: Optional[Tuple[int, int]] = None

        # Animation state
        self.particles: List[Particle] = []
        self.clearing_matches = False
        self.clear_timer = 0.0
        self.match_positions: Set[Tuple[int, int]] = set()
        self.applying_gravity = False
        self.gravity_timer = 0.0
        self.checking_new_matches = False

        # Game logic
        self.match_detector = MatchDetector(GRID_SIZE, GRID_SIZE)
        self.cascade_manager = CascadeManager(GRID_SIZE, GRID_SIZE)
        self.special_gem_handler = SpecialGemHandler()

        # Initialize grid
        self._initialize_grid()

        # UI state
        self.game_over = False
        self.win = False

    def _initialize_grid(self):
        """Initialize the gem grid ensuring no initial matches"""
        self.grid = [[GemType.EMPTY.value for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.gems = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

        # Fill grid with random gems, ensuring no matches
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                # Try random gems until we find one that doesn't match
                attempts = 0
                while attempts < 100:
                    gem_type = random.choice([
                        GemType.RED, GemType.BLUE, GemType.GREEN,
                        GemType.YELLOW, GemType.PURPLE, GemType.ORANGE
                    ])
                    self.grid[y][x] = gem_type.value

                    # Check if this creates a match
                    h_count, v_count = self.match_detector.get_match_size(self.grid, x, y)
                    if h_count < 3 and v_count < 3:
                        break
                    attempts += 1

                # Create gem object
                self.gems[y][x] = Gem(x, y, gem_type)

    def _get_random_gem_type(self) -> int:
        """Get a random basic gem type"""
        return random.choice([
            GemType.RED.value, GemType.BLUE.value, GemType.GREEN.value,
            GemType.YELLOW.value, GemType.PURPLE.value, GemType.ORANGE.value
        ])

    def _swap_gems(self, x1: int, y1: int, x2: int, y2: int):
        """Swap two gems in the grid"""
        # Swap in grid
        self.grid[y1][x1], self.grid[y2][x2] = self.grid[y2][x2], self.grid[y1][x1]

        # Swap gem objects
        self.gems[y1][x1], self.gems[y2][x2] = self.gems[y2][x2], self.gems[y1][x1]

        # Update gem positions
        if self.gems[y1][x1]:
            self.gems[y1][x1].grid_x = x1
            self.gems[y1][x1].grid_y = y1
            self.gems[y1][x1].visual_y = y1
        if self.gems[y2][x2]:
            self.gems[y2][x2].grid_x = x2
            self.gems[y2][x2].grid_y = y2
            self.gems[y2][x2].visual_y = y2

    def _start_clearing_matches(self, matches: Set[Tuple[int, int]]):
        """Start the match clearing animation"""
        self.clearing_matches = True
        self.clear_timer = 0.3  # 0.3 second clear animation
        self.match_positions = matches

        # Create particles for cleared gems
        for x, y in matches:
            if self.gems[y][x]:
                color = COLORS[self.gems[y][x].gem_type]
                center_x = x * CELL_SIZE + CELL_SIZE // 2
                center_y = y * CELL_SIZE + CELL_SIZE // 2
                for _ in range(10):
                    self.particles.append(Particle(center_x, center_y, color))

    def _finish_clearing_matches(self):
        """Finish clearing matches and update score"""
        match_count = len(self.match_positions)
        if match_count == 0:
            return

        # Calculate score based on match size and combo
        base_score = MATCH_3_SCORE
        if match_count == 4:
            base_score = MATCH_4_SCORE
        elif match_count >= 5:
            base_score = MATCH_5_SCORE

        score_gained = int(base_score * (1 + (self.combo_count * 0.5)))
        self.score += score_gained
        self.combo_count += 1

        # Check for special gems
        for x, y in self.match_positions:
            special_type = self.special_gem_handler.should_create_special_gem(
                self.match_positions, x, y
            )
            if special_type is not None:
                # Keep one gem as special
                gem_enum = GemType(special_type)
                self.grid[y][x] = special_type
                self.gems[y][x] = Gem(x, y, gem_enum)
                self.match_positions.remove((x, y))
                break

        # Clear matched gems
        for x, y in self.match_positions:
            self.grid[y][x] = GemType.EMPTY.value
            self.gems[y][x] = None

        self.clearing_matches = False
        self.match_positions.clear()
        self.applying_gravity = True
        self.gravity_timer = 0.0

    def _apply_gravity(self):
        """Apply gravity to make gems fall"""
        moved = False

        # Process each column from bottom to top
        for x in range(GRID_SIZE):
            write_y = GRID_SIZE - 1
            for read_y in range(GRID_SIZE - 1, -1, -1):
                if self.grid[read_y][x] != GemType.EMPTY.value:
                    if write_y != read_y:
                        # Move gem down
                        self.grid[write_y][x] = self.grid[read_y][x]
                        self.gems[write_y][x] = self.gems[read_y][x]
                        if self.gems[write_y][x]:
                            self.gems[write_y][x].set_target_position(write_y)

                        self.grid[read_y][x] = GemType.EMPTY.value
                        self.gems[read_y][x] = None
                        moved = True
                    write_y -= 1

        # Fill empty spaces with new gems
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                if self.grid[y][x] == GemType.EMPTY.value:
                    gem_type_value = self._get_random_gem_type()
                    gem_type = GemType(gem_type_value)
                    self.grid[y][x] = gem_type_value
                    gem = Gem(x, -1, gem_type)
                    gem.set_target_position(y)
                    self.gems[y][x] = gem
                    moved = True

        if moved:
            self.gravity_timer = 0.5  # Wait for gems to settle
        else:
            self.applying_gravity = False
            self.checking_new_matches = True

    def update(self, dt: float, keys: dict, mouse_pos: Optional[Tuple[int, int]]):
        """Update game state"""
        if self.game_over or self.win:
            return

        # Update particles
        self.particles = [p for p in self.particles if p.is_alive()]
        for particle in self.particles:
            particle.update(dt)

        # Update gems
        for row in self.gems:
            for gem in row:
                if gem:
                    gem.update(dt)

        # Handle clearing matches
        if self.clearing_matches:
            self.clear_timer -= dt
            if self.clear_timer <= 0:
                self._finish_clearing_matches()
            return

        # Handle gravity
        if self.applying_gravity:
            self.gravity_timer -= dt
            if self.gravity_timer <= 0:
                self._apply_gravity()
            return

        # Check for new matches after cascade
        if self.checking_new_matches:
            matches = self.match_detector.find_matches(self.grid)
            if matches:
                self._start_clearing_matches(matches)
            else:
                self.combo_count = 0  # Reset combo when no more matches
                self.checking_new_matches = False
            return

        # Handle mouse input
        if mouse_pos:
            screen_width, screen_height = 1280, 720
            grid_width = GRID_SIZE * CELL_SIZE
            grid_height = GRID_SIZE * CELL_SIZE
            offset_x = (screen_width - grid_width) // 2
            offset_y = (screen_height - grid_height) // 2 - 20

            mx, my = mouse_pos
            grid_x = (mx - offset_x) // CELL_SIZE
            grid_y = (my - offset_y) // CELL_SIZE

            if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
                self.mouse_grid_pos = (grid_x, grid_y)
            else:
                self.mouse_grid_pos = None

        # Check win/lose conditions
        if self.score >= self.target_score:
            self.win = True
        elif self.moves <= 0:
            # Check if any moves are possible
            possible_moves = self.match_detector.find_possible_moves(self.grid)
            if not possible_moves:
                self.game_over = True

    def handle_click(self, mouse_pos: Tuple[int, int]):
        """Handle mouse click for gem selection and swapping"""
        if self.clearing_matches or self.applying_gravity or self.checking_new_matches:
            return

        if not self.mouse_grid_pos:
            return

        grid_x, grid_y = self.mouse_grid_pos

        if self.selected_gem is None:
            # Select first gem
            self.selected_gem = (grid_x, grid_y)
        else:
            # Try to swap with selected gem
            sx, sy = self.selected_gem

            # Check if gems are adjacent
            if abs(grid_x - sx) + abs(grid_y - sy) == 1:
                # Check if swap is valid
                if self.match_detector.is_valid_swap(self.grid, sx, sy, grid_x, grid_y):
                    # Perform swap
                    self._swap_gems(sx, sy, grid_x, grid_y)
                    self.moves -= 1

                    # Check for matches
                    matches = self.match_detector.find_matches(self.grid)
                    if matches:
                        self._start_clearing_matches(matches)
                else:
                    # Invalid swap, swap back after animation
                    self._swap_gems(sx, sy, grid_x, grid_y)

            self.selected_gem = None

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen_width, screen_height = screen.get_size()
        screen.fill(BG_COLOR)

        # Calculate grid position (centered)
        grid_width = GRID_SIZE * CELL_SIZE
        grid_height = GRID_SIZE * CELL_SIZE
        offset_x = (screen_width - grid_width) // 2
        offset_y = (screen_height - grid_height) // 2 - 20

        # Draw grid background
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                cell_x = offset_x + x * CELL_SIZE
                cell_y = offset_y + y * CELL_SIZE
                pygame.draw.rect(screen, GRID_COLOR, (cell_x, cell_y, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(screen, (60, 60, 80), (cell_x, cell_y, CELL_SIZE, CELL_SIZE), 1)

        # Highlight hovered gem
        if self.mouse_grid_pos:
            hx, hy = self.mouse_grid_pos
            cell_x = offset_x + hx * CELL_SIZE
            cell_y = offset_y + hy * CELL_SIZE
            pygame.draw.rect(screen, HIGHLIGHT_COLOR, (cell_x, cell_y, CELL_SIZE, CELL_SIZE), 2)

        # Draw gems
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                gem = self.gems[y][x]
                if gem:
                    selected = self.selected_gem == (x, y)
                    gem.render(screen, offset_x, offset_y, selected)

        # Draw particles
        for particle in self.particles:
            particle.render(screen, offset_x, offset_y)

        # Draw UI
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score} / {self.target_score}", True, TEXT_COLOR)
        moves_text = font.render(f"Moves: {self.moves}", True, TEXT_COLOR)
        level_text = font.render(f"Level: {self.level}", True, TEXT_COLOR)

        screen.blit(score_text, (20, 20))
        screen.blit(moves_text, (20, 60))
        screen.blit(level_text, (screen_width - 150, 20))

        if self.combo_count > 1:
            combo_text = font.render(f"Combo x{self.combo_count}!", True, (255, 255, 100))
            screen.blit(combo_text, (screen_width // 2 - 100, 20))

        # Draw game over / win message
        if self.game_over:
            font_large = pygame.font.Font(None, 72)
            game_over_text = font_large.render("GAME OVER", True, (255, 100, 100))
            text_rect = game_over_text.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(game_over_text, text_rect)
        elif self.win:
            font_large = pygame.font.Font(None, 72)
            win_text = font_large.render("LEVEL COMPLETE!", True, (100, 255, 100))
            text_rect = win_text.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(win_text, text_rect)


# Game loop functions for API integration
def create_game():
    """Create a new game instance"""
    return GemMatcherGame()


def update_game(game: GemMatcherGame, dt: float, keys: dict, mouse_pos: Optional[Tuple[int, int]]):
    """Update game state"""
    game.update(dt, keys, mouse_pos)


def render_game(game: GemMatcherGame, screen: pygame.Surface):
    """Render game"""
    game.render(screen)


def handle_click_event(game: GemMatcherGame, mouse_pos: Tuple[int, int]):
    """Handle mouse click"""
    game.handle_click(mouse_pos)
