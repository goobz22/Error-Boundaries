"""
Script to create Labyrinth Feast utilities via HTTP API
"""

import requests
import json

# Step 1: Create maze generation utility for medieval castle
print('[STEP 1] Creating medieval maze generation utility...')

maze_gen_code = """
Medieval Castle Maze Generator

Generates a maze with a medieval castle theme using recursive backtracking.
Creates winding corridors perfect for a dungeon-crawling feast game.

import random
from typing import List, Tuple


def generate_castle_maze(width: int, height: int, seed: int = None) -> List[List[int]]:
    if seed is not None:
        random.seed(seed)

    # Ensure odd dimensions
    width = width if width % 2 == 1 else width + 1
    height = height if height % 2 == 1 else height + 1

    # Initialize maze with walls
    maze = [[1 for _ in range(width)] for _ in range(height)]

    # Recursive backtracking
    def carve_path(x: int, y: int):
        maze[y][x] = 0  # Mark as path

        # Define directions in random order
        directions = [(0, -2), (2, 0), (0, 2), (-2, 0)]  # Up, Right, Down, Left
        random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            # Check if the new position is valid and unvisited
            if 0 <= nx < width and 0 <= ny < height and maze[ny][nx] == 1:
                # Carve path between current and next cell
                maze[y + dy // 2][x + dx // 2] = 0
                carve_path(nx, ny)

    # Start from position (1, 1)
    carve_path(1, 1)

    # Add some loops for more interesting gameplay (remove ~10% of walls)
    for _ in range((width * height) // 40):
        x = random.randrange(1, width - 1)
        y = random.randrange(1, height - 1)
        if maze[y][x] == 1:
            # Check if removing this wall creates a loop (has paths on both sides)
            neighbors = sum([
                maze[y-1][x] == 0 if y > 0 else 0,
                maze[y+1][x] == 0 if y < height-1 else 0,
                maze[y][x-1] == 0 if x > 0 else 0,
                maze[y][x+1] == 0 if x < width-1 else 0
            ])
            if neighbors >= 2:
                maze[y][x] = 0

    return maze


def get_random_path_position(maze: List[List[int]]) -> Tuple[int, int]:
    height = len(maze)
    width = len(maze[0])

    paths = []
    for y in range(height):
        for x in range(width):
            if maze[y][x] == 0:
                paths.append((x, y))

    return random.choice(paths) if paths else (1, 1)
"""

maze_util_data = {
    'utility_id': 'maze_castle',
    'code': maze_gen_code,
    'name': 'Medieval Castle Maze Generator',
    'category': 'algorithms',
    'description': 'Generates winding medieval castle mazes using recursive backtracking',
    'tags': ['maze', 'generation', 'castle', 'medieval', 'dungeon'],
    'parameters': 'width: int, height: int, seed: Optional[int]',
    'returns': '2D list where 0=path, 1=wall',
    'use_cases': 'Medieval maze games, dungeon crawlers, castle exploration',
    'version': '1.0.0',
    'author': 'Claude Code via API'
}

response = requests.post('http://localhost:5556/api/utilities', json=maze_util_data)
result = response.json()
print(f"  Result: {result.get('success', False)} - {result.get('message', 'Unknown')}")

# Step 2: Create guard AI utility
print('[STEP 2] Creating medieval guard AI utility...')

guard_ai_code = """
Medieval Guard AI with patrol, chase, and return modes

import random
from typing import Tuple, List


class GuardAI:
    def __init__(self, guard_id: int, patrol_points: List[Tuple[int, int]], personality: str = 'normal'):
        self.guard_id = guard_id
        self.patrol_points = patrol_points
        self.current_waypoint = 0
        self.personality = personality
        self.mode = 'patrol'
        self.chase_timer = 0
        self.detection_range = {'lazy': 3, 'normal': 5, 'aggressive': 7}.get(personality, 5)

    def update(self, dt: float, guard_pos: Tuple[int, int], player_pos: Tuple[int, int],
               player_has_wine: bool = False) -> Tuple[int, int]:
        distance = abs(player_pos[0] - guard_pos[0]) + abs(player_pos[1] - guard_pos[1])
        in_range = distance <= self.detection_range

        if in_range and not player_has_wine:
            self.mode = 'chase'
            self.chase_timer = 3.0
        elif self.mode == 'chase':
            self.chase_timer -= dt
            if self.chase_timer <= 0:
                self.mode = 'return'

        if player_has_wine:
            self.mode = 'patrol'
            self.chase_timer = 0

        if self.mode == 'chase':
            return player_pos
        elif self.mode == 'return':
            if guard_pos in self.patrol_points or distance > 15:
                self.mode = 'patrol'
            return self.patrol_points[self.current_waypoint]
        else:
            target = self.patrol_points[self.current_waypoint]
            if guard_pos == target:
                self.current_waypoint = (self.current_waypoint + 1) % len(self.patrol_points)
                target = self.patrol_points[self.current_waypoint]
            return target

    def get_speed_multiplier(self, player_has_wine: bool = False) -> float:
        if player_has_wine:
            return 0.3
        return {'lazy': 0.7, 'normal': 1.0, 'aggressive': 1.3}.get(self.personality, 1.0)


def create_patrol_route(maze: List[List[int]], start: Tuple[int, int], num_points: int = 4) -> List[Tuple[int, int]]:
    height = len(maze)
    width = len(maze[0])
    paths = [(x, y) for y in range(height) for x in range(width) if maze[y][x] == 0]

    if not paths:
        return [start]

    route = [start]
    for _ in range(num_points - 1):
        best_point = start
        best_distance = 0
        for _ in range(10):
            point = random.choice(paths)
            min_dist = min(abs(point[0] - wp[0]) + abs(point[1] - wp[1]) for wp in route)
            if min_dist > best_distance:
                best_distance = min_dist
                best_point = point
        route.append(best_point)

    return route
"""

