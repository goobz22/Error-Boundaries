"""
Test script for Gem Matcher Deluxe game
Registers the game with the HTTP API and runs a simple test
"""

import pygame
import requests
import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from game.gem_matcher_game import GemMatcherGame


def test_game_standalone():
    """Test the game in standalone mode"""
    print("Testing Gem Matcher Deluxe in standalone mode...")

    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Gem Matcher Deluxe - Test")
    clock = pygame.time.Clock()

    game = GemMatcherGame()
    running = True

    print("Game initialized successfully!")
    print("Controls:")
    print("  - Click gems to select and swap adjacent gems")
    print("  - Match 3+ gems to score points")
    print("  - Match 4 creates a bomb (clears 3x3)")
    print("  - Match 5+ creates lightning (clears row/column)")
    print("  - Reach target score to win!")
    print("\nPress ESC to quit\n")

    frame_count = 0

    while running:
        dt = clock.tick(60) / 1000.0

        # Handle events
        mouse_pos = None
        keys = {}

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                keys[event.key] = True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    mouse_pos = pygame.mouse.get_pos()
                    game.handle_click(mouse_pos)

        # Get current mouse position
        current_mouse_pos = pygame.mouse.get_pos()

        # Update game
        game.update(dt, keys, current_mouse_pos)

        # Render game
        game.render(screen)

        # Display FPS
        if frame_count % 60 == 0:
            fps = clock.get_fps()
            pygame.display.set_caption(f"Gem Matcher Deluxe - FPS: {fps:.1f}")

        pygame.display.flip()
        frame_count += 1

    pygame.quit()
    print("\nGame test completed!")
    print(f"Final Score: {game.score}")
    print(f"Moves Left: {game.moves}")
    print(f"Game State: {'WIN' if game.win else 'GAME OVER' if game.game_over else 'IN PROGRESS'}")


def register_game_with_api():
    """Register the game with the HTTP API at port 5556"""
    print("\nAttempting to register game with HTTP API at http://localhost:5556...")

    try:
        # Test if API is available
        response = requests.get("http://localhost:5556/health", timeout=2)
        if response.status_code == 200:
            print("API server is running!")

        # Register the game
        game_data = {
            "game_id": "gem_matcher",
            "name": "Gem Matcher Deluxe",
            "description": "A sparkly match-3 puzzle game with cascading effects and special gems",
            "category": "puzzle",
            "features": [
                "8x8 grid of colorful gems",
                "Match-3 gameplay with swap mechanics",
                "Cascading gem effects",
                "Special gems: Bombs (4-match) and Lightning (5-match)",
                "Combo system for bonus points",
                "Level-based progression with score targets",
                "Particle effects and sparkly animations"
            ],
            "controls": {
                "mouse": "Click to select and swap gems",
                "keyboard": "ESC to quit"
            }
        }

        response = requests.post(
            "http://localhost:5556/api/games",
            json=game_data,
            timeout=5
        )

        if response.status_code == 200 or response.status_code == 201:
            print("Game successfully registered with API!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"Failed to register game. Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print("Could not connect to API server at http://localhost:5556")
        print("Make sure the API server is running on port 5556")
        return False
    except Exception as e:
        print(f"Error registering game: {e}")
        return False


def main():
    """Main test function"""
    print("=" * 60)
    print("Gem Matcher Deluxe - Test Suite")
    print("=" * 60)

    # Try to register with API first
    api_registered = register_game_with_api()

    if not api_registered:
        print("\nAPI registration failed, but you can still test standalone.")
        response = input("Run standalone test? (y/n): ")
        if response.lower() != 'y':
            return

    print("\nStarting standalone game test...")
    test_game_standalone()

    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
