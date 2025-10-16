"""
Test script for Laser Guardian game.
Run this to play the game standalone.
"""

import pygame
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from game.laser_guardian_game import LaserGuardian


def main():
    """Run Laser Guardian."""
    # Initialize Pygame
    pygame.init()

    # Create window
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Laser Guardian")

    # Create game instance
    game = LaserGuardian()

    # Game clock
    clock = pygame.time.Clock()
    running = True

    # Key state tracking
    keys = {}

    print("\n" + "="*60)
    print("LASER GUARDIAN - Side-Scrolling Shoot 'Em Up")
    print("="*60)
    print("\nControls:")
    print("  WASD / Arrow Keys - Move ship")
    print("  SPACE - Fire lasers")
    print("  Q - Laser beam (when charged)")
    print("  R - Restart (when game over)")
    print("\nObjective:")
    print("  - Survive waves of enemies")
    print("  - Collect power-ups for weapon upgrades")
    print("  - Defeat the boss at the end of each level")
    print("  - Your shield recharges after not taking damage")
    print("\nGood luck, Guardian!")
    print("="*60 + "\n")

    # Main game loop
    while running:
        dt = clock.tick(60) / 1000.0  # Delta time in seconds

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                keys[event.key] = True
            elif event.type == pygame.KEYUP:
                keys[event.key] = False

        # Get mouse position
        mouse_pos = pygame.mouse.get_pos()

        # Update game
        game.update(dt, keys, mouse_pos)

        # Render game
        game.render(screen)

        # Update display
        pygame.display.flip()

    # Cleanup
    pygame.quit()
    print("\nThanks for playing Laser Guardian!")


if __name__ == "__main__":
    main()
