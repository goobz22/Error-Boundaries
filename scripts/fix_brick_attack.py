"""
Script to fix and update Brick Attack game via HTTP API
"""

import requests
import json

# First, load the utilities we need from the API
print('Loading utilities from ChromaDB via API...')
collision_util = requests.get('http://localhost:5556/api/utilities/collision_aabb').json()
physics_util = requests.get('http://localhost:5556/api/utilities/physics_2d').json()
particles_util = requests.get('http://localhost:5556/api/utilities/particles').json()

print(f'[OK] Loaded collision_aabb ({len(collision_util["utility"]["code"])} chars)')
print(f'[OK] Loaded physics_2d ({len(physics_util["utility"]["code"])} chars)')
print(f'[OK] Loaded particles ({len(particles_util["utility"]["code"])} chars)')

# Now create the complete game code with COLORS defined BEFORE _create_bricks()
game_code = '''"""
Brick Attack - Classic brick breaker game

A complete implementation using utilities from ChromaDB:
- collision_aabb for collision detection
- physics_2d for ball physics and bouncing
- particles for visual effects
"""

import pygame
import random

# Load utilities from ChromaDB (inline for now)

''' + collision_util['utility']['code'] + '''

''' + physics_util['utility']['code'] + '''

''' + particles_util['utility']['code'] + '''


class BrickAttackGame:
    """
    Brick Attack game with paddle, ball, bricks, and particle effects.
    """

    def __init__(self):
        # Game state
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.victory = False

        # Window size
        self.width = 800
        self.height = 600

        # Colors - MUST BE DEFINED BEFORE _create_bricks()
        self.COLORS = [
            (255, 0, 0),      # Red
            (255, 127, 0),    # Orange
            (255, 255, 0),    # Yellow
            (0, 255, 0),      # Green
            (0, 0, 255),      # Blue
            (148, 0, 211)     # Purple
        ]

        # Paddle
        self.paddle = {
            'x': 350,
            'y': 550,
            'width': 100,
            'height': 20,
            'speed': 500
        }

        # Ball
        self.ball = {
            'x': 400,
            'y': 300,
            'radius': 8,
            'velocity': (200, -200),
            'attached': True  # Start attached to paddle
        }

        # Bricks
        self.bricks = []
        self._create_bricks()

        # Particle system
        self.particle_system = ParticleSystem()

        # Font (will be initialized in render)
        self.font = None

    def _create_bricks(self):
        """Create the brick grid."""
        self.bricks = []
        brick_width = 70
        brick_height = 20
        padding = 5
        offset_x = 35
        offset_y = 50
        rows = 6
        cols = 10

        for row in range(rows):
            for col in range(cols):
                brick = {
                    'x': offset_x + col * (brick_width + padding),
                    'y': offset_y + row * (brick_height + padding),
                    'width': brick_width,
                    'height': brick_height,
                    'color': self.COLORS[row % len(self.COLORS)],
                    'points': (6 - row) * 10,  # Higher rows worth more
                    'alive': True
                }
                self.bricks.append(brick)

    def update(self, dt, keys, mouse_pos):
        """Update game state."""
        if self.game_over or self.victory:
            # Check for restart (R key)
            if keys.get(pygame.K_r):
                self.__init__()  # Restart
            return

        # Update paddle
        self._update_paddle(dt, keys, mouse_pos)

        # Update ball
        self._update_ball(dt, keys)

        # Update particles
        self.particle_system.update(dt)

        # Check victory
        if all(not brick['alive'] for brick in self.bricks):
            self.victory = True

    def _update_paddle(self, dt, keys, mouse_pos):
        """Update paddle position."""
        # Keyboard control
        if keys.get(pygame.K_LEFT) or keys.get(pygame.K_a):
            self.paddle['x'] -= self.paddle['speed'] * dt
        if keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d):
            self.paddle['x'] += self.paddle['speed'] * dt

        # Mouse control (more precise)
        if mouse_pos:
            self.paddle['x'] = mouse_pos[0] - self.paddle['width'] / 2

        # Keep paddle on screen
        self.paddle['x'] = max(0, min(self.paddle['x'], self.width - self.paddle['width']))

    def _update_ball(self, dt, keys):
        """Update ball position and handle collisions."""
        # Launch ball with spacebar
        if self.ball['attached']:
            # Ball follows paddle
            self.ball['x'] = self.paddle['x'] + self.paddle['width'] / 2
            self.ball['y'] = self.paddle['y'] - self.ball['radius']

            if keys.get(pygame.K_SPACE):
                self.ball['attached'] = False
                # Random angle between 45-135 degrees
                import math
                angle = random.uniform(math.pi/4, 3*math.pi/4)
                speed = 300
                self.ball['velocity'] = (math.cos(angle) * speed, -math.sin(angle) * speed)
            return

        # Apply velocity using physics utility
        pos = (self.ball['x'], self.ball['y'])
        new_pos = apply_velocity(pos, self.ball['velocity'], dt)
        self.ball['x'], self.ball['y'] = new_pos

        # Wall collision
        if self.ball['x'] - self.ball['radius'] <= 0:
            self.ball['x'] = self.ball['radius']
            self.ball['velocity'] = bounce_velocity(self.ball['velocity'], (1, 0))
        elif self.ball['x'] + self.ball['radius'] >= self.width:
            self.ball['x'] = self.width - self.ball['radius']
            self.ball['velocity'] = bounce_velocity(self.ball['velocity'], (-1, 0))

        if self.ball['y'] - self.ball['radius'] <= 0:
            self.ball['y'] = self.ball['radius']
            self.ball['velocity'] = bounce_velocity(self.ball['velocity'], (0, 1))

        # Bottom wall - lose life
        if self.ball['y'] - self.ball['radius'] >= self.height:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.ball['attached'] = True
                self.ball['velocity'] = (200, -200)

        # Paddle collision using utilities
        ball_rect = {
            'x': self.ball['x'] - self.ball['radius'],
            'y': self.ball['y'] - self.ball['radius'],
            'width': self.ball['radius'] * 2,
            'height': self.ball['radius'] * 2
        }

        if circle_rect_collision((self.ball['x'], self.ball['y']), self.ball['radius'], self.paddle):
            # Calculate hit position on paddle (-1 to 1)
            hit_pos = (self.ball['x'] - (self.paddle['x'] + self.paddle['width'] / 2)) / (self.paddle['width'] / 2)
            hit_pos = max(-0.9, min(0.9, hit_pos))

            # Bounce with angle based on hit position
            import math
            angle = math.pi/2 + hit_pos * (math.pi/3)  # 30-150 degrees
            speed = get_speed(self.ball['velocity'])
            speed = min(600, speed * 1.02)  # Slight speed increase
            self.ball['velocity'] = (math.cos(angle) * speed, -abs(math.sin(angle) * speed))
            self.ball['y'] = self.paddle['y'] - self.ball['radius']

        # Brick collision
        for brick in self.bricks:
            if not brick['alive']:
                continue

            if circle_rect_collision((self.ball['x'], self.ball['y']), self.ball['radius'], brick):
                # Destroy brick
                brick['alive'] = False
                self.score += brick['points']

                # Spawn particles at brick center
                brick_center_x = brick['x'] + brick['width'] / 2
                brick_center_y = brick['y'] + brick['height'] / 2
                self.particle_system.emit(
                    brick_center_x,
                    brick_center_y,
                    brick['color'],
                    count=15,
                    speed_range=(50, 200),
                    lifetime=0.8
                )

                # Bounce ball using collision normal
                normal = get_collision_normal(ball_rect, brick)
                self.ball['velocity'] = bounce_velocity(self.ball['velocity'], normal)

                break  # Only one brick per frame

    def render(self, screen):
        """Render the game."""
        if self.font is None:
            self.font = pygame.font.Font(None, 36)

        # Clear screen
        screen.fill((10, 10, 40))  # Dark blue background

        # Draw bricks
        for brick in self.bricks:
            if brick['alive']:
                pygame.draw.rect(screen, brick['color'],
                               (brick['x'], brick['y'], brick['width'], brick['height']))
                pygame.draw.rect(screen, (255, 255, 255),
                               (brick['x'], brick['y'], brick['width'], brick['height']), 2)

        # Draw paddle
        pygame.draw.rect(screen, (255, 255, 255),
                        (self.paddle['x'], self.paddle['y'], self.paddle['width'], self.paddle['height']))

        # Draw ball
        pygame.draw.circle(screen, (255, 255, 0),
                          (int(self.ball['x']), int(self.ball['y'])), self.ball['radius'])

        # Draw particles
        self.particle_system.render(screen)

        # Draw HUD
        score_text = self.font.render(f'Score: {self.score}', True, (255, 255, 255))
        lives_text = self.font.render(f'Lives: {self.lives}', True, (255, 255, 255))
        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (self.width - 150, 10))

        # Game over / victory
        if self.game_over:
            game_over_text = self.font.render('GAME OVER', True, (255, 0, 0))
            restart_text = self.font.render('Press R to Restart', True, (255, 255, 255))
            screen.blit(game_over_text, (self.width//2 - 100, self.height//2 - 50))
            screen.blit(restart_text, (self.width//2 - 150, self.height//2))

        if self.victory:
            victory_text = self.font.render('VICTORY!', True, (0, 255, 0))
            restart_text = self.font.render('Press R to Play Again', True, (255, 255, 255))
            screen.blit(victory_text, (self.width//2 - 80, self.height//2 - 50))
            screen.blit(restart_text, (self.width//2 - 150, self.height//2))

        # Instructions
        if self.ball['attached']:
            help_text = self.font.render('SPACE to launch | Arrow keys or Mouse to move', True, (200, 200, 200))
            screen.blit(help_text, (self.width//2 - 300, self.height - 40))
'''

print('\n[UPDATING] Brick Attack game via HTTP API...')

data = {
    'code': game_code,
    'name': 'Brick Attack',
    'description': 'Classic brick-breaking game with paddle, ball, colorful bricks, particle effects, and progressive difficulty. Uses collision_aabb, physics_2d, and particles utilities from ChromaDB.',
    'version': '1.0.1'
}

response = requests.put('http://localhost:5556/api/games/brick_attack', json=data)
result = response.json()

print('\n' + '='*60)
if result.get('success'):
    print('[SUCCESS] BRICK ATTACK GAME UPDATED SUCCESSFULLY!')
    print('='*60)
    print(f"Game ID: brick_attack")
    print(f"Message: {result.get('message')}")
    print(f"Code length: {len(game_code)} characters")
    print(f"Version: 1.0.1 (fixed COLORS initialization order)")
else:
    print('[ERROR] FAILED TO UPDATE GAME')
    print('='*60)
    print(json.dumps(result, indent=2))
