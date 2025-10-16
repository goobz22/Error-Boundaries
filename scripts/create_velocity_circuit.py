"""
Create Velocity Circuit - Top-down neon racing game via HTTP API
"""

import requests
import json
import math

# ============================================================================
# UTILITY 1: RACING PHYSICS
# ============================================================================

racing_physics_code = '''"""
Racing Physics Utility

Provides car physics with acceleration, steering, drag, and drift mechanics.
Perfect for top-down racing games.
"""

import math

def apply_car_physics(car, dt, acceleration, steering):
    """
    Apply car physics for top-down racing.

    Args:
        car: Dict with keys 'x', 'y', 'angle', 'speed', 'max_speed', 'acceleration_rate', 'turn_rate', 'drag'
        dt: Delta time in seconds
        acceleration: -1 (brake) to 1 (accelerate)
        steering: -1 (left) to 1 (right)

    Returns:
        Updated car dict
    """
    # Apply acceleration
    car['speed'] += acceleration * car['acceleration_rate'] * dt

    # Apply drag (always slows down)
    car['speed'] *= (1 - car['drag'] * dt)

    # Clamp speed
    car['speed'] = max(-car['max_speed'] * 0.5, min(car['max_speed'], car['speed']))

    # Apply steering (only when moving)
    if abs(car['speed']) > 10:
        turn_amount = steering * car['turn_rate'] * dt
        # Scale turning by speed (faster = wider turns)
        turn_amount *= abs(car['speed']) / car['max_speed']
        car['angle'] += turn_amount

    # Update position based on angle and speed
    car['x'] += math.cos(car['angle']) * car['speed'] * dt
    car['y'] += math.sin(car['angle']) * car['speed'] * dt

    return car

def create_car(x, y, angle=0, max_speed=400, acceleration_rate=300, turn_rate=3.0, drag=2.0):
    """
    Create a car dict with default physics properties.

    Args:
        x, y: Starting position
        angle: Starting angle in radians
        max_speed: Maximum speed in pixels/second
        acceleration_rate: Acceleration in pixels/second^2
        turn_rate: Turn rate in radians/second
        drag: Drag coefficient (higher = more drag)

    Returns:
        Car dict
    """
    return {
        'x': x,
        'y': y,
        'angle': angle,
        'speed': 0,
        'max_speed': max_speed,
        'acceleration_rate': acceleration_rate,
        'turn_rate': turn_rate,
        'drag': drag
    }

def get_car_corners(car, width, height):
    """
    Get the four corners of a car for collision detection.

    Args:
        car: Car dict
        width, height: Car dimensions

    Returns:
        List of 4 (x, y) tuples
    """
    half_w = width / 2
    half_h = height / 2
    cos_a = math.cos(car['angle'])
    sin_a = math.sin(car['angle'])

    # Local corners
    local_corners = [
        (-half_w, -half_h),
        (half_w, -half_h),
        (half_w, half_h),
        (-half_w, half_h)
    ]

    # Rotate and translate
    corners = []
    for lx, ly in local_corners:
        wx = car['x'] + lx * cos_a - ly * sin_a
        wy = car['y'] + lx * sin_a + ly * cos_a
        corners.append((wx, wy))

    return corners
'''

# ============================================================================
# UTILITY 2: TRACK RENDERING
# ============================================================================

