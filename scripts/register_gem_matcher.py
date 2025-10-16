"""
Register Gem Matcher Deluxe with the game API
"""

import requests
import json

# Read the game file
with open('game/gem_matcher_game.py', 'r') as f:
    game_code = f.read()

# Also read match_detection utilities
with open('game/utils/match_detection.py', 'r') as f:
    utils_code = f.read()

# Combine code with import handling
full_code = utils_code + "\n\n" + game_code

# Game metadata
game_data = {
    "game_id": "gem_matcher",
    "name": "Gem Matcher Deluxe",
    "description": "A sparkly match-3 puzzle game with cascading effects and special gems. Swap adjacent gems to create matches of 3 or more. Match 4 creates bombs that clear 3x3 areas. Match 5+ creates lightning that clears entire rows/columns. Features combo system, particle effects, and level progression with score targets.",
    "version": "1.0.0",
    "author": "Claude Code",
    "code": full_code,
    "genre": "Puzzle",
    "features": "8x8 grid, Match-3 gameplay, Cascading effects, Bomb gems (4-match), Lightning gems (5-match), Combo system, Particle effects, Score targets",
    "grid_size": "8x8"
}

try:
    # Register the game
    response = requests.post(
        "http://localhost:5556/api/games",
        json=game_data,
        timeout=10
    )

    if response.status_code in [200, 201]:
        print("SUCCESS! Gem Matcher Deluxe registered with the API!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Registration failed. Status: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"Error: {e}")
