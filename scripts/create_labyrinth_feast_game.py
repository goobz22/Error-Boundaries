"""
Script to create Labyrinth Feast game via HTTP API
"""

import requests
import json

print('Loading utilities from API...')

# Load utilities
pathfinding_util = requests.get('http://localhost:5556/api/utilities/pathfinding').json()
grid_util = requests.get('http://localhost:5556/api/utilities/grid').json()
collision_util = requests.get('http://localhost:5556/api/utilities/collision_aabb').json()
maze_util = requests.get('http://localhost:5556/api/utilities/maze_castle').json()
guard_ai_util = requests.get('http://localhost:5556/api/utilities/guard_ai_medieval').json()
feast_util = requests.get('http://localhost:5556/api/utilities/feast_collection').json()

print(f'[OK] Loaded pathfinding ({len(pathfinding_util["utility"]["code"])} chars)')
print(f'[OK] Loaded grid ({len(grid_util["utility"]["code"])} chars)')
print(f'[OK] Loaded collision ({len(collision_util["utility"]["code"])} chars)')
print(f'[OK] Loaded maze_castle ({len(maze_util["utility"]["code"])} chars)')
print(f'[OK] Loaded guard_ai_medieval ({len(guard_ai_util["utility"]["code"])} chars)')
print(f'[OK] Loaded feast_collection ({len(feast_util["utility"]["code"])} chars)')

