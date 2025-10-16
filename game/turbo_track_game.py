"""
Turbo Track - Side-view Racing Game
Desert racing theme with sunset colors
Created for Error Boundaries engine
"""

import pygame
import random
from typing import Dict, List, Tuple, Optional
from game.utils.side_scrolling import Track, VehiclePhysics


# Desert sunset color palette
DESERT_SKY_TOP = (255, 140, 60)  # Sunset orange
DESERT_SKY_BOTTOM = (255, 200, 120)  # Lighter orange/yellow
DESERT_GROUND = (210, 180, 140)  # Tan/sand
DESERT_DARK = (160, 130, 100)  # Dark sand
OBSTACLE_COLOR = (100, 80, 60)  # Dark brown
BOOST_COLOR = (255, 215, 0)  # Gold
HAZARD_COLOR = (40, 40, 40)  # Dark oil
VEHICLE_COLORS = [
    (220, 50, 50),   # Red
    (50, 150, 220),  # Blue
    (50, 200, 50),   # Green
    (200, 50, 200),  # Purple
    (255, 165, 0),   # Orange
]
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)

# Game constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600
GROUND_Y = 500
FINISH_DISTANCE = 8000  # Race distance
PAR_TIME = 60.0  # Par time in seconds


class Vehicle:
    """Unlockable vehicle with different stats"""

    def __init__(self, name: str, color: Tuple[int, int, int],
                 speed: float, acceleration: float, handling: float):
        self.name = name
        self.color = color
        self.base_speed = speed
        self.acceleration = acceleration
        self.handling = handling
        self.unlocked = False


