#!/usr/bin/env python3
"""Generate error portal sprite using pygame."""

import pygame
import math

# Initialize pygame
pygame.init()

# Create surface
size = 128
surface = pygame.Surface((size, size), pygame.SRCALPHA)
surface.fill((0, 0, 0, 0))  # Transparent background

# Center point
center_x, center_y = size // 2, size // 2

# Draw pulsing circles (portal effect)
for i in range(5, 0, -1):
    radius = i * 12
    alpha = int(255 * (i / 5.0))
    # Red/purple gradient
    color = (min(255, 255 - i * 30), 50, min(255, 80 + i * 20), alpha)

    # Create temp surface for alpha blending
    temp_surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(temp_surf, color, (center_x, center_y), radius)
    surface.blit(temp_surf, (0, 0))

# Draw radiating lines
for angle in range(0, 360, 45):
    rad = math.radians(angle)
    x1 = int(center_x + math.cos(rad) * 20)
    y1 = int(center_y + math.sin(rad) * 20)
    x2 = int(center_x + math.cos(rad) * 55)
    y2 = int(center_y + math.sin(rad) * 55)
    pygame.draw.line(surface, (255, 100, 150, 200), (x1, y1), (x2, y2), 2)

# Add glowing center
pygame.draw.circle(surface, (255, 200, 255, 255), (center_x, center_y), 10)

# Save
pygame.image.save(surface, 'assets/sprites/error_portal.png')
print("Sprite created: assets/sprites/error_portal.png")

pygame.quit()