# Create the game code
game_code = '''"""
Labyrinth Feast - A Medieval Castle Maze Game

Navigate through a winding castle maze, collecting feast items while avoiding guards.
Collect wine power-ups to slow down guards and make your escape!

Features:
- Medieval castle maze generation
- Intelligent guard AI with patrol and chase behaviors
- Multiple food types with different point values
- Wine power-ups that slow enemies
- Brown/gold medieval theme
"""

import pygame
import random
from typing import List, Tuple, Dict
from collections import deque
from heapq import heappush, heappop
from enum import Enum


# ============================================================================
# UTILITIES (loaded from ChromaDB)
# ============================================================================

# Direction Enum (simplified inline version)
class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


# Grid utilities
''' + grid_util['utility']['code'].replace('"""', '').replace('from .direction import Direction', '').strip() + '''


# Pathfinding utilities
''' + pathfinding_util['utility']['code'].replace('"""', '').replace('from .direction import Direction', '').strip() + '''


# Maze generation
''' + maze_util['utility']['code'].replace('"""', '').strip() + '''


# Guard AI
''' + guard_ai_util['utility']['code'].replace('"""', '').strip() + '''


# Feast collection system
''' + feast_util['utility']['code'].replace('"""', '').strip() + '''


# ============================================================================
# MAIN GAME
# ============================================================================

class LabyrinthFeastGame:
    """
    Labyrinth Feast - Medieval castle maze game with food collection and guards.
    """

    def __init__(self):
        # Window settings
        self.width = 800
        self.height = 600

        # Maze settings
        self.maze_width = 31
        self.maze_height = 23
        self.tile_size = 24

        # Generate maze
        self.maze = generate_castle_maze(self.maze_width, self.maze_height)

        # Player
        self.player_grid = (1, 1)  # Start position
        self.player_pixel = grid_to_pixel(1, 1, self.tile_size, 20, 20)
        self.player_speed = 120  # pixels per second

        # Guards
        self.guards = []
        self._spawn_guards()

        # Food collection
        self.feast = FeastCollection(self.maze)

        # Power-ups
        self.wine_active = False
        self.wine_timer = 0
        self.wine_duration = 10.0  # seconds

        # Game state
        self.game_over = False
        self.victory = False
        self.caught_by = None

        # Camera offset for centering
        self.camera_x = 0
        self.camera_y = 0

        # Font
        self.font = None
        self.small_font = None

    def _spawn_guards(self):
        """Spawn guards with patrol routes."""
        # Get random path positions for guards
        paths = [(x, y) for y in range(self.maze_height) for x in range(self.maze_width)
                 if self.maze[y][x] == 0]

        if len(paths) < 12:
            return

        # Spawn 3 guards with different personalities
        guard_configs = [
            ('lazy', (200, 150, 50)),      # Gold
            ('normal', (139, 69, 19)),     # Brown
            ('aggressive', (165, 42, 42))  # Dark red
        ]

        for i, (personality, color) in enumerate(guard_configs):
            pos = random.choice(paths)
            paths.remove(pos)

            # Create patrol route
            patrol_route = create_patrol_route(self.maze, pos, num_points=4)

            # Create guard
            guard = {
                'grid': pos,
                'pixel': grid_to_pixel(pos[0], pos[1], self.tile_size, 20, 20),
                'ai': GuardAI(i, patrol_route, personality),
                'color': color,
                'path': [],
                'path_index': 0,
                'move_timer': 0,
                'move_delay': 0.15  # Move every 0.15 seconds
            }
            self.guards.append(guard)

    def _is_walkable(self, x: int, y: int) -> bool:
        """Check if a grid position is walkable."""
        if not (0 <= x < self.maze_width and 0 <= y < self.maze_height):
            return False
        return self.maze[y][x] == 0

    def update(self, dt, keys, mouse_pos):
        """Update game state."""
        if self.game_over or self.victory:
            # Check for restart
            if keys.get(pygame.K_r):
                self.__init__()
            return

        # Update wine power-up timer
        if self.wine_active:
            self.wine_timer -= dt
            if self.wine_timer <= 0:
                self.wine_active = False

        # Update player
        self._update_player(dt, keys)

        # Update guards
        self._update_guards(dt)

        # Check collisions with guards
        for guard in self.guards:
            if guard['grid'] == self.player_grid:
                self.game_over = True
                self.caught_by = guard['ai'].personality
                return

        # Check for food collection
        result = self.feast.collect(self.player_grid[0], self.player_grid[1])
        if result['collected']:
            if result['is_powerup']:
                self.wine_active = True
                self.wine_timer = self.wine_duration

        # Check victory
        if self.feast.is_complete():
            self.victory = True

        # Update camera to follow player
        self._update_camera()

    def _update_player(self, dt, keys):
        """Update player movement."""
        # Get movement direction
        dx, dy = 0, 0

        if keys.get(pygame.K_UP) or keys.get(pygame.K_w):
            dy = -1
        elif keys.get(pygame.K_DOWN) or keys.get(pygame.K_s):
            dy = 1
        elif keys.get(pygame.K_LEFT) or keys.get(pygame.K_a):
            dx = -1
        elif keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d):
            dx = 1

        if dx != 0 or dy != 0:
            new_grid = (self.player_grid[0] + dx, self.player_grid[1] + dy)
            if self._is_walkable(new_grid[0], new_grid[1]):
                self.player_grid = new_grid
                self.player_pixel = grid_to_pixel(
                    new_grid[0], new_grid[1], self.tile_size, 20, 20
                )

    def _update_guards(self, dt):
        """Update all guards."""
        for guard in self.guards:
            # Update AI
            target = guard['ai'].update(
                dt,
                guard['grid'],
                self.player_grid,
                self.wine_active
            )

            # Update movement timer
            speed_mult = guard['ai'].get_speed_multiplier(self.wine_active)
            guard['move_timer'] += dt * speed_mult

            if guard['move_timer'] >= guard['move_delay']:
                guard['move_timer'] = 0

                # Calculate path if needed
                if not guard['path'] or guard['path_index'] >= len(guard['path']):
                    guard['path'] = bfs_pathfind(
                        guard['grid'],
                        target,
                        self._is_walkable,
                        self.maze_width,
                        self.maze_height
                    )
                    guard['path_index'] = 0

                # Move along path
                if guard['path'] and guard['path_index'] < len(guard['path']):
                    next_pos = guard['path'][guard['path_index']]
                    guard['grid'] = next_pos
                    guard['pixel'] = grid_to_pixel(
                        next_pos[0], next_pos[1], self.tile_size, 20, 20
                    )
                    guard['path_index'] += 1

    def _update_camera(self):
        """Center camera on player."""
        target_x = self.player_pixel[0] - self.width // 2
        target_y = self.player_pixel[1] - self.height // 2

        # Clamp to maze bounds
        max_x = self.maze_width * self.tile_size - self.width + 40
        max_y = self.maze_height * self.tile_size - self.height + 40

        self.camera_x = max(0, min(target_x, max_x))
        self.camera_y = max(0, min(target_y, max_y))

    def render(self, screen):
        """Render the game."""
        if self.font is None:
            self.font = pygame.font.Font(None, 36)
            self.small_font = pygame.font.Font(None, 24)

        # Medieval dark background
        screen.fill((20, 15, 10))

        # Draw maze
        for y in range(self.maze_height):
            for x in range(self.maze_width):
                px = 20 + x * self.tile_size - self.camera_x
                py = 20 + y * self.tile_size - self.camera_y

                if self.maze[y][x] == 1:
                    # Wall (brown stone)
                    pygame.draw.rect(screen, (101, 67, 33),
                                   (px, py, self.tile_size, self.tile_size))
                    pygame.draw.rect(screen, (70, 50, 30),
                                   (px, py, self.tile_size, self.tile_size), 2)
                else:
                    # Floor (dark stone)
                    pygame.draw.rect(screen, (50, 40, 30),
                                   (px, py, self.tile_size, self.tile_size))

        # Draw food items
        for food in self.feast.get_active_foods():
            px = 20 + food.x * self.tile_size - self.camera_x + self.tile_size // 2
            py = 20 + food.y * self.tile_size - self.camera_y + self.tile_size // 2

            if food.is_powerup:
                # Wine bottle (larger)
                pygame.draw.circle(screen, food.get_color(), (int(px), int(py)), 8)
                pygame.draw.circle(screen, (255, 255, 255), (int(px), int(py)), 8, 2)
            else:
                # Regular food
                pygame.draw.circle(screen, food.get_color(), (int(px), int(py)), 5)

        # Draw guards
        for guard in self.guards:
            px = guard['pixel'][0] - self.camera_x + self.tile_size // 2
            py = guard['pixel'][1] - self.camera_y + self.tile_size // 2

            # Guard body
            pygame.draw.circle(screen, guard['color'], (int(px), int(py)), 10)
            pygame.draw.circle(screen, (0, 0, 0), (int(px), int(py)), 10, 2)

            # Guard indicator (show mode)
            if guard['ai'].mode == 'chase':
                pygame.draw.circle(screen, (255, 0, 0), (int(px), int(py - 15)), 3)

        # Draw player
        px = self.player_pixel[0] - self.camera_x + self.tile_size // 2
        py = self.player_pixel[1] - self.camera_y + self.tile_size // 2

        player_color = (255, 215, 0) if not self.wine_active else (255, 100, 255)
        pygame.draw.circle(screen, player_color, (int(px), int(py)), 10)
        pygame.draw.circle(screen, (0, 0, 0), (int(px), int(py)), 10, 2)

        # HUD
        score_text = self.font.render(f'Score: {self.feast.score}', True, (255, 215, 0))
        food_text = self.small_font.render(
            f'Food: {self.feast.get_collected_count()}/{self.feast.total_foods}',
            True, (255, 215, 0)
        )
        screen.blit(score_text, (10, 10))
        screen.blit(food_text, (10, 45))

        # Wine power-up indicator
        if self.wine_active:
            wine_text = self.small_font.render(
                f'WINE POWER-UP: {self.wine_timer:.1f}s',
                True, (200, 100, 255)
            )
            screen.blit(wine_text, (self.width - 250, 10))

        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            game_over_text = self.font.render('CAUGHT BY GUARD!', True, (255, 50, 50))
            score_text = self.font.render(f'Final Score: {self.feast.score}', True, (255, 215, 0))
            restart_text = self.small_font.render('Press R to Restart', True, (255, 255, 255))

            screen.blit(game_over_text, (self.width//2 - 150, self.height//2 - 60))
            screen.blit(score_text, (self.width//2 - 120, self.height//2 - 20))
            screen.blit(restart_text, (self.width//2 - 100, self.height//2 + 20))

        # Victory
        if self.victory:
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            victory_text = self.font.render('FEAST COMPLETE!', True, (50, 255, 50))
            score_text = self.font.render(f'Final Score: {self.feast.score}', True, (255, 215, 0))
            restart_text = self.small_font.render('Press R to Play Again', True, (255, 255, 255))

            screen.blit(victory_text, (self.width//2 - 150, self.height//2 - 60))
            screen.blit(score_text, (self.width//2 - 120, self.height//2 - 20))
            screen.blit(restart_text, (self.width//2 - 110, self.height//2 + 20))

        # Instructions
        if not self.game_over and not self.victory:
            help_text = self.small_font.render(
                'Arrow keys/WASD to move | Collect feast items | Avoid guards | Purple wine slows guards',
                True, (180, 160, 120)
            )
            screen.blit(help_text, (10, self.height - 30))
'''