track_rendering_code = '''"""
Track Rendering Utility

Renders racing circuits with checkpoints, boost pads, and visual effects.
"""

import pygame
import math

def render_track_circuit(screen, track_data, camera_offset=(0, 0)):
    """
    Render a racing circuit.

    Args:
        screen: Pygame surface
        track_data: Dict with 'outer_bounds', 'inner_bounds', 'checkpoints', 'boosts'
        camera_offset: (x, y) camera offset for scrolling
    """
    # Draw track bounds (outer)
    if 'outer_bounds' in track_data:
        points = [(x - camera_offset[0], y - camera_offset[1])
                  for x, y in track_data['outer_bounds']]
        pygame.draw.polygon(screen, (30, 30, 30), points)
        pygame.draw.polygon(screen, (100, 255, 255), points, 3)

    # Draw inner bounds
    if 'inner_bounds' in track_data:
        points = [(x - camera_offset[0], y - camera_offset[1])
                  for x, y in track_data['inner_bounds']]
        pygame.draw.polygon(screen, (10, 10, 10), points)
        pygame.draw.polygon(screen, (100, 255, 255), points, 3)

    # Draw checkpoints
    for i, checkpoint in enumerate(track_data.get('checkpoints', [])):
        x1, y1, x2, y2 = checkpoint
        p1 = (x1 - camera_offset[0], y1 - camera_offset[1])
        p2 = (x2 - camera_offset[0], y2 - camera_offset[1])
        color = (255, 255, 0) if i == 0 else (100, 255, 100)
        pygame.draw.line(screen, color, p1, p2, 4)

    # Draw boost pads
    for boost in track_data.get('boosts', []):
        bx, by, bw, bh = boost
        rect = pygame.Rect(
            bx - camera_offset[0] - bw/2,
            by - camera_offset[1] - bh/2,
            bw, bh
        )
        # Pulsing effect
        pygame.draw.rect(screen, (255, 150, 0), rect)
        pygame.draw.rect(screen, (255, 255, 0), rect, 2)

def create_oval_track(center_x, center_y, outer_radius_x, outer_radius_y, inner_radius_x, inner_radius_y, num_points=40):
    """
    Create an oval racing track.

    Args:
        center_x, center_y: Track center
        outer_radius_x, outer_radius_y: Outer ellipse radii
        inner_radius_x, inner_radius_y: Inner ellipse radii
        num_points: Number of points for smoothness

    Returns:
        Track data dict
    """
    outer_bounds = []
    inner_bounds = []

    for i in range(num_points):
        angle = (i / num_points) * 2 * math.pi

        # Outer bound
        ox = center_x + math.cos(angle) * outer_radius_x
        oy = center_y + math.sin(angle) * outer_radius_y
        outer_bounds.append((ox, oy))

        # Inner bound
        ix = center_x + math.cos(angle) * inner_radius_x
        iy = center_y + math.sin(angle) * inner_radius_y
        inner_bounds.append((ix, iy))

    # Create checkpoints (4 around the track)
    checkpoints = []
    for i in range(4):
        angle = (i / 4) * 2 * math.pi
        # Checkpoint spans from inner to outer bound
        x1 = center_x + math.cos(angle) * inner_radius_x
        y1 = center_y + math.sin(angle) * inner_radius_y
        x2 = center_x + math.cos(angle) * outer_radius_x
        y2 = center_y + math.sin(angle) * outer_radius_y
        checkpoints.append((x1, y1, x2, y2))

    # Create boost pads
    boosts = []
    for i in range(8):
        angle = (i / 8) * 2 * math.pi + 0.2
        bx = center_x + math.cos(angle) * ((outer_radius_x + inner_radius_x) / 2)
        by = center_y + math.sin(angle) * ((outer_radius_y + inner_radius_y) / 2)
        boosts.append((bx, by, 40, 40))

    return {
        'outer_bounds': outer_bounds,
        'inner_bounds': inner_bounds,
        'checkpoints': checkpoints,
        'boosts': boosts,
        'start_x': center_x + inner_radius_x + 50,
        'start_y': center_y,
        'start_angle': 0
    }

def point_in_polygon(x, y, polygon):
    """Check if point is inside polygon using ray casting."""
    n = len(polygon)
    inside = False

    p1x, p1y = polygon[0]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y

    return inside

def is_car_on_track(car_x, car_y, track_data):
    """Check if car is on the track (between outer and inner bounds)."""
    on_outer = point_in_polygon(car_x, car_y, track_data['outer_bounds'])
    on_inner = point_in_polygon(car_x, car_y, track_data['inner_bounds'])
    return on_outer and not on_inner
'''

# ============================================================================
# UTILITY 3: LAP TIMING
# ============================================================================

