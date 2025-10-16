import requests
import json

# Read the game code
with open(r'C:\Users\Matt-PC\Documents\Error Boundaries\game\block_cascade_game.py', 'r', encoding='utf-8') as f:
    game_code = f.read()

# Create the payload
payload = {
    "game_id": "block_cascade",
    "name": "Block Cascade",
    "description": "Classic Tetris-style falling blocks puzzle game! Rotate and move colorful tetrominoes to complete lines and score points. Features include ghost piece preview for easier placement, wall kick rotation system, DAS (Delayed Auto Shift) controls for smooth movement, increasing difficulty levels, hard drop and soft drop mechanics, and pause functionality. Clear lines to score points with bonus multipliers for Tetris (4 lines). Includes all 7 classic tetromino shapes with vibrant colors!",
    "author": "Claude Code",
    "version": "1.0.0",
    "tags": ["puzzle", "tetris", "arcade", "classic", "falling-blocks", "line-clear"],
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
