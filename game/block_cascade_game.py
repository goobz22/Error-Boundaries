"""
Block Cascade - Tetris-style falling blocks puzzle game

Classic puzzle gameplay with colorful tetrominoes, line clearing,
rotation mechanics, increasing speed, and score tracking.

Created by Claude Code
"""

import pygame
import random
from typing import List, Tuple, Optional, Dict
from game.utils.tetromino import (
    Tetromino, TetrominoType, TETROMINO_COLORS, get_wall_kick_offsets
)
from game.utils.line_clear import (
    check_complete_lines, clear_lines, calculate_score,
    get_drop_distance
)

# Grid configuration
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 30

# Colors - Classic Tetris theme
BG_COLOR = (20, 20, 40)
GRID_COLOR = (40, 40, 60)
BORDER_COLOR = (100, 100, 140)
TEXT_COLOR = (255, 255, 255)
GHOST_ALPHA = 100  # Transparency for ghost piece

# Game settings
INITIAL_FALL_SPEED = 1.0  # Seconds per grid cell
MIN_FALL_SPEED = 0.1
SPEED_INCREASE_PER_LEVEL = 0.05
LINES_PER_LEVEL = 10
LOCK_DELAY = 0.5  # Seconds before piece locks when it can't fall
MOVE_DELAY = 0.15  # Delay between moves when holding key
DAS_DELAY = 0.3  # Delayed Auto Shift - initial delay before repeat