lap_timing_code = '''"""
Lap Timing Utility

Track lap progress, validate checkpoint crossing, and time races.
"""

import time
import math

def create_lap_timer(num_checkpoints):
    """
    Create a lap timing system.

    Args:
        num_checkpoints: Number of checkpoints in track

    Returns:
        Lap timer dict
    """
    return {
        'current_lap': 1,
        'checkpoint_index': 0,
        'num_checkpoints': num_checkpoints,
        'lap_start_time': time.time(),
        'lap_times': [],
        'best_lap': None,
        'total_time': 0,
        'finished': False
    }

def check_checkpoint_crossing(car_x, car_y, prev_x, prev_y, checkpoint):
    """
    Check if car crossed a checkpoint line.

    Args:
        car_x, car_y: Current car position
        prev_x, prev_y: Previous car position
        checkpoint: (x1, y1, x2, y2) checkpoint line

    Returns:
        True if checkpoint was crossed
    """
    x1, y1, x2, y2 = checkpoint

    # Line-line intersection check
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

    A = (prev_x, prev_y)
    B = (car_x, car_y)
    C = (x1, y1)
    D = (x2, y2)

    return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)

def update_lap_progress(timer, car_x, car_y, prev_x, prev_y, checkpoints, max_laps=3):
    """
    Update lap progress based on checkpoint crossings.

    Args:
        timer: Lap timer dict
        car_x, car_y: Current car position
        prev_x, prev_y: Previous car position
        checkpoints: List of checkpoint lines
        max_laps: Number of laps to complete

    Returns:
        Updated timer, and event string ('checkpoint', 'lap_complete', 'race_finished', or None)
    """
    if timer['finished']:
        return timer, None

    # Check next checkpoint
    next_checkpoint = checkpoints[timer['checkpoint_index']]

    if check_checkpoint_crossing(car_x, car_y, prev_x, prev_y, next_checkpoint):
        timer['checkpoint_index'] += 1

        # Completed all checkpoints = lap complete
        if timer['checkpoint_index'] >= timer['num_checkpoints']:
            timer['checkpoint_index'] = 0

            # Calculate lap time
            current_time = time.time()
            lap_time = current_time - timer['lap_start_time']
            timer['lap_times'].append(lap_time)
            timer['total_time'] += lap_time

            # Update best lap
            if timer['best_lap'] is None or lap_time < timer['best_lap']:
                timer['best_lap'] = lap_time

            # Next lap
            timer['current_lap'] += 1
            timer['lap_start_time'] = current_time

            # Check if race finished
            if timer['current_lap'] > max_laps:
                timer['finished'] = True
                return timer, 'race_finished'

            return timer, 'lap_complete'

        return timer, 'checkpoint'

    return timer, None

def format_time(seconds):
    """Format time in MM:SS.mmm format."""
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes:02d}:{secs:06.3f}"
'''

# ============================================================================
# UTILITY 4: AI RACER
# ============================================================================

ai_racer_code = '''"""
AI Racer Utility

AI racers that follow the racing line with physics-based steering.
"""

import math
import random

def create_ai_racer(x, y, angle, racing_line, difficulty=1.0):
    """
    Create an AI racer.

    Args:
        x, y: Starting position
        angle: Starting angle
        racing_line: List of (x, y) waypoints to follow
        difficulty: 0.5-1.5 (affects speed and precision)

    Returns:
        AI racer dict
    """
    return {
        'x': x,
        'y': y,
        'angle': angle,
        'speed': 0,
        'racing_line': racing_line,
        'target_index': 0,
        'difficulty': difficulty,
        'max_speed': 350 * difficulty,
        'acceleration_rate': 280 * difficulty,
        'turn_rate': 3.5 * difficulty,
        'drag': 2.0
    }

def get_racing_line(track_data, num_points=20):
    """
    Generate a racing line (optimal path) through the track.

    Args:
        track_data: Track data with inner and outer bounds
        num_points: Number of waypoints

    Returns:
        List of (x, y) waypoints
    """
    racing_line = []
    outer = track_data['outer_bounds']
    inner = track_data['inner_bounds']

    for i in range(num_points):
        # Use racing line that's 60% toward outer on straights, 40% on turns
        # (Simplified: just use midpoint for now)
        idx = int((i / num_points) * len(outer))
        ox, oy = outer[idx % len(outer)]
        ix, iy = inner[idx % len(inner)]

        # Midpoint between inner and outer
        mx = (ox + ix) / 2
        my = (oy + iy) / 2
        racing_line.append((mx, my))

    return racing_line

def update_ai_racer(ai, dt):
    """
    Update AI racer to follow racing line.

    Args:
        ai: AI racer dict
        dt: Delta time

    Returns:
        Updated AI, acceleration (-1 to 1), steering (-1 to 1)
    """
    # Get target waypoint
    target_x, target_y = ai['racing_line'][ai['target_index']]

    # Calculate distance to target
    dx = target_x - ai['x']
    dy = target_y - ai['y']
    distance = math.sqrt(dx*dx + dy*dy)

    # Move to next waypoint if close enough
    if distance < 50:
        ai['target_index'] = (ai['target_index'] + 1) % len(ai['racing_line'])
        target_x, target_y = ai['racing_line'][ai['target_index']]
        dx = target_x - ai['x']
        dy = target_y - ai['y']

    # Calculate target angle
    target_angle = math.atan2(dy, dx)

    # Calculate steering (normalize angle difference to -pi to pi)
    angle_diff = target_angle - ai['angle']
    while angle_diff > math.pi:
        angle_diff -= 2 * math.pi
    while angle_diff < -math.pi:
        angle_diff += 2 * math.pi

    # Steering is proportional to angle difference
    steering = max(-1, min(1, angle_diff * 2))

    # Acceleration (brake when turning hard, accelerate otherwise)
    if abs(angle_diff) > 0.5:
        acceleration = 0.3  # Slow down for turns
    else:
        acceleration = 1.0  # Full speed on straights

    return ai, acceleration, steering
'''