class TurboTrackGame:
    """Main Turbo Track game controller"""

    def __init__(self):
        """Initialize game state"""
        # Game state
        self.state = "menu"  # menu, racing, finished, game_over
        self.distance_traveled = 0.0
        self.time_elapsed = 0.0
        self.score = 0
        self.crashes = 0
        self.boosts_collected = 0

        # Track and physics
        self.track = Track(GROUND_Y, chunk_width=800)
        self.vehicle = VehiclePhysics(100, GROUND_Y - 40)
        self.camera_x = 0.0

        # Generate initial chunks
        for i in range(3):
            chunk = self.track.generate_chunk()
            chunk['offset'] = i * self.track.chunk_width
            self.track.chunks.append(chunk)

        # Vehicles
        self.vehicles = [
            Vehicle("Desert Runner", VEHICLE_COLORS[0], 300, 1.0, 1.0),
            Vehicle("Sand Speeder", VEHICLE_COLORS[1], 350, 1.2, 0.9),
            Vehicle("Dune Racer", VEHICLE_COLORS[2], 320, 1.1, 1.1),
            Vehicle("Canyon Cruiser", VEHICLE_COLORS[3], 280, 0.9, 1.3),
            Vehicle("Sunset Streak", VEHICLE_COLORS[4], 400, 1.5, 0.8),
        ]
        self.vehicles[0].unlocked = True  # First vehicle unlocked
        self.current_vehicle_index = 0
        self.selected_vehicle_index = 0

        # Background elements (cacti, dunes)
        self.background_elements = self._generate_background()

        # Particle effects
        self.particles = []

        # Finish line
        self.finish_x = FINISH_DISTANCE
        self.finished = False
        self.finish_time = 0.0

    def _generate_background(self) -> List[dict]:
        """Generate background scenery elements"""
        elements = []

        # Generate cacti and dunes
        for i in range(50):
            x = random.randint(0, FINISH_DISTANCE + 1000)
            element_type = random.choice(['cactus', 'dune', 'rock'])
            size = random.randint(20, 60)

            elements.append({
                'type': element_type,
                'x': x,
                'y': GROUND_Y - size,
                'size': size,
                'parallax': random.uniform(0.3, 0.7)
            })

        return sorted(elements, key=lambda e: e['parallax'])

    def reset(self):
        """Reset game for new race"""
        self.state = "racing"
        self.distance_traveled = 0.0
        self.time_elapsed = 0.0
        self.score = 0
        self.crashes = 0
        self.boosts_collected = 0
        self.vehicle = VehiclePhysics(100, GROUND_Y - 40)
        self.camera_x = 0.0
        self.finished = False
        self.finish_time = 0.0

        # Reset track
        self.track = Track(GROUND_Y, chunk_width=800)
        for i in range(3):
            chunk = self.track.generate_chunk()
            chunk['offset'] = i * self.track.chunk_width
            self.track.chunks.append(chunk)

        # Apply vehicle stats
        current_vehicle = self.vehicles[self.current_vehicle_index]
        self.vehicle.base_speed = current_vehicle.base_speed
        self.particles.clear()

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
        elif self.state == "racing":
            self._update_racing(dt, keys)
        elif self.state == "finished":
            self._update_finished(dt, keys)

    def _update_menu(self, dt: float, keys: dict):
        """Update menu state"""
        # Vehicle selection
        if keys.get(pygame.K_LEFT) and not hasattr(self, '_left_pressed'):
            self._left_pressed = True
            self.selected_vehicle_index = (self.selected_vehicle_index - 1) % len(self.vehicles)
        elif not keys.get(pygame.K_LEFT):
            self._left_pressed = False

        if keys.get(pygame.K_RIGHT) and not hasattr(self, '_right_pressed'):
            self._right_pressed = True
            self.selected_vehicle_index = (self.selected_vehicle_index + 1) % len(self.vehicles)
        elif not keys.get(pygame.K_RIGHT):
            self._right_pressed = False

        # Start race
        if keys.get(pygame.K_SPACE):
            if self.vehicles[self.selected_vehicle_index].unlocked:
                self.current_vehicle_index = self.selected_vehicle_index
                self.reset()

    def _update_racing(self, dt: float, keys: dict):
        """Update racing state"""
        # Update time
        self.time_elapsed += dt

        # Handle input
        if keys.get(pygame.K_SPACE) or keys.get(pygame.K_UP):
            self.vehicle.jump()

        # Auto-accelerate
        self.vehicle.accelerate(dt)

        # Update vehicle physics
        self.vehicle.update(dt, ground_y=GROUND_Y)

        # Update camera (smooth follow)
        target_camera = self.vehicle.x - 200
        self.camera_x += (target_camera - self.camera_x) * 5.0 * dt

        # Update track
        difficulty = 1.0 + (self.distance_traveled / FINISH_DISTANCE) * 2.0
        self.track.scroll_offset = self.camera_x

        # Generate new chunks if needed
        if not self.track.chunks or self.track.chunks[-1]['offset'] < self.camera_x + 1600:
            offset = self.track.chunks[-1]['offset'] + self.track.chunk_width if self.track.chunks else 0
            chunk_data = self.track.generate_chunk(difficulty)
            chunk_data['offset'] = offset
            self.track.chunks.append(chunk_data)

        # Remove old chunks
        while self.track.chunks and self.track.chunks[0]['offset'] + self.track.chunk_width < self.camera_x - 800:
            self.track.chunks.pop(0)

        # Get visible elements
        visible = self.track.get_visible_elements(self.camera_x, SCREEN_WIDTH)

        # Check collisions
        self._check_collisions(visible)

        # Update distance
        self.distance_traveled = self.vehicle.x

        # Update particles
        self._update_particles(dt)

        # Generate dust particles
        if self.vehicle.on_ground and random.random() < 0.3:
            self._create_particle(
                self.vehicle.x - 20,
                self.vehicle.y + 40,
                (150, 130, 100),
                random.uniform(1.0, 2.0)
            )

        # Check finish
        if self.distance_traveled >= self.finish_x and not self.finished:
            self.finished = True
            self.finish_time = self.time_elapsed
            self.state = "finished"

            # Calculate score
            time_bonus = max(0, int((PAR_TIME - self.finish_time) * 100))
            crash_penalty = self.crashes * 50
            boost_bonus = self.boosts_collected * 20
            self.score = max(0, 1000 + time_bonus + boost_bonus - crash_penalty)

            # Unlock next vehicle if score is high enough
            next_index = self.current_vehicle_index + 1
            if next_index < len(self.vehicles) and self.score >= 800:
                self.vehicles[next_index].unlocked = True

    def _update_finished(self, dt: float, keys: dict):
        """Update finished state"""
        if keys.get(pygame.K_r):
            self.state = "menu"
        elif keys.get(pygame.K_SPACE):
            self.reset()

    def _check_collisions(self, visible: dict):
        """Check all collisions"""
        # Check obstacles
        for obstacle in visible['obstacles']:
            if self.vehicle.check_obstacle_collision(obstacle):
                # Crash!
                self.crashes += 1
                self.vehicle.vx *= 0.3  # Slow down significantly
                self.score = max(0, self.score - 100)

                # Create crash particles
                for _ in range(10):
                    self._create_particle(
                        self.vehicle.x + random.randint(-10, 10),
                        self.vehicle.y + random.randint(-10, 10),
                        (200, 100, 50),
                        random.uniform(1.5, 3.0)
                    )

        # Check boosts
        for boost in visible['boosts']:
            if self.vehicle.check_pickup_collision(boost):
                boost['collected'] = True
                self.vehicle.apply_boost()
                self.score += 50
                self.boosts_collected += 1

                # Create boost particles
                for _ in range(15):
                    self._create_particle(
                        boost['x'] + boost['width'] / 2,
                        boost['y'],
                        BOOST_COLOR,
                        random.uniform(1.0, 2.5)
                    )

        # Check hazards
        for hazard in visible['hazards']:
            if self.vehicle.check_pickup_collision(hazard):
                self.vehicle.apply_slip()
                self.score = max(0, self.score - 25)

    def _create_particle(self, x: float, y: float, color: Tuple[int, int, int], lifetime: float):
        """Create a particle effect"""
        self.particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-50, 50),
            'vy': random.uniform(-100, -50),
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
            particle['vy'] += 300 * dt  # Gravity

            if particle['lifetime'] <= 0:
                self.particles.remove(particle)

    def render(self, screen: pygame.Surface):
        """
        Render the game.

        Args:
            screen: Pygame surface to render to
        """
        screen_width, screen_height = screen.get_size()

        if self.state == "menu":
            self._render_menu(screen)
        elif self.state == "racing":
            self._render_racing(screen)
        elif self.state == "finished":
            self._render_finished(screen)

    def _render_menu(self, screen: pygame.Surface):
        """Render menu screen"""
        screen_width, screen_height = screen.get_size()

        # Gradient sky
        self._draw_gradient_sky(screen)

        # Title
        font_large = pygame.font.Font(None, 80)
        title = font_large.render("TURBO TRACK", True, WHITE)
        title_rect = title.get_rect(center=(screen_width // 2, 100))
        screen.blit(title, title_rect)

        # Subtitle
        font_medium = pygame.font.Font(None, 40)
        subtitle = font_medium.render("Desert Racing Championship", True, BOOST_COLOR)
        subtitle_rect = subtitle.get_rect(center=(screen_width // 2, 160))
        screen.blit(subtitle, subtitle_rect)

        # Vehicle selection
        y_offset = 250
        font_small = pygame.font.Font(None, 30)
        select_text = font_small.render("Select Vehicle: [LEFT/RIGHT]", True, WHITE)
        select_rect = select_text.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(select_text, select_rect)

        # Draw vehicles
        vehicle = self.vehicles[self.selected_vehicle_index]
        y_offset += 80

        # Vehicle preview
        vehicle_x = screen_width // 2 - 30
        vehicle_y = y_offset
        self._draw_vehicle(screen, vehicle_x, vehicle_y, vehicle.color, 0)

        # Vehicle info
        y_offset += 80
        name_text = font_medium.render(vehicle.name, True, vehicle.color if vehicle.unlocked else (100, 100, 100))
        name_rect = name_text.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(name_text, name_rect)

        # Stats
        y_offset += 50
        if vehicle.unlocked:
            stats = [
                f"Speed: {int(vehicle.base_speed)}",
                f"Acceleration: {vehicle.acceleration:.1f}x",
                f"Handling: {vehicle.handling:.1f}x"
            ]
            for i, stat in enumerate(stats):
                stat_text = font_small.render(stat, True, WHITE)
                stat_rect = stat_text.get_rect(center=(screen_width // 2, y_offset + i * 35))
                screen.blit(stat_text, stat_rect)
        else:
            locked_text = font_small.render("LOCKED - Score 800+ to unlock", True, (150, 150, 150))
            locked_rect = locked_text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(locked_text, locked_rect)

        # Start instruction
        y_offset = screen_height - 100
        if vehicle.unlocked:
            start_text = font_medium.render("Press SPACE to Start", True, BOOST_COLOR)
        else:
            start_text = font_medium.render("Select an unlocked vehicle", True, (150, 150, 150))
        start_rect = start_text.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(start_text, start_rect)

        # Controls
        controls = "Controls: SPACE/UP to Jump"
        controls_text = font_small.render(controls, True, WHITE)
        controls_rect = controls_text.get_rect(center=(screen_width // 2, screen_height - 50))
        screen.blit(controls_text, controls_rect)

    def _render_racing(self, screen: pygame.Surface):
        """Render racing screen"""
        screen_width, screen_height = screen.get_size()

        # Gradient sky
        self._draw_gradient_sky(screen)

        # Draw background elements
        for element in self.background_elements:
            screen_x = element['x'] - self.camera_x * element['parallax']
            if -100 <= screen_x <= screen_width + 100:
                self._draw_background_element(screen, element, screen_x)

        # Draw ground
        pygame.draw.rect(screen, DESERT_GROUND, (0, GROUND_Y, screen_width, screen_height - GROUND_Y))
        # Ground line
        pygame.draw.line(screen, DESERT_DARK, (0, GROUND_Y), (screen_width, GROUND_Y), 3)

        # Get visible elements
        visible = self.track.get_visible_elements(self.camera_x, screen_width)

        # Draw finish line if visible
        finish_screen_x = self.finish_x - self.camera_x
        if -50 <= finish_screen_x <= screen_width + 50:
            # Checkered pattern
            for i in range(0, 200, 20):
                color = WHITE if (i // 20) % 2 == 0 else BLACK
                pygame.draw.rect(screen, color, (finish_screen_x, GROUND_Y - i - 20, 20, 20))
                pygame.draw.rect(screen, BLACK if color == WHITE else WHITE,
                               (finish_screen_x + 20, GROUND_Y - i - 20, 20, 20))

        # Draw hazards (behind vehicle)
        for hazard in visible['hazards']:
            pygame.draw.ellipse(screen, HAZARD_COLOR,
                              (hazard['x'], hazard['y'], hazard['width'], hazard['height']))

        # Draw boosts
        for boost in visible['boosts']:
            # Glowing effect
            pygame.draw.rect(screen, BOOST_COLOR,
                           (boost['x'] - 2, boost['y'] - 2, boost['width'] + 4, boost['height'] + 4))
            pygame.draw.rect(screen, YELLOW,
                           (boost['x'], boost['y'], boost['width'], boost['height']))

        # Draw obstacles
        for obstacle in visible['obstacles']:
            # Shadow
            pygame.draw.rect(screen, DESERT_DARK,
                           (obstacle['x'] + 5, obstacle['y'] + obstacle['height'],
                            obstacle['width'], 5))
            # Obstacle
            pygame.draw.rect(screen, OBSTACLE_COLOR,
                           (obstacle['x'], obstacle['y'], obstacle['width'], obstacle['height']))
            # Highlight
            pygame.draw.rect(screen, (140, 110, 80),
                           (obstacle['x'], obstacle['y'], obstacle['width'], 5))

        # Draw particles
        for particle in self.particles:
            alpha = particle['lifetime'] / particle['max_lifetime']
            size = int(particle['size'] * alpha)
            if size > 0:
                screen_x = particle['x'] - self.camera_x
                color = tuple(int(c * alpha) for c in particle['color'])
                pygame.draw.circle(screen, color, (int(screen_x), int(particle['y'])), size)

        # Draw vehicle
        vehicle_screen_x = self.vehicle.x - self.camera_x
        current_vehicle = self.vehicles[self.current_vehicle_index]
        self._draw_vehicle(screen, vehicle_screen_x, self.vehicle.y, current_vehicle.color,
                          self.vehicle.boost_duration)

        # Draw UI
        self._draw_ui(screen)

    def _render_finished(self, screen: pygame.Surface):
        """Render finished screen"""
        screen_width, screen_height = screen.get_size()

        # Render final race state
        self._render_racing(screen)

        # Dark overlay
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Results
        font_large = pygame.font.Font(None, 70)
        font_medium = pygame.font.Font(None, 45)
        font_small = pygame.font.Font(None, 35)

        y_offset = 150

        # Title
        title = font_large.render("RACE COMPLETE!", True, BOOST_COLOR)
        title_rect = title.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(title, title_rect)

        y_offset += 100

        # Stats
        stats = [
            f"Time: {self.finish_time:.2f}s (Par: {PAR_TIME:.0f}s)",
            f"Crashes: {self.crashes}",
            f"Boosts Collected: {self.boosts_collected}",
            f"",
            f"FINAL SCORE: {self.score}"
        ]

        for stat in stats:
            if stat:
                color = BOOST_COLOR if "SCORE" in stat else WHITE
                font = font_medium if "SCORE" in stat else font_small
                stat_text = font.render(stat, True, color)
                stat_rect = stat_text.get_rect(center=(screen_width // 2, y_offset))
                screen.blit(stat_text, stat_rect)
            y_offset += 50

        # Unlock message
        next_index = self.current_vehicle_index + 1
        if next_index < len(self.vehicles) and self.vehicles[next_index].unlocked:
            y_offset += 30
            unlock_text = font_medium.render(f"NEW VEHICLE UNLOCKED: {self.vehicles[next_index].name}!",
                                            True, self.vehicles[next_index].color)
            unlock_rect = unlock_text.get_rect(center=(screen_width // 2, y_offset))
            screen.blit(unlock_text, unlock_rect)

        # Instructions
        y_offset = screen_height - 100
        retry_text = font_small.render("SPACE: Race Again  |  R: Main Menu", True, WHITE)
        retry_rect = retry_text.get_rect(center=(screen_width // 2, y_offset))
        screen.blit(retry_text, retry_rect)

    def _draw_gradient_sky(self, screen: pygame.Surface):
        """Draw gradient sky background"""
        screen_height = screen.get_height()
        for y in range(screen_height):
            # Interpolate between top and bottom colors
            ratio = y / screen_height
            color = (
                int(DESERT_SKY_TOP[0] * (1 - ratio) + DESERT_SKY_BOTTOM[0] * ratio),
                int(DESERT_SKY_TOP[1] * (1 - ratio) + DESERT_SKY_BOTTOM[1] * ratio),
                int(DESERT_SKY_TOP[2] * (1 - ratio) + DESERT_SKY_BOTTOM[2] * ratio)
            )
            pygame.draw.line(screen, color, (0, y), (screen.get_width(), y))

    def _draw_background_element(self, screen: pygame.Surface, element: dict, screen_x: float):
        """Draw background scenery element"""
        if element['type'] == 'cactus':
            # Simple cactus shape
            color = (100, 140, 80)
            # Main trunk
            trunk_width = element['size'] // 3
            pygame.draw.rect(screen, color,
                           (screen_x - trunk_width // 2, element['y'],
                            trunk_width, element['size']))
            # Arms
            arm_width = trunk_width // 2
            arm_height = element['size'] // 2
            pygame.draw.rect(screen, color,
                           (screen_x - trunk_width - arm_width, element['y'] + element['size'] // 3,
                            arm_width, arm_height))
            pygame.draw.rect(screen, color,
                           (screen_x + trunk_width, element['y'] + element['size'] // 2,
                            arm_width, arm_height))

        elif element['type'] == 'dune':
            # Sand dune
            color = (190, 160, 120)
            points = [
                (screen_x - element['size'], GROUND_Y),
                (screen_x, element['y']),
                (screen_x + element['size'], GROUND_Y)
            ]
            pygame.draw.polygon(screen, color, points)

        elif element['type'] == 'rock':
            # Rock
            color = (120, 100, 80)
            pygame.draw.ellipse(screen, color,
                              (screen_x - element['size'] // 2, element['y'],
                               element['size'], element['size'] // 2))

    def _draw_vehicle(self, screen: pygame.Surface, x: float, y: float,
                     color: Tuple[int, int, int], boost_time: float):
        """Draw vehicle sprite"""
        # Body
        body_rect = pygame.Rect(x, y, 60, 30)
        pygame.draw.rect(screen, color, body_rect)
        pygame.draw.rect(screen, BLACK, body_rect, 2)

        # Cabin
        cabin_rect = pygame.Rect(x + 15, y - 15, 30, 20)
        pygame.draw.rect(screen, color, cabin_rect)
        pygame.draw.rect(screen, BLACK, cabin_rect, 2)

        # Window
        window_color = (100, 180, 255)
        pygame.draw.rect(screen, window_color, (x + 20, y - 10, 20, 10))

        # Wheels
        wheel_color = BLACK
        pygame.draw.circle(screen, wheel_color, (int(x + 15), int(y + 35)), 8)
        pygame.draw.circle(screen, wheel_color, (int(x + 45), int(y + 35)), 8)
        pygame.draw.circle(screen, (80, 80, 80), (int(x + 15), int(y + 35)), 5)
        pygame.draw.circle(screen, (80, 80, 80), (int(x + 45), int(y + 35)), 5)

        # Boost effect
        if boost_time > 0:
            # Flame trail
            for i in range(3):
                flame_x = x - 10 - i * 15
                flame_y = y + 15 + random.randint(-5, 5)
                flame_size = 10 - i * 3
                flame_color = BOOST_COLOR if i % 2 == 0 else (255, 100, 0)
                pygame.draw.circle(screen, flame_color, (int(flame_x), int(flame_y)), flame_size)

    def _draw_ui(self, screen: pygame.Surface):
        """Draw UI overlay"""
        screen_width, screen_height = screen.get_size()
        font = pygame.font.Font(None, 32)

        # Distance
        distance_pct = min(100, (self.distance_traveled / self.finish_x) * 100)
        distance_text = font.render(f"Distance: {int(distance_pct)}%", True, WHITE)
        screen.blit(distance_text, (10, 10))

        # Time
        time_text = font.render(f"Time: {self.time_elapsed:.1f}s", True, WHITE)
        screen.blit(time_text, (10, 50))

        # Score
        score_text = font.render(f"Score: {self.score}", True, BOOST_COLOR)
        screen.blit(score_text, (10, 90))

        # Speed indicator
        speed_pct = min(100, (self.vehicle.vx / self.vehicle.max_speed) * 100)
        speed_text = font.render(f"Speed: {int(speed_pct)}%", True, WHITE)
        screen.blit(speed_text, (screen_width - 200, 10))

        # Boost indicator
        if self.vehicle.boost_duration > 0:
            boost_text = font.render("BOOST!", True, BOOST_COLOR)
            boost_rect = boost_text.get_rect(center=(screen_width // 2, 30))
            screen.blit(boost_text, boost_rect)

        # Slip indicator
        if self.vehicle.slipping:
            slip_text = font.render("SLIPPING!", True, (255, 100, 100))
            slip_rect = slip_text.get_rect(center=(screen_width // 2, 30))
            screen.blit(slip_text, slip_rect)

        # Progress bar
        bar_width = screen_width - 40
        bar_height = 20
        bar_x = 20
        bar_y = screen_height - 40
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
        progress_width = int(bar_width * (self.distance_traveled / self.finish_x))
        pygame.draw.rect(screen, BOOST_COLOR, (bar_x, bar_y, progress_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
