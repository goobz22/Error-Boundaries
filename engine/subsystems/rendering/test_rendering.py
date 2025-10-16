"""
Test script for the rendering subsystem.

This demonstrates all the features of the rendering system including
sprites, camera, layers, and particles.
"""

import pygame
import sys
from pathlib import Path

# Add engine to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from engine.subsystems.rendering import (
    PygameRenderer,
    Camera,
    LayerManager,
    RenderLayer,
    ParticleSystem
)


def main():
    """Run the rendering system test."""
    print("Initializing Error Boundaries Rendering System Test...")

    # Create renderer
    renderer = PygameRenderer()
    if not renderer.initialize(1280, 720, "Error Boundaries - Rendering Test", False):
        print("Failed to initialize renderer!")
        return

    # Create camera
    camera = Camera(1280, 720, position=(0, 0), zoom=1.0)
    camera.set_bounds(-1000, 1000, -1000, 1000)

    # Create layer manager
    layer_manager = LayerManager()

    # Create particle system
    particle_system = ParticleSystem()

    # Test variables
    clock = pygame.time.Clock()
    running = True
    player_pos = [0.0, 0.0]
    player_speed = 200.0

    # Camera follows player
    camera.follow(player_pos, smoothness=0.15)

    print("\nControls:")
    print("  WASD - Move player")
    print("  Arrow Keys - Move camera")
    print("  Q/E - Zoom in/out")
    print("  SPACE - Spawn explosion")
    print("  R - Spawn error effect")
    print("  T - Create trail emitter")
    print("  ESC - Exit")
    print("\nRendering test started. Press ESC to exit.")

    # Create a trail emitter
    trail_emitter = None

    while running:
        dt = clock.tick(60) / 1000.0  # 60 FPS, convert to seconds

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    # Spawn explosion
                    particle_system.create_explosion(tuple(player_pos), 50)
                    print("Spawned explosion effect")
                elif event.key == pygame.K_r:
                    # Spawn error effect
                    particle_system.create_error_spawn(tuple(player_pos), 30)
                    print("Spawned error effect")
                elif event.key == pygame.K_t:
                    # Toggle trail
                    if trail_emitter and trail_emitter in particle_system.emitters:
                        particle_system.remove_emitter(trail_emitter)
                        trail_emitter = None
                        print("Removed trail emitter")
                    else:
                        trail_emitter = particle_system.create_trail(tuple(player_pos))
                        print("Created trail emitter")

        # Get keyboard state
        keys = pygame.key.get_pressed()

        # Player movement (WASD)
        if keys[pygame.K_w]:
            player_pos[1] -= player_speed * dt
        if keys[pygame.K_s]:
            player_pos[1] += player_speed * dt
        if keys[pygame.K_a]:
            player_pos[0] -= player_speed * dt
        if keys[pygame.K_d]:
            player_pos[0] += player_speed * dt

        # Camera movement (Arrow keys)
        if keys[pygame.K_UP]:
            camera.move(0, -200 * dt)
            camera.stop_following()
        if keys[pygame.K_DOWN]:
            camera.move(0, 200 * dt)
            camera.stop_following()
        if keys[pygame.K_LEFT]:
            camera.move(-200 * dt, 0)
            camera.stop_following()
        if keys[pygame.K_RIGHT]:
            camera.move(200 * dt, 0)
            camera.stop_following()

        # Zoom (Q/E)
        if keys[pygame.K_q]:
            camera.adjust_zoom(2.0 * dt)
        if keys[pygame.K_e]:
            camera.adjust_zoom(-2.0 * dt)

        # Update trail position if active
        if trail_emitter:
            trail_emitter.position = tuple(player_pos)

        # Update systems
        camera.update(dt)
        particle_system.update(dt)

        # Set camera for renderer
        renderer.set_camera(camera.get_position(), camera.get_zoom())

        # Clear screen
        renderer.clear((20, 20, 40, 255))

        # Draw grid (background layer)
        grid_spacing = 100
        bounds = camera.get_visible_bounds()
        start_x = int(bounds[0] // grid_spacing) * grid_spacing
        end_x = int(bounds[2] // grid_spacing + 1) * grid_spacing
        start_y = int(bounds[1] // grid_spacing) * grid_spacing
        end_y = int(bounds[3] // grid_spacing + 1) * grid_spacing

        for x in range(start_x, end_x, grid_spacing):
            for y in range(start_y, end_y, grid_spacing):
                renderer.draw_rect(
                    (x - 2, y - 2, 4, 4),
                    (60, 60, 80, 255),
                    filled=True
                )

        # Draw origin indicator
        renderer.draw_rect((-5, -50, 10, 100), (100, 100, 100, 255), filled=True)
        renderer.draw_rect((-50, -5, 100, 10), (100, 100, 100, 255), filled=True)

        # Draw player
        renderer.draw_sprite("player", tuple(player_pos), scale=(2.0, 2.0))

        # Draw some test sprites around the player
        for i in range(8):
            import math
            angle = (i / 8.0) * 360
            rad = math.radians(angle)
            offset_x = math.cos(rad) * 150
            offset_y = math.sin(rad) * 150
            pos = (player_pos[0] + offset_x, player_pos[1] + offset_y)
            renderer.draw_sprite("error", pos, rotation=angle)

        # Render particles
        def render_particle(particle):
            if particle.sprite_name:
                renderer.draw_sprite(
                    particle.sprite_name,
                    (particle.x, particle.y),
                    scale=(particle.size / 16.0, particle.size / 16.0),
                    tint=particle.color
                )
            else:
                # Draw as colored rectangle
                size = max(1, particle.size)
                renderer.draw_rect(
                    (particle.x - size / 2, particle.y - size / 2, size, size),
                    particle.color,
                    filled=True
                )

        particle_system.render(render_particle)

        # Draw UI (in screen space - set camera to identity)
        renderer.set_camera((0, 0), 1.0)

        # Draw FPS
        fps = clock.get_fps()
        renderer.draw_text(
            f"FPS: {fps:.1f}",
            (10, 10),
            font_size=20,
            color=(255, 255, 255, 255),
            align="left"
        )

        # Draw position
        renderer.draw_text(
            f"Player: ({player_pos[0]:.1f}, {player_pos[1]:.1f})",
            (10, 35),
            font_size=20,
            color=(255, 255, 255, 255),
            align="left"
        )

        # Draw camera info
        renderer.draw_text(
            f"Camera: ({camera.position[0]:.1f}, {camera.position[1]:.1f}) Zoom: {camera.zoom:.2f}",
            (10, 60),
            font_size=20,
            color=(255, 255, 255, 255),
            align="left"
        )

        # Draw particle count
        particle_count = particle_system.get_total_particle_count()
        renderer.draw_text(
            f"Particles: {particle_count}",
            (10, 85),
            font_size=20,
            color=(255, 255, 100, 255),
            align="left"
        )

        # Present frame
        renderer.present()

    # Cleanup
    renderer.shutdown()
    print("\nRendering test completed.")


if __name__ == "__main__":
    main()
