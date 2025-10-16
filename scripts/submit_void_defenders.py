import requests
import json

# Read the game code
with open(r'C:\Users\Matt-PC\Documents\Error Boundaries\game\void_defenders_game.py', 'r') as f:
    game_code = f.read()

# Create the payload
payload = {
    "game_id": "void_defenders",
    "name": "Void Defenders",
    "description": "Protect planets from invading ships in this circular defense game. Orbit around a green planet and shoot down red enemy ships attacking from all sides. Features wave-based gameplay, orbital mechanics, planet health, shield system, and upgrades between waves.",
    "author": "Claude Code",
    "version": "1.0.0",
    "tags": ["defense", "space", "orbital", "waves", "shooter", "arcade"],
    "code": game_code
}

# Submit to API
response = requests.post(
    'http://localhost:5556/api/games',
    headers={'Content-Type': 'application/json'},
    json=payload
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
