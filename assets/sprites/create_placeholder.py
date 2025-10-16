"""
Create a basic placeholder sprite for the Error Boundaries game.

This script generates a simple 32x32 pixel sprite that can be used
as a fallback when other sprites are not found.
"""

import pygame
import sys

# Initialize Pygame
pygame.init()

# Create a 32x32 surface
size = 32
surface = pygame.Surface((size, size), pygame.SRCALPHA)

# Fill with transparent background
surface.fill((0, 0, 0, 0))

# Draw a magenta square with a black X (missing sprite indicator)
pygame.draw.rect(surface, (255, 0, 255, 255), (0, 0, size, size))
pygame.draw.line(surface, (0, 0, 0, 255), (0, 0), (size - 1, size - 1), 3)
pygame.draw.line(surface, (0, 0, 0, 255), (size - 1, 0), (0, size - 1), 3)

# Add a white border
pygame.draw.rect(surface, (255, 255, 255, 255), (0, 0, size, size), 2)

# Save the sprite
output_path = "placeholder.png"
pygame.image.save(surface, output_path)
print(f"Created placeholder sprite: {output_path}")

# Create a basic player sprite (32x32 blue square)
player_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
player_surface.fill((0, 0, 0, 0))
pygame.draw.rect(player_surface, (50, 150, 255, 255), (4, 4, 24, 24))
pygame.draw.rect(player_surface, (255, 255, 255, 255), (4, 4, 24, 24), 2)
# Add eyes
pygame.draw.circle(player_surface, (255, 255, 255, 255), (12, 14), 3)
pygame.draw.circle(player_surface, (255, 255, 255, 255), (20, 14), 3)
pygame.draw.circle(player_surface, (0, 0, 0, 255), (12, 14), 1)
pygame.draw.circle(player_surface, (0, 0, 0, 255), (20, 14), 1)
pygame.image.save(player_surface, "player.png")
print("Created player sprite: player.png")

# Create a basic error sprite (24x24 red circle with X)
error_surface = pygame.Surface((24, 24), pygame.SRCALPHA)
error_surface.fill((0, 0, 0, 0))
pygame.draw.circle(error_surface, (255, 50, 50, 255), (12, 12), 11)
pygame.draw.circle(error_surface, (200, 0, 0, 255), (12, 12), 11, 2)
pygame.draw.line(error_surface, (255, 255, 255, 255), (6, 6), (18, 18), 3)
pygame.draw.line(error_surface, (255, 255, 255, 255), (18, 6), (6, 18), 3)
pygame.image.save(error_surface, "error.png")
print("Created error sprite: error.png")

# Create a basic bullet sprite (8x8 yellow circle)
bullet_surface = pygame.Surface((8, 8), pygame.SRCALPHA)
bullet_surface.fill((0, 0, 0, 0))
pygame.draw.circle(bullet_surface, (255, 255, 100, 255), (4, 4), 3)
pygame.draw.circle(bullet_surface, (255, 255, 255, 255), (4, 4), 3, 1)
pygame.image.save(bullet_surface, "bullet.png")
print("Created bullet sprite: bullet.png")

# Create a particle sprite (4x4 white circle)
particle_surface = pygame.Surface((4, 4), pygame.SRCALPHA)
particle_surface.fill((0, 0, 0, 0))
pygame.draw.circle(particle_surface, (255, 255, 255, 255), (2, 2), 2)
pygame.image.save(particle_surface, "particle.png")
print("Created particle sprite: particle.png")

pygame.quit()
print("\nAll sprites created successfully!")