# ============================================================================
# MAIN GAME CODE
# ============================================================================

game_code = f'''"""
Velocity Circuit - Top-down neon racing game

Features:
- Top-down racing with realistic physics
- Player car with keyboard/mouse controls
- 3 AI opponents with racing line pathfinding
- Lap counter and timing system
- Checkpoints to prevent cheating
- Boost power-ups on track
- Neon racing theme with colorful visuals
"""

import pygame
import random
import math

# Inline utilities
{racing_physics_code}

{track_rendering_code}

{lap_timing_code}

{ai_racer_code}


class VelocityCircuitGame:
    """
    Velocity Circuit - Top-down neon racing game
    """

    def __init__(self):
        # Screen setup
        self.width = 1280
        self.height = 720

        # Create track
        self.track = create_oval_track(640, 500, 500, 350, 300, 200, 50)

        # Player car
        self.player = create_car(
            self.track['start_x'],
            self.track['start_y'],
            self.track['start_angle'],
            max_speed=450,
            acceleration_rate=350,
            turn_rate=3.5,
            drag=2.0
        )
        self.player['color'] = (0, 255, 255)  # Cyan
        self.player['prev_x'] = self.player['x']
        self.player['prev_y'] = self.player['y']
        self.player['boost_timer'] = 0

        # AI racers
        racing_line = get_racing_line(self.track, 30)
        ai_colors = [(255, 100, 255), (255, 255, 100), (100, 255, 100)]  # Magenta, Yellow, Green
        self.ai_racers = []

        for i in range(3):
            # Stagger starting positions
            start_offset = -80 * (i + 1)
            ai = create_ai_racer(
                self.track['start_x'] + start_offset * math.cos(self.track['start_angle']),
                self.track['start_y'] + start_offset * math.sin(self.track['start_angle']),
                self.track['start_angle'],
                racing_line,
                difficulty=0.8 + i * 0.1
            )
            ai['color'] = ai_colors[i]
            ai['prev_x'] = ai['x']
            ai['prev_y'] = ai['y']
            ai['boost_timer'] = 0
            self.ai_racers.append(ai)

        # Lap timers
        num_checkpoints = len(self.track['checkpoints'])
        self.player_timer = create_lap_timer(num_checkpoints)
        self.ai_timers = [create_lap_timer(num_checkpoints) for _ in range(3)]

        # Game state
        self.race_started = False
        self.countdown = 3
        self.countdown_timer = 1.0
        self.race_finished = False
        self.winner = None

        # Camera
        self.camera_x = 0
        self.camera_y = 0

        # Font
        self.font = None
        self.font_small = None

    def update(self, dt, keys, mouse_pos):
        """Update game state."""
        if self.font is None:
            self.font = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 32)

        # Countdown
        if not self.race_started:
            self.countdown_timer -= dt
            if self.countdown_timer <= 0:
                self.countdown -= 1
                self.countdown_timer = 1.0
                if self.countdown <= 0:
                    self.race_started = True
            return

        # Check if race finished
        if self.race_finished:
            if keys.get(pygame.K_r):
                self.__init__()  # Restart
            return

        # Store previous positions
        self.player['prev_x'] = self.player['x']
        self.player['prev_y'] = self.player['y']

        # Player input
        acceleration = 0
        steering = 0

        if keys.get(pygame.K_UP) or keys.get(pygame.K_w):
            acceleration = 1
        if keys.get(pygame.K_DOWN) or keys.get(pygame.K_s):
            acceleration = -1
        if keys.get(pygame.K_LEFT) or keys.get(pygame.K_a):
            steering = -1
        if keys.get(pygame.K_RIGHT) or keys.get(pygame.K_d):
            steering = 1

        # Apply boost
        if self.player['boost_timer'] > 0:
            self.player['boost_timer'] -= dt
            self.player['max_speed'] = 600
        else:
            self.player['max_speed'] = 450

        # Update player physics
        apply_car_physics(self.player, dt, acceleration, steering)

        # Check if player is off track (slow down penalty)
        if not is_car_on_track(self.player['x'], self.player['y'], self.track):
            self.player['speed'] *= 0.95

        # Check boost pad collision
        for boost in self.track['boosts']:
            bx, by, bw, bh = boost
            if abs(self.player['x'] - bx) < bw/2 and abs(self.player['y'] - by) < bh/2:
                self.player['boost_timer'] = 2.0

        # Update player lap timer
        self.player_timer, event = update_lap_progress(
            self.player_timer,
            self.player['x'], self.player['y'],
            self.player['prev_x'], self.player['prev_y'],
            self.track['checkpoints'],
            max_laps=3
        )

        if event == 'race_finished':
            self.race_finished = True
            self.winner = 'Player'

        # Update AI racers
        for i, ai in enumerate(self.ai_racers):
            ai['prev_x'] = ai['x']
            ai['prev_y'] = ai['y']

            # AI steering
            ai, ai_accel, ai_steer = update_ai_racer(ai, dt)

            # Apply boost
            if ai['boost_timer'] > 0:
                ai['boost_timer'] -= dt
                ai['max_speed'] = ai['difficulty'] * 500
            else:
                ai['max_speed'] = ai['difficulty'] * 350

            # Update AI physics
            apply_car_physics(ai, dt, ai_accel, ai_steer)

            # Check boost collision
            for boost in self.track['boosts']:
                bx, by, bw, bh = boost
                if abs(ai['x'] - bx) < bw/2 and abs(ai['y'] - by) < bh/2:
                    ai['boost_timer'] = 2.0

            # Update AI lap timer
            self.ai_timers[i], ai_event = update_lap_progress(
                self.ai_timers[i],
                ai['x'], ai['y'],
                ai['prev_x'], ai['prev_y'],
                self.track['checkpoints'],
                max_laps=3
            )

            if ai_event == 'race_finished' and not self.race_finished:
                self.race_finished = True
                self.winner = f'AI Racer {{i+1}}'

        # Update camera to follow player
        self.camera_x = self.player['x'] - self.width / 2
        self.camera_y = self.player['y'] - self.height / 2

    def render(self, screen):
        """Render the game."""
        # Clear screen
        screen.fill((5, 5, 20))  # Dark space background

        # Render track
        render_track_circuit(screen, self.track, (self.camera_x, self.camera_y))

        # Render all cars
        all_cars = [(self.player, self.player['color'])] + [(ai, ai['color']) for ai in self.ai_racers]

        for car, color in all_cars:
            # Car position on screen
            screen_x = car['x'] - self.camera_x
            screen_y = car['y'] - self.camera_y

            # Draw car as rotated rectangle
            car_width = 30
            car_height = 50
            corners = get_car_corners(car, car_width, car_height)
            screen_corners = [(x - self.camera_x, y - self.camera_y) for x, y in corners]

            # Boost glow
            if car.get('boost_timer', 0) > 0:
                glow_color = (255, 150, 0)
                pygame.draw.polygon(screen, glow_color, screen_corners, 4)

            # Draw car
            pygame.draw.polygon(screen, color, screen_corners)
            pygame.draw.polygon(screen, (255, 255, 255), screen_corners, 2)

            # Direction indicator
            dir_x = screen_x + math.cos(car['angle']) * 30
            dir_y = screen_y + math.sin(car['angle']) * 30
            pygame.draw.line(screen, (255, 255, 255), (screen_x, screen_y), (dir_x, dir_y), 3)

        # HUD
        if self.font is None:
            return

        # Lap info
        lap_text = self.font_small.render(
            f"Lap: {{self.player_timer['current_lap']}}/3",
            True, (255, 255, 255)
        )
        screen.blit(lap_text, (20, 20))

        # Checkpoint progress
        checkpoint_text = self.font_small.render(
            f"Checkpoint: {{self.player_timer['checkpoint_index'] + 1}}/{{self.player_timer['num_checkpoints']}}",
            True, (200, 200, 200)
        )
        screen.blit(checkpoint_text, (20, 60))

        # Speed
        speed_text = self.font_small.render(
            f"Speed: {{int(abs(self.player['speed']))}}",
            True, (0, 255, 255)
        )
        screen.blit(speed_text, (20, 100))

        # Best lap
        if self.player_timer['best_lap']:
            best_text = self.font_small.render(
                f"Best: {{format_time(self.player_timer['best_lap'])}}",
                True, (255, 255, 0)
            )
            screen.blit(best_text, (self.width - 220, 20))

        # Boost indicator
        if self.player.get('boost_timer', 0) > 0:
            boost_text = self.font.render("BOOST!", True, (255, 150, 0))
            screen.blit(boost_text, (self.width // 2 - 80, 100))

        # Countdown
        if not self.race_started:
            if self.countdown > 0:
                countdown_text = self.font.render(str(self.countdown), True, (255, 255, 0))
            else:
                countdown_text = self.font.render("GO!", True, (0, 255, 0))

            text_rect = countdown_text.get_rect(center=(self.width // 2, self.height // 2))
            screen.blit(countdown_text, text_rect)

        # Race finished
        if self.race_finished:
            winner_text = self.font.render(f"Winner: {{self.winner}}", True, (255, 255, 0))
            time_text = self.font_small.render(
                f"Time: {{format_time(self.player_timer['total_time'])}}",
                True, (255, 255, 255)
            )
            restart_text = self.font_small.render("Press R to Restart", True, (200, 200, 200))

            screen.blit(winner_text, (self.width // 2 - 200, self.height // 2 - 50))
            screen.blit(time_text, (self.width // 2 - 150, self.height // 2 + 10))
            screen.blit(restart_text, (self.width // 2 - 180, self.height // 2 + 60))

        # Controls hint
        if not self.race_started or self.player_timer['current_lap'] == 1:
            controls_text = self.font_small.render(
                "Arrow Keys or WASD to drive",
                True, (150, 150, 150)
            )
            screen.blit(controls_text, (self.width // 2 - 200, self.height - 40))
'''