class BlockCascadeGame:
    """Main Block Cascade game controller"""

    def __init__(self):
        # Grid state - each cell is None or (R, G, B) color tuple
        self.grid: List[List[Optional[Tuple[int, int, int]]]] = [
            [None] * GRID_WIDTH for _ in range(GRID_HEIGHT)
        ]

        # Current falling piece
        self.current_piece: Optional[Tetromino] = None
        self.next_piece: Optional[Tetromino] = None

        # Game state
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.game_over = False
        self.paused = False

        # Timing
        self.fall_timer = 0.0
        self.lock_timer = 0.0
        self.is_locking = False

        # Input handling
        self.move_timer = 0.0
        self.das_timer = 0.0
        self.last_move_dir = None

        # Initialize game
        self._spawn_next_piece()
        self._spawn_next_piece()

    def _get_fall_speed(self) -> float:
        """Calculate fall speed based on level"""
        speed = INITIAL_FALL_SPEED - (self.level - 1) * SPEED_INCREASE_PER_LEVEL
        return max(MIN_FALL_SPEED, speed)

    def _spawn_next_piece(self):
        """Spawn the next piece"""
        self.current_piece = self.next_piece

        # Create next piece
        piece_type = random.choice(list(TetrominoType))
        spawn_x = GRID_WIDTH // 2 - 2
        spawn_y = 0
        self.next_piece = Tetromino(piece_type, spawn_x, spawn_y)

        # Reset lock state
        self.is_locking = False
        self.lock_timer = 0.0

        # Check game over
        if self.current_piece and self._check_collision(self.current_piece):
            self.game_over = True

    def _check_collision(self, piece: Tetromino,
                        blocks: Optional[List[Tuple[int, int]]] = None) -> bool:
        """
        Check if a piece collides with grid or boundaries.

        Args:
            piece: Tetromino to check
            blocks: Optional specific block positions to check (for rotation testing)

        Returns:
            True if collision detected
        """
        check_blocks = blocks if blocks is not None else piece.blocks

        for x, y in check_blocks:
            # Check boundaries
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT:
                return True

            # Check grid collision (but allow pieces above grid)
            if y >= 0 and self.grid[y][x] is not None:
                return True

        return False

    def _lock_piece(self):
        """Lock the current piece into the grid"""
        if not self.current_piece:
            return

        # Place blocks in grid
        for x, y in self.current_piece.blocks:
            if 0 <= y < GRID_HEIGHT:
                self.grid[y][x] = self.current_piece.color

        # Check for line clears
        complete_lines = check_complete_lines(self.grid, GRID_WIDTH, GRID_HEIGHT)
        if complete_lines:
            num_cleared = clear_lines(self.grid, complete_lines, GRID_WIDTH)
            self.lines_cleared += num_cleared

            # Add score
            self.score += calculate_score(num_cleared, self.level)

            # Level up
            new_level = (self.lines_cleared // LINES_PER_LEVEL) + 1
            if new_level > self.level:
                self.level = new_level

        # Spawn next piece
        self._spawn_next_piece()

    def _try_rotation(self, direction: int):
        """
        Try to rotate the current piece with wall kicks.

        Args:
            direction: 1 for clockwise, -1 for counter-clockwise
        """
        if not self.current_piece:
            return

        from_rotation = self.current_piece.rotation
        to_rotation = (from_rotation + direction) % 4

        # Get wall kick offsets to try
        kick_offsets = get_wall_kick_offsets(
            self.current_piece.type, from_rotation, to_rotation
        )

        # Try each kick offset
        for dx, dy in kick_offsets:
            # Test the rotation at this offset
            test_piece = self.current_piece.copy()
            test_piece.rotation = to_rotation
            test_piece.x += dx
            test_piece.y += dy

            if not self._check_collision(test_piece):
                # Success - apply rotation and offset
                self.current_piece.rotation = to_rotation
                self.current_piece.x += dx
                self.current_piece.y += dy

                # Reset lock timer when rotating
                self.is_locking = False
                self.lock_timer = 0.0
                return

    def _hard_drop(self):
        """Instantly drop piece to bottom"""
        if not self.current_piece:
            return

        drop_dist = get_drop_distance(
            self.grid, self.current_piece.blocks,
            GRID_WIDTH, GRID_HEIGHT
        )

        self.current_piece.y += drop_dist
        self.score += drop_dist * 2  # Bonus points for hard drop
        self._lock_piece()

    def _move_piece(self, dx: int, dy: int) -> bool:
        """
        Try to move the current piece.

        Args:
            dx, dy: Movement offset

        Returns:
            True if move succeeded
        """
        if not self.current_piece:
            return False

        self.current_piece.x += dx
        self.current_piece.y += dy

        if self._check_collision(self.current_piece):
            # Revert move
            self.current_piece.x -= dx
            self.current_piece.y -= dy
            return False

        # Reset lock timer when moving
        if dy == 0:  # Only horizontal moves reset lock
            self.is_locking = False
            self.lock_timer = 0.0

        return True

    def update(self, dt: float, keys: Dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over:
            # Check for restart
            if keys.get(pygame.K_r):
                self.__init__()
            return

        if self.paused:
            if keys.get(pygame.K_p):
                self.paused = False
            return

        # Check pause
        if keys.get(pygame.K_p):
            self.paused = True
            return

        if not self.current_piece:
            return

        # Handle rotation
        if keys.get(pygame.K_UP) or keys.get(pygame.K_w) or keys.get(pygame.K_x):
            self._try_rotation(1)  # Clockwise
        if keys.get(pygame.K_z) or keys.get(pygame.K_LCTRL):
            self._try_rotation(-1)  # Counter-clockwise

        # Hard drop
        if keys.get(pygame.K_SPACE):
            self._hard_drop()
            return

        # Soft drop (faster fall)
        soft_drop = keys.get(pygame.K_DOWN) or keys.get(pygame.K_s)

        # Handle horizontal movement with DAS (Delayed Auto Shift)
        move_dir = 0
        if keys.get(pygame.K_LEFT) or keys.get(pygame.K_a):
            move_dir = -1
        elif keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d):
            move_dir = 1

        if move_dir != 0:
            if move_dir != self.last_move_dir:
                # New direction - move immediately and reset timers
                self._move_piece(move_dir, 0)
                self.das_timer = 0.0
                self.move_timer = 0.0
                self.last_move_dir = move_dir
            else:
                # Continuing to hold - check DAS delay
                self.das_timer += dt
                if self.das_timer >= DAS_DELAY:
                    # DAS activated - move repeatedly
                    self.move_timer += dt
                    if self.move_timer >= MOVE_DELAY:
                        self._move_piece(move_dir, 0)
                        self.move_timer = 0.0
        else:
            # No movement - reset timers
            self.last_move_dir = None
            self.das_timer = 0.0
            self.move_timer = 0.0

        # Fall logic
        fall_speed = self._get_fall_speed()
        if soft_drop:
            fall_speed = MIN_FALL_SPEED  # Fall faster when soft dropping

        self.fall_timer += dt
        if self.fall_timer >= fall_speed:
            self.fall_timer = 0.0

            # Try to move down
            if not self._move_piece(0, 1):
                # Can't move down - start lock delay
                if not self.is_locking:
                    self.is_locking = True
                    self.lock_timer = 0.0

        # Lock delay
        if self.is_locking:
            self.lock_timer += dt
            if self.lock_timer >= LOCK_DELAY:
                self._lock_piece()

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen_width, screen_height = screen.get_size()

        screen.fill(BG_COLOR)

        # Calculate play field position (centered)
        grid_pixel_width = GRID_WIDTH * CELL_SIZE
        grid_pixel_height = GRID_HEIGHT * CELL_SIZE
        grid_x = (screen_width - grid_pixel_width) // 2 - 100
        grid_y = (screen_height - grid_pixel_height) // 2

        # Draw border
        border_rect = pygame.Rect(
            grid_x - 4, grid_y - 4,
            grid_pixel_width + 8, grid_pixel_height + 8
        )
        pygame.draw.rect(screen, BORDER_COLOR, border_rect, 4)

        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                px = grid_x + x * CELL_SIZE
                py = grid_y + y * CELL_SIZE

                # Draw grid lines
                pygame.draw.rect(screen, GRID_COLOR,
                               (px, py, CELL_SIZE, CELL_SIZE), 1)

                # Draw locked blocks
                if self.grid[y][x] is not None:
                    color = self.grid[y][x]
                    pygame.draw.rect(screen, color,
                                   (px + 1, py + 1, CELL_SIZE - 2, CELL_SIZE - 2))
                    # Highlight
                    lighter = tuple(min(255, c + 40) for c in color)
                    pygame.draw.rect(screen, lighter,
                                   (px + 1, py + 1, CELL_SIZE - 2, CELL_SIZE - 2), 2)

        # Draw ghost piece (shows where piece will land)
        if self.current_piece and not self.game_over:
            drop_dist = get_drop_distance(
                self.grid, self.current_piece.blocks,
                GRID_WIDTH, GRID_HEIGHT
            )

            ghost_surface = pygame.Surface((CELL_SIZE - 2, CELL_SIZE - 2))
            ghost_surface.set_alpha(GHOST_ALPHA)
            ghost_surface.fill(self.current_piece.color)

            for bx, by in self.current_piece.blocks:
                ghost_y = by + drop_dist
                if 0 <= ghost_y < GRID_HEIGHT:
                    px = grid_x + bx * CELL_SIZE + 1
                    py = grid_y + ghost_y * CELL_SIZE + 1
                    screen.blit(ghost_surface, (px, py))

        # Draw current piece
        if self.current_piece and not self.game_over:
            for bx, by in self.current_piece.blocks:
                if by >= 0:  # Only draw visible blocks
                    px = grid_x + bx * CELL_SIZE
                    py = grid_y + by * CELL_SIZE
                    color = self.current_piece.color

                    pygame.draw.rect(screen, color,
                                   (px + 1, py + 1, CELL_SIZE - 2, CELL_SIZE - 2))
                    # Highlight
                    lighter = tuple(min(255, c + 40) for c in color)
                    pygame.draw.rect(screen, lighter,
                                   (px + 1, py + 1, CELL_SIZE - 2, CELL_SIZE - 2), 2)

        # Draw UI - Next piece preview
        next_x = grid_x + grid_pixel_width + 30
        next_y = grid_y + 20

        font = pygame.font.Font(None, 32)
        next_text = font.render("NEXT", True, TEXT_COLOR)
        screen.blit(next_text, (next_x, next_y))

        # Draw next piece
        if self.next_piece:
            preview_y = next_y + 40
            for bx, by in self.next_piece.get_blocks_at_rotation(0):
                px = next_x + bx * 20
                py = preview_y + by * 20
                color = self.next_piece.color
                pygame.draw.rect(screen, color, (px, py, 18, 18))

        # Draw score and stats
        stats_y = next_y + 140
        stats = [
            f"SCORE: {self.score}",
            f"LINES: {self.lines_cleared}",
            f"LEVEL: {self.level}",
        ]

        small_font = pygame.font.Font(None, 28)
        for i, text in enumerate(stats):
            rendered = small_font.render(text, True, TEXT_COLOR)
            screen.blit(rendered, (next_x, stats_y + i * 35))

        # Draw controls
        controls_y = screen_height - 100
        controls_font = pygame.font.Font(None, 24)
        controls = [
            "← →: Move | ↑/X: Rotate",
            "↓: Soft Drop | Space: Hard Drop",
            "P: Pause | R: Restart"
        ]
        for i, text in enumerate(controls):
            rendered = controls_font.render(text, True, TEXT_COLOR)
            screen.blit(rendered, (20, controls_y + i * 25))

        # Draw game over
        if self.game_over:
            overlay = pygame.Surface((screen_width, screen_height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            big_font = pygame.font.Font(None, 72)
            game_over_text = big_font.render("GAME OVER", True, (255, 0, 0))
            score_text = font.render(f"Final Score: {self.score}", True, TEXT_COLOR)
            restart_text = font.render("Press R to Restart", True, TEXT_COLOR)

            screen.blit(game_over_text,
                       (screen_width // 2 - 180, screen_height // 2 - 80))
            screen.blit(score_text,
                       (screen_width // 2 - 120, screen_height // 2))
            screen.blit(restart_text,
                       (screen_width // 2 - 130, screen_height // 2 + 50))

        # Draw pause overlay
        if self.paused and not self.game_over:
            overlay = pygame.Surface((screen_width, screen_height))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            big_font = pygame.font.Font(None, 72)
            paused_text = big_font.render("PAUSED", True, TEXT_COLOR)
            continue_text = font.render("Press P to Continue", True, TEXT_COLOR)

            screen.blit(paused_text,
                       (screen_width // 2 - 130, screen_height // 2 - 40))
            screen.blit(continue_text,
                       (screen_width // 2 - 140, screen_height // 2 + 20))
