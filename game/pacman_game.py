"""
Pac-Man Game Implementation
Created by Claude Code acting as Data Bot + Rendering Bot + Mechanics Bot
"""

import pygame
import random
from typing import List, Tuple, Dict, Optional
from enum import Enum
from collections import deque

# Grid configuration
GRID_SIZE = 20  # Size of each grid cell in pixels
MAZE_WIDTH = 28  # Classic Pac-Man maze is 28x31
MAZE_HEIGHT = 31

# Colors
BLACK = (0, 0, 0)
BLUE = (33, 33, 222)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
PINK = (255, 184, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 184, 82)

# Classic Pac-Man maze layout (1 = wall, 0 = path, 2 = pellet, 3 = power pellet)
MAZE_LAYOUT = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,3,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,3,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
    [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
    [1,1,1,1,1,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,0,0,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,0,0,0,0,0,0,1,0,1,1,2,1,1,1,1,1,1],
    [0,0,0,0,0,0,2,0,0,0,1,0,0,0,0,0,0,1,0,0,0,2,0,0,0,0,0,0],
    [1,1,1,1,1,1,2,1,1,0,1,0,0,0,0,0,0,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,3,2,2,1,1,2,2,2,2,2,2,2,0,0,2,2,2,2,2,2,2,1,1,2,2,3,1],
    [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
    [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
    [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
    [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GhostMode(Enum):
    CHASE = 1
    SCATTER = 2
    FRIGHTENED = 3


class PacMan:
    """Pac-Man character"""
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.mouth_open = 0.0
        self.mouth_speed = 8.0

    def update(self, dt: float):
        """Update Pac-Man animation"""
        self.mouth_open += self.mouth_speed * dt
        if self.mouth_open > 1.0 or self.mouth_open < 0.0:
            self.mouth_speed = -self.mouth_speed
            self.mouth_open = max(0.0, min(1.0, self.mouth_open))


class Ghost:
    """Ghost character with sector-based AI"""
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], name: str, sector: int, patrol_target: Tuple[int, int]):
        self.x = x
        self.y = y
        self.home_x = x  # Home base position
        self.home_y = y
        self.color = color
        self.name = name
        self.direction = Direction.UP
        self.mode = GhostMode.SCATTER
        self.frightened_timer = 0.0
        self.sector = sector  # Assigned patrol sector (0-3: TL, TR, BL, BR)
        self.patrol_target = patrol_target  # Target position in sector to patrol to
        self.is_aware = False  # Whether ghost is aware of Pac-Man
        self.path: List[Tuple[int, int]] = []  # Current pathfinding path
        self.path_index = 0
        self.reached_sector = False  # Whether ghost has reached their sector yet

    def update(self, dt: float, pacman: PacMan, maze: List[List[int]]):
        """Update ghost AI"""
        if self.frightened_timer > 0:
            self.frightened_timer -= dt
            self.mode = GhostMode.FRIGHTENED
            self.is_aware = False  # Not tracking when frightened
        else:
            self.mode = GhostMode.CHASE

    def make_frightened(self):
        """Make ghost frightened from power pellet"""
        self.frightened_timer = 10.0
        self.mode = GhostMode.FRIGHTENED
        self.is_aware = False
        self.path = []


class PacManGame:
    """Main Pac-Man game controller"""

    def __init__(self):
        self.maze = [row[:] for row in MAZE_LAYOUT]  # Copy maze
        self.pacman = PacMan(14, 23)  # Start position
        # All ghosts spawn at home base (ghost house) and patrol to their sectors
        # Assign ghosts to sectors: 0=Top-Left, 1=Top-Right, 2=Bottom-Left, 3=Bottom-Right
        self.ghosts = [
            Ghost(12, 14, RED, "Blinky", sector=0, patrol_target=(7, 7)),      # Top-Left sector
            Ghost(14, 14, PINK, "Pinky", sector=1, patrol_target=(20, 7)),     # Top-Right sector
            Ghost(15, 14, CYAN, "Inky", sector=2, patrol_target=(7, 23)),      # Bottom-Left sector
            Ghost(16, 14, ORANGE, "Clyde", sector=3, patrol_target=(20, 23))   # Bottom-Right sector
        ]
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.win = False
        self.pellets_remaining = self.count_pellets()
        self.respawn_timer = 0.0  # Invincibility after respawn
        self.respawn_duration = 2.0  # 2 seconds of invincibility

    def count_pellets(self) -> int:
        """Count total pellets in maze"""
        count = 0
        for row in self.maze:
            for cell in row:
                if cell == 2 or cell == 3:
                    count += 1
        return count

    def get_sector(self, x: int, y: int) -> int:
        """
        Get which sector a position is in.
        Returns 0-3: 0=Top-Left, 1=Top-Right, 2=Bottom-Left, 3=Bottom-Right
        """
        mid_x = MAZE_WIDTH // 2
        mid_y = MAZE_HEIGHT // 2

        if x < mid_x and y < mid_y:
            return 0  # Top-Left
        elif x >= mid_x and y < mid_y:
            return 1  # Top-Right
        elif x < mid_x and y >= mid_y:
            return 2  # Bottom-Left
        else:
            return 3  # Bottom-Right

    def has_line_of_sight(self, x1: int, y1: int, x2: int, y2: int) -> bool:
        """
        Check if there's a clear line of sight between two points (no walls in between).
        Uses Bresenham's line algorithm.
        """
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        x, y = x1, y1

        while True:
            # Check if current position is a wall
            if 0 <= x < MAZE_WIDTH and 0 <= y < MAZE_HEIGHT:
                if self.maze[y][x] == 1:
                    return False
            else:
                return False

            # Reached destination
            if x == x2 and y == y2:
                return True

            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def bfs_pathfind(self, start: Tuple[int, int], goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Find shortest path through maze using BFS.
        Returns list of (x, y) positions from start to goal.
        """
        if start == goal:
            return [start]

        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            (x, y), path = queue.popleft()

            # Try all four directions
            for direction in Direction:
                nx = x + direction.value[0]
                ny = y + direction.value[1]

                # Check bounds and walls
                if (0 <= nx < MAZE_WIDTH and 0 <= ny < MAZE_HEIGHT and
                    self.maze[ny][nx] != 1 and (nx, ny) not in visited):

                    new_path = path + [(nx, ny)]

                    if (nx, ny) == goal:
                        return new_path

                    queue.append(((nx, ny), new_path))
                    visited.add((nx, ny))

        # No path found, return empty list
        return []

    def move_pacman(self, direction: Direction):
        """Move Pac-Man in a direction if possible"""
        new_x = self.pacman.x + direction.value[0]
        new_y = self.pacman.y + direction.value[1]

        # Check bounds and walls
        if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
            self.maze[new_y][new_x] != 1):
            self.pacman.x = new_x
            self.pacman.y = new_y
            self.pacman.direction = direction

            # Eat pellet
            cell = self.maze[new_y][new_x]
            if cell == 2:  # Regular pellet
                self.maze[new_y][new_x] = 0
                self.score += 10
                self.pellets_remaining -= 1
            elif cell == 3:  # Power pellet
                self.maze[new_y][new_x] = 0
                self.score += 50
                self.pellets_remaining -= 1
                # Make all ghosts frightened
                for ghost in self.ghosts:
                    ghost.make_frightened()

            # Check win condition
            if self.pellets_remaining == 0:
                self.win = True

    def move_ghosts(self):
        """
        Move all ghosts using sector-based AI with pathfinding.
        Ghosts first move from home base to their patrol sector,
        then patrol their sector, become aware if Pac-Man enters OR is in line of sight,
        then pathfind through corridors to reach Pac-Man.
        """
        for ghost in self.ghosts:
            if ghost.mode == GhostMode.FRIGHTENED:
                # Move randomly when frightened
                possible_dirs = []
                for direction in Direction:
                    new_x = ghost.x + direction.value[0]
                    new_y = ghost.y + direction.value[1]
                    if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                        self.maze[new_y][new_x] != 1):
                        possible_dirs.append(direction)
                if possible_dirs:
                    ghost.direction = random.choice(possible_dirs)
                    new_x = ghost.x + ghost.direction.value[0]
                    new_y = ghost.y + ghost.direction.value[1]
                    if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                        self.maze[new_y][new_x] != 1):
                        ghost.x = new_x
                        ghost.y = new_y
            elif not ghost.reached_sector:
                # First priority: Move from home base to patrol sector
                if (ghost.x, ghost.y) == ghost.patrol_target:
                    ghost.reached_sector = True
                else:
                    # Pathfind to patrol target
                    if not ghost.path or ghost.path_index >= len(ghost.path):
                        ghost.path = self.bfs_pathfind(
                            (ghost.x, ghost.y),
                            ghost.patrol_target
                        )
                        ghost.path_index = 0

                    # Follow the path
                    if ghost.path and ghost.path_index < len(ghost.path):
                        if ghost.path_index == 0 and len(ghost.path) > 1:
                            ghost.path_index = 1

                        target = ghost.path[ghost.path_index]
                        if (ghost.x, ghost.y) == target:
                            ghost.path_index += 1
                            if ghost.path_index < len(ghost.path):
                                target = ghost.path[ghost.path_index]

                        # Move towards target
                        dx = target[0] - ghost.x
                        dy = target[1] - ghost.y

                        if dx != 0:
                            direction = Direction.RIGHT if dx > 0 else Direction.LEFT
                            new_x = ghost.x + direction.value[0]
                            new_y = ghost.y + direction.value[1]
                            if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                                self.maze[new_y][new_x] != 1):
                                ghost.x = new_x
                                ghost.y = new_y
                                ghost.direction = direction
                        elif dy != 0:
                            direction = Direction.DOWN if dy > 0 else Direction.UP
                            new_x = ghost.x + direction.value[0]
                            new_y = ghost.y + direction.value[1]
                            if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                                self.maze[new_y][new_x] != 1):
                                ghost.x = new_x
                                ghost.y = new_y
                                ghost.direction = direction
            else:
                # Check awareness conditions
                pacman_sector = self.get_sector(self.pacman.x, self.pacman.y)
                in_my_sector = (pacman_sector == ghost.sector)
                has_los = self.has_line_of_sight(ghost.x, ghost.y, self.pacman.x, self.pacman.y)

                # Become aware if Pac-Man is in sector OR we have line of sight
                if in_my_sector or has_los:
                    ghost.is_aware = True
                else:
                    # Lose awareness if Pac-Man leaves sector and no LOS
                    ghost.is_aware = False

                if ghost.is_aware:
                    # Chase Pac-Man using pathfinding
                    # Only recalculate path if we don't have one or reached the end
                    if not ghost.path or ghost.path_index >= len(ghost.path):
                        ghost.path = self.bfs_pathfind(
                            (ghost.x, ghost.y),
                            (self.pacman.x, self.pacman.y)
                        )
                        ghost.path_index = 0

                    # Follow the path
                    if ghost.path and ghost.path_index < len(ghost.path):
                        # Skip current position if it's the first in path
                        if ghost.path_index == 0 and len(ghost.path) > 1:
                            ghost.path_index = 1

                        target = ghost.path[ghost.path_index]
                        if (ghost.x, ghost.y) == target:
                            # Reached this waypoint, move to next
                            ghost.path_index += 1
                            if ghost.path_index < len(ghost.path):
                                target = ghost.path[ghost.path_index]

                        # Move towards target
                        dx = target[0] - ghost.x
                        dy = target[1] - ghost.y

                        if dx != 0:
                            direction = Direction.RIGHT if dx > 0 else Direction.LEFT
                            new_x = ghost.x + direction.value[0]
                            new_y = ghost.y + direction.value[1]
                            if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                                self.maze[new_y][new_x] != 1):
                                ghost.x = new_x
                                ghost.y = new_y
                                ghost.direction = direction
                        elif dy != 0:
                            direction = Direction.DOWN if dy > 0 else Direction.UP
                            new_x = ghost.x + direction.value[0]
                            new_y = ghost.y + direction.value[1]
                            if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                                self.maze[new_y][new_x] != 1):
                                ghost.x = new_x
                                ghost.y = new_y
                                ghost.direction = direction
                else:
                    # Patrol sector - move randomly within area
                    possible_dirs = []
                    for direction in Direction:
                        new_x = ghost.x + direction.value[0]
                        new_y = ghost.y + direction.value[1]
                        if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                            self.maze[new_y][new_x] != 1):
                            possible_dirs.append(direction)

                    if possible_dirs:
                        # Bias towards staying in sector
                        ghost.direction = random.choice(possible_dirs)
                        new_x = ghost.x + ghost.direction.value[0]
                        new_y = ghost.y + ghost.direction.value[1]
                        if (0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT and
                            self.maze[new_y][new_x] != 1):
                            ghost.x = new_x
                            ghost.y = new_y

    def check_collisions(self):
        """Check for Pac-Man/Ghost collisions"""
        # Only check collisions if not invincible
        if self.respawn_timer > 0:
            return

        for ghost in self.ghosts:
            if ghost.x == self.pacman.x and ghost.y == self.pacman.y:
                if ghost.mode == GhostMode.FRIGHTENED:
                    # Eat ghost
                    self.score += 200
                    # Return ghost to home base
                    ghost.x = ghost.home_x
                    ghost.y = ghost.home_y
                    ghost.frightened_timer = 0
                    ghost.is_aware = False
                    ghost.path = []
                    ghost.reached_sector = False  # Need to go back to sector
                else:
                    # Die - only decrease life once and start respawn timer
                    self.lives -= 1
                    self.respawn_timer = self.respawn_duration  # Start invincibility
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        # Reset positions
                        self.pacman.x, self.pacman.y = 14, 23
                        # Reset ghosts to home base
                        for g in self.ghosts:
                            g.x = g.home_x
                            g.y = g.home_y
                            g.is_aware = False
                            g.path = []
                            g.reached_sector = False  # Need to go back to sector
                    return  # Exit immediately to prevent multiple deaths

    def update(self, dt: float):
        """Update game state"""
        if not self.game_over and not self.win:
            # Update respawn timer
            if self.respawn_timer > 0:
                self.respawn_timer -= dt
                if self.respawn_timer < 0:
                    self.respawn_timer = 0

            self.pacman.update(dt)
            for ghost in self.ghosts:
                ghost.update(dt, self.pacman, self.maze)

    def render(self, screen: pygame.Surface):
        """Render the game with dynamic scaling"""
        screen_width, screen_height = screen.get_size()

        # Calculate scaling to fit the screen while maintaining aspect ratio
        maze_pixel_width = MAZE_WIDTH * GRID_SIZE
        maze_pixel_height = MAZE_HEIGHT * GRID_SIZE

        # Reserve space for UI at the bottom
        ui_height = 40
        available_height = screen_height - ui_height

        # Calculate scale factors for both dimensions
        scale_x = screen_width / maze_pixel_width
        scale_y = available_height / maze_pixel_height

        # Use the smaller scale to maintain aspect ratio
        scale = min(scale_x, scale_y)

        # Calculate offset to center the maze
        scaled_maze_width = maze_pixel_width * scale
        scaled_maze_height = maze_pixel_height * scale
        offset_x = (screen_width - scaled_maze_width) / 2
        offset_y = (available_height - scaled_maze_height) / 2

        scaled_grid = GRID_SIZE * scale

        screen.fill(BLACK)

        # Draw maze
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                px = offset_x + x * scaled_grid
                py = offset_y + y * scaled_grid

                if cell == 1:  # Wall
                    pygame.draw.rect(screen, BLUE, (px, py, scaled_grid, scaled_grid))
                elif cell == 2:  # Pellet
                    pygame.draw.circle(screen, WHITE, (int(px + scaled_grid//2), int(py + scaled_grid//2)), max(2, int(2 * scale)))
                elif cell == 3:  # Power pellet
                    pygame.draw.circle(screen, WHITE, (int(px + scaled_grid//2), int(py + scaled_grid//2)), max(4, int(5 * scale)))

        # Draw ghosts
        for ghost in self.ghosts:
            px = offset_x + ghost.x * scaled_grid
            py = offset_y + ghost.y * scaled_grid
            color = BLUE if ghost.mode == GhostMode.FRIGHTENED else ghost.color
            radius = int(scaled_grid//2 - 2 * scale)
            pygame.draw.circle(screen, color, (int(px + scaled_grid//2), int(py + scaled_grid//2)), radius)
            # Draw eyes
            eye_color = WHITE
            eye_radius = max(2, int(3 * scale))
            pygame.draw.circle(screen, eye_color, (int(px + 6*scale), int(py + 6*scale)), eye_radius)
            pygame.draw.circle(screen, eye_color, (int(px + 14*scale), int(py + 6*scale)), eye_radius)

        # Draw Pac-Man with animated mouth
        px = offset_x + self.pacman.x * scaled_grid
        py = offset_y + self.pacman.y * scaled_grid
        center_x = int(px + scaled_grid//2)
        center_y = int(py + scaled_grid//2)
        radius = int(scaled_grid//2 - 2 * scale)

        # Calculate mouth angle
        mouth_angle = int(45 * self.pacman.mouth_open)

        # Determine start angle based on direction
        if self.pacman.direction == Direction.RIGHT:
            start_angle = mouth_angle
            end_angle = 360 - mouth_angle
        elif self.pacman.direction == Direction.LEFT:
            start_angle = 180 - mouth_angle
            end_angle = 180 + mouth_angle
        elif self.pacman.direction == Direction.UP:
            start_angle = 90 - mouth_angle
            end_angle = 90 + mouth_angle
        else:  # DOWN
            start_angle = 270 - mouth_angle
            end_angle = 270 + mouth_angle

        # Draw Pac-Man as a polygon with mouth
        if mouth_angle > 5:
            # Calculate points for Pac-Man with mouth
            import math
            points = [(center_x, center_y)]

            # Add arc points
            num_points = 20
            for i in range(num_points + 1):
                angle_deg = start_angle + (end_angle - start_angle) * i / num_points
                angle_rad = math.radians(angle_deg)
                point_x = center_x + radius * math.cos(angle_rad)
                point_y = center_y - radius * math.sin(angle_rad)
                points.append((point_x, point_y))

            points.append((center_x, center_y))
            pygame.draw.polygon(screen, YELLOW, points)
        else:
            # Draw full circle when mouth is closed
            pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)

        # Draw UI at the bottom
        ui_y = screen_height - ui_height + 10
        font_size = max(18, int(24 * min(scale, 1.5)))
        font = pygame.font.Font(None, font_size)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        lives_text = font.render(f"Lives: {self.lives}", True, WHITE)
        screen.blit(score_text, (10, ui_y))
        screen.blit(lives_text, (200, ui_y))

        if self.game_over:
            font_large = pygame.font.Font(None, max(32, int(48 * scale)))
            game_over_text = font_large.render("GAME OVER - Press R to Restart", True, RED)
            text_rect = game_over_text.get_rect(center=(screen_width//2, screen_height//2))
            screen.blit(game_over_text, text_rect)
        elif self.win:
            font_large = pygame.font.Font(None, max(32, int(48 * scale)))
            win_text = font_large.render("YOU WIN! - Press R to Restart", True, YELLOW)
            text_rect = win_text.get_rect(center=(screen_width//2, screen_height//2))
            screen.blit(win_text, text_rect)
