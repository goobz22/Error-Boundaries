"""
Treasure Hunting - Collectible treasures and underwater items
For Pixel Dive game
"""

import random
from typing import List, Dict, Tuple


class Treasure:
    """A collectible treasure item"""

    def __init__(self, x: float, y: float, treasure_type: str, value: int):
        self.x = x
        self.y = y
        self.type = treasure_type
        self.value = value
        self.collected = False
        self.size = 20
        self.bob_offset = 0.0  # For floating animation
        self.bob_speed = random.uniform(1.5, 2.5)


class TreasureSpawner:
    """Spawns and manages treasure throughout the ocean"""

    def __init__(self):
        """Initialize treasure spawner"""
        self.treasures: List[Treasure] = []

        # Treasure types with rarity and value
        self.treasure_types = {
            'coin': {'value': 10, 'rarity': 0.5, 'color': (255, 215, 0)},
            'gem': {'value': 50, 'rarity': 0.3, 'color': (100, 200, 255)},
            'chest': {'value': 200, 'rarity': 0.15, 'color': (139, 69, 19)},
            'pearl': {'value': 100, 'rarity': 0.2, 'color': (255, 250, 250)},
            'artifact': {'value': 500, 'rarity': 0.05, 'color': (218, 165, 32)},
        }

    def spawn_treasures(self, world_width: float, max_depth: float, count: int = 50):
        """Spawn treasures throughout the world"""
        self.treasures.clear()

        for _ in range(count):
            # Spawn position
            x = random.uniform(100, world_width - 100)
            y = random.uniform(200, max_depth - 100)  # Below surface

            # Select treasure type based on depth and rarity
            depth_factor = y / max_depth
            treasure_type = self._select_treasure_type(depth_factor)

            # Create treasure
            treasure_data = self.treasure_types[treasure_type]
            treasure = Treasure(x, y, treasure_type, treasure_data['value'])
            self.treasures.append(treasure)

    def _select_treasure_type(self, depth_factor: float) -> str:
        """Select treasure type based on depth (deeper = rarer)"""
        # Adjust probabilities based on depth
        weights = []
        types = []

        for t_type, data in self.treasure_types.items():
            # Rare items more common at depth
            rarity = data['rarity']
            if data['value'] > 100:  # Valuable items
                weight = rarity * (0.5 + depth_factor * 1.5)
            else:  # Common items
                weight = rarity * (1.5 - depth_factor * 0.5)

            weights.append(weight)
            types.append(t_type)

        return random.choices(types, weights=weights)[0]

    def get_visible_treasures(self, camera_x: float, camera_y: float,
                             screen_width: float, screen_height: float) -> List[Treasure]:
        """Get treasures visible on screen"""
        visible = []

        for treasure in self.treasures:
            if treasure.collected:
                continue

            # Check if in view
            if (camera_x - 100 <= treasure.x <= camera_x + screen_width + 100 and
                camera_y - 100 <= treasure.y <= camera_y + screen_height + 100):
                visible.append(treasure)

        return visible

    def check_collection(self, player_x: float, player_y: float,
                        collection_radius: float = 30.0) -> List[Treasure]:
        """Check if player collected any treasures"""
        collected = []

        for treasure in self.treasures:
            if treasure.collected:
                continue

            # Check distance
            dx = treasure.x - player_x
            dy = treasure.y - player_y
            distance = (dx * dx + dy * dy) ** 0.5

            if distance < collection_radius:
                treasure.collected = True
                collected.append(treasure)

        return collected

    def get_treasure_color(self, treasure_type: str) -> Tuple[int, int, int]:
        """Get color for treasure type"""
        return self.treasure_types.get(treasure_type, {}).get('color', (255, 255, 255))

    def update_animations(self, dt: float):
        """Update treasure animations (bobbing, etc)"""
        for treasure in self.treasures:
            if not treasure.collected:
                treasure.bob_offset += treasure.bob_speed * dt
