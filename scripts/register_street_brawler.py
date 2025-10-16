"""
Register Street Brawler Legends game via HTTP API
"""

import requests
import json

# Read the game code
with open(r"C:\Users\Matt-PC\Documents\Error Boundaries\game\street_brawler_game.py", "r") as f:
    game_code = f.read()

# Prepare the request
game_data = {
    "game_id": "street_brawler",
    "name": "Street Brawler Legends",
    "description": "Urban side-scrolling beat 'em up with combo system, enemy AI, special moves, and boss battles. Fight waves of thugs in gritty street environments.",
    "version": "1.0.0",
    "author": "Claude Code via HTTP API",
    "code": game_code
}

# Send the request
response = requests.post(
    "http://localhost:5556/api/games",
    json=game_data
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
