"""
Register Laser Guardian game with the game registry.
"""

import sys
from pathlib import Path
import json

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import chromadb
    from chromadb.config import Settings

    # Connect to games database
    client = chromadb.PersistentClient(
        path=str(Path(__file__).parent / "data" / "games_db"),
        settings=Settings(anonymized_telemetry=False)
    )

    # Get or create games collection
    collection = client.get_or_create_collection(
        name="games",
        metadata={"description": "Mini-games registry"}
    )

    # Game metadata
    game_data = {
        "game_id": "laser_guardian",
        "name": "Laser Guardian",
        "description": "Side-scrolling shoot 'em up with advanced laser weapons, shields, and epic boss battles. Features spread shots, laser beams, pulse lasers, rechargeable shields, and multi-phase boss fights with dynamic attack patterns.",
        "author": "Claude Code",
        "version": "1.0.0",
        "genre": "Shoot 'Em Up",
        "module_path": "game.laser_guardian_game",
        "class_name": "LaserGuardian",
        "features": "Laser weapons (spread, beam, pulse), Rechargeable shields, Boss phases, Power-ups, Particle effects, Screen shake, Auto-scrolling",
        "controls": "WASD/Arrows: Move, SPACE: Fire lasers, Q: Laser beam (when charged), R: Restart"
    }

    # Add to collection
    collection.add(
        ids=[game_data["game_id"]],
        documents=[game_data["description"]],
        metadatas=[game_data]
    )

    print(f"[OK] Successfully registered {game_data['name']} (ID: {game_data['game_id']})")
    print(f"  Description: {game_data['description'][:80]}...")
    print(f"  Module: {game_data['module_path']}.{game_data['class_name']}")

    # Verify registration
    results = collection.get(ids=[game_data["game_id"]])
    if results and results['ids']:
        print(f"[OK] Verified: Game is registered in ChromaDB")
    else:
        print(f"[WARN] Warning: Could not verify registration")

except ImportError:
    print("ChromaDB not available. Using direct HTTP API registration...")
    import requests

    game_data = {
        "game_id": "laser_guardian",
        "name": "Laser Guardian",
        "description": "Side-scrolling shoot 'em up with advanced laser weapons, shields, and epic boss battles",
        "author": "Claude Code",
        "version": "1.0.0",
        "module_path": "game.laser_guardian_game",
        "class_name": "LaserGuardian"
    }

    response = requests.post(
        "http://localhost:5556/api/games",
        json=game_data
    )

    if response.status_code == 200:
        print(f"[OK] Successfully registered {game_data['name']}")
    else:
        print(f"[ERROR] Failed to register: {response.text}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
