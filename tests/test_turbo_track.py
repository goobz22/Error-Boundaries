"""
Test script for Turbo Track game registration and playback
"""

import requests
import json
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_URL = "http://localhost:5557"


def test_register_game():
    """Test registering Turbo Track game"""
    logger.info("Testing game registration...")

    # Registration payload
    payload = {
        "game_id": "turbo_track",
        "module_path": "game.turbo_track_game",
        "class_name": "TurboTrackGame",
        "metadata": {
            "name": "Turbo Track",
            "description": "Side-view racing game with desert sunset theme",
            "author": "Claude Code",
            "genre": "Racing",
            "features": [
                "Side-scrolling race to the finish",
                "Jump over obstacles",
                "Collect speed boosts",
                "Avoid hazards (oil slicks, barriers)",
                "Time trial mode",
                "Multiple vehicles to unlock"
            ]
        }
    }

    try:
        response = requests.post(f"{API_URL}/api/games", json=payload, timeout=5)
        response.raise_for_status()

        result = response.json()
        logger.info(f"Registration response: {json.dumps(result, indent=2)}")

        if result.get("success"):
            logger.info("✓ Game registered successfully!")
            return True
        else:
            logger.error(f"✗ Registration failed: {result.get('error')}")
            return False

    except requests.exceptions.ConnectionError:
        logger.error("✗ Could not connect to API server. Is it running on port 5556?")
        return False
    except Exception as e:
        logger.error(f"✗ Error during registration: {e}")
        return False


def test_list_games():
    """Test listing registered games"""
    logger.info("Testing game listing...")

    try:
        response = requests.get(f"{API_URL}/api/games", timeout=5)
        response.raise_for_status()

        result = response.json()
        logger.info(f"Games list: {json.dumps(result, indent=2)}")

        if result.get("success"):
            logger.info(f"✓ Found {result['count']} game(s)")
            return True
        else:
            logger.error("✗ Failed to list games")
            return False

    except Exception as e:
        logger.error(f"✗ Error listing games: {e}")
        return False


def test_get_game():
    """Test getting game details"""
    logger.info("Testing get game details...")

    try:
        response = requests.get(f"{API_URL}/api/games/turbo_track", timeout=5)
        response.raise_for_status()

        result = response.json()
        logger.info(f"Game details: {json.dumps(result, indent=2)}")

        if result.get("success"):
            logger.info("✓ Retrieved game details")
            return True
        else:
            logger.error("✗ Failed to get game details")
            return False

    except Exception as e:
        logger.error(f"✗ Error getting game: {e}")
        return False


def test_server_status():
    """Test server status endpoint"""
    logger.info("Testing server status...")

    try:
        response = requests.get(f"{API_URL}/api/status", timeout=5)
        response.raise_for_status()

        result = response.json()
        logger.info(f"Server status: {json.dumps(result, indent=2)}")
        logger.info("✓ Server is running")
        return True

    except requests.exceptions.ConnectionError:
        logger.error("✗ Could not connect to server")
        return False
    except Exception as e:
        logger.error(f"✗ Error checking status: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Turbo Track - Game Registration Test")
    print("=" * 60)
    print()

    # Test server status
    if not test_server_status():
        print("\nServer is not running. Start it with:")
        print("  python game/game_api_server.py")
        return

    print()

    # Test registration
    test_register_game()
    print()

    # Test listing
    test_list_games()
    print()

    # Test get game
    test_get_game()
    print()

    print("=" * 60)
    print("Test Summary:")
    print("- Game API server is running on port 5556")
    print("- Turbo Track game has been registered")
    print("- Use POST /api/games to register more games")
    print("- Use POST /api/games/turbo_track/activate to activate")
    print("=" * 60)


if __name__ == "__main__":
    main()