print('='*70)
print('CREATING VELOCITY CIRCUIT - TOP-DOWN NEON RACING GAME')
print('='*70)

# Step 1: Create utilities
print('\n[1/6] Creating racing_physics utility...')
racing_physics_data = {
    'utility_id': 'racing_physics',
    'code': racing_physics_code,
    'name': 'Racing Physics',
    'category': 'physics',
    'description': 'Car physics with acceleration, steering, drag, and drift mechanics for top-down racing games',
    'tags': ['racing', 'physics', 'car', 'vehicle'],
    'parameters': 'car (dict), dt (float), acceleration (-1 to 1), steering (-1 to 1)',
    'returns': 'Updated car dict with new position, angle, and speed',
    'use_cases': 'Top-down racing games, car simulations, vehicle physics',
    'version': '1.0.0',
    'author': 'Claude Code'
}

response = requests.post('http://localhost:5556/api/utilities', json=racing_physics_data)
result = response.json()
print(f"[{'OK' if result.get('success') else 'ERROR'}] Racing Physics: {result.get('message', result)}")

print('\n[2/6] Creating track_rendering utility...')
track_rendering_data = {
    'utility_id': 'track_rendering',
    'code': track_rendering_code,
    'name': 'Track Rendering',
    'category': 'rendering',
    'description': 'Render racing circuits with checkpoints, boost pads, and visual effects',
    'tags': ['racing', 'rendering', 'track', 'circuit'],
    'parameters': 'screen (Surface), track_data (dict), camera_offset (tuple)',
    'returns': 'None (renders to screen)',
    'use_cases': 'Racing games, track visualization, circuit design',
    'version': '1.0.0',
    'author': 'Claude Code'
}