guard_ai_data = {
    'utility_id': 'guard_ai_medieval',
    'code': guard_ai_code,
    'name': 'Medieval Guard AI',
    'category': 'algorithms',
    'description': 'AI for castle guards with patrol, chase, and return modes with personality types',
    'tags': ['AI', 'guard', 'enemy', 'patrol', 'chase', 'medieval'],
    'parameters': 'guard_pos, player_pos, patrol_points, personality',
    'returns': 'Target position (x, y) and speed multiplier',
    'use_cases': 'Castle guards, enemy AI, patrol behaviors, stealth games',
    'version': '1.0.0',
    'author': 'Claude Code via API'
}

response = requests.post('http://localhost:5556/api/utilities', json=guard_ai_data)
result = response.json()
print(f"  Result: {result.get('success', False)} - {result.get('message', 'Unknown')}")

# Step 3: Create food collection utility
print('[STEP 3] Creating feast food collection utility...')

food_collection_code = """
Feast Food Collection System for medieval feast items

import random
from typing import Dict, List, Tuple


class FoodItem:
    def __init__(self, x: int, y: int, food_type: str):
        self.x = x
        self.y = y
        self.food_type = food_type
        self.collected = False
        values = {'bread': 10, 'apple': 15, 'cheese': 20, 'turkey': 50, 'wine': 100}
        self.points = values.get(food_type, 10)
        self.is_powerup = food_type == 'wine'

    def get_color(self) -> Tuple[int, int, int]:
        colors = {
            'bread': (210, 180, 140),
            'apple': (255, 0, 0),
            'cheese': (255, 255, 0),
            'turkey': (139, 69, 19),
            'wine': (128, 0, 128)
        }
        return colors.get(self.food_type, (255, 255, 255))


class FeastCollection:
    def __init__(self, maze: List[List[int]]):
        self.maze = maze
        self.foods: List[FoodItem] = []
        self.score = 0
        self.total_foods = 0
        self._place_foods()

    def _place_foods(self):
        height = len(self.maze)
        width = len(self.maze[0])
        valid_positions = [(x, y) for y in range(height) for x in range(width) if self.maze[y][x] == 0]

        num_regular = len(valid_positions) // 2
        food_types = ['bread', 'apple', 'cheese', 'turkey']

        positions = random.sample(valid_positions, min(num_regular, len(valid_positions)))
        for x, y in positions[:num_regular - 4]:
            food_type = random.choice(food_types)
            self.foods.append(FoodItem(x, y, food_type))

        # Place wine power-ups in corners
        remaining = [pos for pos in valid_positions if pos not in positions]
        if remaining:
            corner_points = [(0, 0), (width-1, 0), (0, height-1), (width-1, height-1)]
            for cx, cy in corner_points[:4]:
                if remaining:
                    closest = min(remaining, key=lambda p: abs(p[0] - cx) + abs(p[1] - cy))
                    self.foods.append(FoodItem(closest[0], closest[1], 'wine'))
                    remaining.remove(closest)

        self.total_foods = len(self.foods)

    def collect(self, x: int, y: int) -> Dict:
        for food in self.foods:
            if not food.collected and food.x == x and food.y == y:
                food.collected = True
                self.score += food.points
                return {
                    'collected': True,
                    'points': food.points,
                    'is_powerup': food.is_powerup,
                    'food_type': food.food_type
                }
        return {'collected': False, 'points': 0, 'is_powerup': False, 'food_type': None}

    def is_complete(self) -> bool:
        return all(food.collected for food in self.foods)

    def get_collected_count(self) -> int:
        return sum(1 for food in self.foods if food.collected)

    def get_active_foods(self) -> List[FoodItem]:
        return [food for food in self.foods if not food.collected]
"""

food_data = {
    'utility_id': 'feast_collection',
    'code': food_collection_code,
    'name': 'Feast Food Collection System',
    'category': 'grid',
    'description': 'Medieval feast food collection with different food types, scoring, and wine power-ups',
    'tags': ['collection', 'food', 'feast', 'powerup', 'medieval'],
    'parameters': 'maze: 2D list, position: (x, y)',
    'returns': 'Collection status, points, power-up info',
    'use_cases': 'Food collection games, medieval feast games, collectible systems',
    'version': '1.0.0',
    'author': 'Claude Code via API'
}

response = requests.post('http://localhost:5556/api/utilities', json=food_data)
result = response.json()
print(f"  Result: {result.get('success', False)} - {result.get('message', 'Unknown')}")

print('\n[SUCCESS] All utilities created!')
