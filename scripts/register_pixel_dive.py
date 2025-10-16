"""Register Pixel Dive game with MCP HTTP API"""

import requests
import json

# Read the game file
with open('game/pixel_dive_game.py', 'r') as f:
    game_code = f.read()

# Read utility files
with open('game/utils/swimming_physics.py', 'r') as f:
    swimming_code = f.read()

with open('game/utils/oxygen_system.py', 'r') as f:
    oxygen_code = f.read()

with open('game/utils/treasure_hunting.py', 'r') as f:
    treasure_code = f.read()

# Combine all code
full_code = f"""# Swimming Physics Utility
{swimming_code}

# Oxygen System Utility
{oxygen_code}

# Treasure Hunting Utility
{treasure_code}

# Main Game
{game_code}
"""

# Prepare game data
game_data = {
    "game_id": "pixel_dive",
    "code": full_code,
    "name": "Pixel Dive",
    "description": "Underwater adventure/shooter - Dive deep, collect treasures, shoot harpoons at sea creatures, manage oxygen. Ocean theme with blue water and colorful fish.",
    "version": "1.0.0",
    "author": "Claude Code"
}

# Send POST request
url = "http://localhost:5556/api/games"
try:
    response = requests.post(url, json=game_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

    if response.status_code == 200:
        print("\n✓ SUCCESS! Pixel Dive registered successfully!")
        print(f"✓ Game ID: pixel_dive")
        print(f"✓ Access at: http://localhost:5556/api/games/pixel_dive")
    else:
        print("\n✗ FAILED to register game")

except requests.exceptions.ConnectionError:
    print("✗ ERROR: Could not connect to API server at http://localhost:5556")
    print("  Make sure the MCP HTTP server is running")
except Exception as e:
    print(f"✗ ERROR: {e}")