response = requests.post('http://localhost:5556/api/utilities', json=track_rendering_data)
result = response.json()
print(f"[{'OK' if result.get('success') else 'ERROR'}] Track Rendering: {result.get('message', result)}")

print('\n[3/6] Creating lap_timing utility...')
lap_timing_data = {
    'utility_id': 'lap_timing',
    'code': lap_timing_code,
    'name': 'Lap Timing',
    'category': 'gameplay',
    'description': 'Track lap progress, validate checkpoint crossing, and time races',
    'tags': ['racing', 'timing', 'laps', 'checkpoints'],
    'parameters': 'timer (dict), car_pos (x,y), prev_pos (x,y), checkpoints (list)',
    'returns': 'Updated timer and event string',
    'use_cases': 'Racing games, time trials, checkpoint systems',
    'version': '1.0.0',
    'author': 'Claude Code'
}

response = requests.post('http://localhost:5556/api/utilities', json=lap_timing_data)
result = response.json()
print(f"[{'OK' if result.get('success') else 'ERROR'}] Lap Timing: {result.get('message', result)}")

print('\n[4/6] Creating ai_racer utility...')
ai_racer_data = {
    'utility_id': 'ai_racer',
    'code': ai_racer_code,
    'name': 'AI Racer',
    'category': 'ai',
    'description': 'AI racers that follow racing line with physics-based steering',
    'tags': ['racing', 'ai', 'pathfinding', 'opponent'],
    'parameters': 'ai (dict), dt (float)',
    'returns': 'Updated AI, acceleration, steering values',
    'use_cases': 'Racing game AI, computer opponents, racing line following',
    'version': '1.0.0',
    'author': 'Claude Code'
}

