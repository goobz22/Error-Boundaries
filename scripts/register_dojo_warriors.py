"""Register Dojo Warriors game with the MCP HTTP API"""

import requests
import json

# Read the game code
with open('game/dojo_warriors_game.py', 'r', encoding='utf-8') as f:
    game_code = f.read()

# Prepare the registration payload
payload = {
    "game_id": "dojo_warriors",
    "code": game_code,
    "name": "Dojo Warriors",
    "description": "Martial arts action game - Fight opponents in a traditional Japanese dojo, learn moves (punch, kick, block), earn belts from white to black, build special move meter, and compete in tournament mode. Red/white Japanese theme.",
    "version": "1.0.0",
    "author": "Claude Code via HTTP API"
}

# Send POST request
url = "http://localhost:5556/api/games"
response = requests.post(url, json=payload)

print("Status Code:", response.status_code)
print("Response:", json.dumps(response.json(), indent=2))
