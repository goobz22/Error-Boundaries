import requests
import json

# Read the game code
with open(r'C:\Users\Matt-PC\Documents\Error Boundaries\game\starblast_squadron.py', 'r') as f:
    game_code = f.read()

# Create the payload
payload = {
    "game_id": "starblast_squadron",
    "name": "Starblast Squadron",
    "description": "Fast-paced horizontal side-scrolling space shooter! Control your ship with W/S or arrow keys and shoot with SPACE. Features auto-scrolling, enemy formations, boss battles every 3 waves, power-ups, and stunning blue/purple space theme. Survive waves of enemies and asteroids!",
    "author": "Claude Code via API",
    "version": "1.0.0",
    "tags": ["shooter", "space", "action", "arcade", "side-scroller", "boss-battle"],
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
