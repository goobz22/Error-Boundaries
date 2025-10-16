"""
Register Robot Rumble game with the game API server.
Run this after starting the game server.
"""

import requests
import json

# Game registration data
game_data = {
    "game_id": "robot_rumble",
    "module_path": "game.robot_rumble_game",
    "class_name": "RobotRumbleGame",
    "metadata": {
        "name": "Robot Rumble",
        "description": "Arena combat game with robots, weapons, and hazards",
        "author": "Claude Code"
    }
}

# API endpoint
url = "http://localhost:5556/api/games"

try:
    # Send registration request
    print(f"Registering game: {game_data['game_id']}")
    print(f"Module: {game_data['module_path']}")
    print(f"Class: {game_data['class_name']}")
    print()

    response = requests.post(url, json=game_data)

    if response.status_code == 200:
        result = response.json()
        print("SUCCESS!")
        print(json.dumps(result, indent=2))
    else:
        print(f"ERROR: {response.status_code}")
        print(response.text)

except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to game API server at http://localhost:5556")
    print("Make sure the game server is running first!")
except Exception as e:
    print(f"ERROR: {e}")