response = requests.post('http://localhost:5556/api/utilities', json=ai_racer_data)
result = response.json()
print(f"[{'OK' if result.get('success') else 'ERROR'}] AI Racer: {result.get('message', result)}")

# Step 2: Create the game
print('\n[5/6] Creating Velocity Circuit game...')
game_data = {
    'game_id': 'velocity_circuit',
    'code': game_code,
    'name': 'Velocity Circuit',
    'description': 'Top-down neon racing game with realistic physics, 3 AI opponents, lap timing, checkpoints, and boost power-ups. Features colorful neon aesthetics and competitive racing.',
    'version': '1.0.0',
    'author': 'Claude Code'
}

response = requests.post('http://localhost:5556/api/games', json=game_data)
result = response.json()

print('\n' + '='*70)
if result.get('success'):
    print('[SUCCESS] VELOCITY CIRCUIT GAME CREATED SUCCESSFULLY!')
    print('='*70)
    print(f"Game ID: {result.get('game_id')}")
    print(f"Message: {result.get('message')}")
    print(f"\nFeatures:")
    print("  - Top-down racing with realistic car physics")
    print("  - 3 AI opponents with racing line AI")
    print("  - 3-lap races with checkpoint validation")
    print("  - Boost power-ups scattered on track")
    print("  - Neon visual theme with colorful cars")
    print("  - Lap timing and best lap tracking")
    print("  - Camera follows player car")
    print(f"\nUtilities Used:")
    print("  - racing_physics: Car acceleration, steering, drag")
    print("  - track_rendering: Circuit visualization")
    print("  - lap_timing: Checkpoint and lap tracking")
    print("  - ai_racer: AI opponent pathfinding")
    print(f"\nTotal Code: {len(game_code)} characters")
else:
    print('[ERROR] FAILED TO CREATE GAME')
    print('='*70)
    print(json.dumps(result, indent=2))

print('\n[6/6] Testing game loading...')
load_response = requests.get('http://localhost:5556/api/games/velocity_circuit')
load_result = load_response.json()
if load_result.get('success'):
    print('[OK] Game successfully loaded from storage')
    print(f"     Name: {load_result['game']['name']}")
    print(f"     Version: {load_result['game']['version']}")
else:
    print('[ERROR] Failed to load game')

print('\n' + '='*70)
print('VELOCITY CIRCUIT CREATION COMPLETE!')
print('='*70)