print('\n[CREATING] Labyrinth Feast game via HTTP API...')

data = {
    'game_id': 'labyrinth_feast',
    'code': game_code,
    'name': 'Labyrinth Feast',
    'description': 'A medieval castle maze game where you collect feast items (turkey legs, bread, cheese, apples) while avoiding patrolling guards. Features intelligent guard AI with different personalities, wine power-ups that slow enemies, and procedurally generated castle mazes. Uses maze_castle, guard_ai_medieval, feast_collection, pathfinding, and grid utilities from ChromaDB.',
    'version': '1.0.0',
    'author': 'Claude Code via HTTP API'
}

response = requests.post('http://localhost:5556/api/games', json=data)
result = response.json()

print('\n' + '='*70)
if result.get('success'):
    print('[SUCCESS] LABYRINTH FEAST GAME CREATED SUCCESSFULLY!')
    print('='*70)
    print(f"Game ID: {result.get('game_id')}")
    print(f"Message: {result.get('message')}")
    print(f"Code length: {len(game_code)} characters")
    print()
    print("GAME FEATURES:")
    print("  - Medieval castle maze with brown/gold theme")
    print("  - Procedurally generated winding corridors")
    print("  - 3 guards with different AI personalities (lazy, normal, aggressive)")
    print("  - Multiple food types: bread, apple, cheese, turkey leg")
    print("  - Wine power-ups that slow guards for 10 seconds")
    print("  - Score tracking and food collection counter")
    print("  - Smooth camera following player")
    print("  - Patrol, chase, and return AI behaviors")
    print()
    print("UTILITIES USED:")
    print("  1. maze_castle - Medieval castle maze generation")
    print("  2. guard_ai_medieval - Guard AI with patrol/chase modes")
    print("  3. feast_collection - Food collection and scoring")
    print("  4. pathfinding - A* and BFS pathfinding for guards")
    print("  5. grid - Grid utilities for coordinate conversion")
else:
    print('[ERROR] FAILED TO CREATE GAME')
    print('='*70)
    print(json.dumps(result, indent=2))
