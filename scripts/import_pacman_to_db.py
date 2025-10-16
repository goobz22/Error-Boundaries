"""
Utility script to import the Pac-Man game into ChromaDB
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from engine.storage.game_storage import GameStorage


def import_pacman():
    """Import the Pac-Man game into ChromaDB."""
    print("Initializing GameStorage...")
    storage = GameStorage()

    print("Reading Pac-Man game file...")
    game_file = Path(__file__).parent / "game" / "pacman_game.py"

    with open(game_file, 'r', encoding='utf-8') as f:
        game_code = f.read()

    print(f"Game code loaded ({len(game_code)} characters)")

    # Define metadata
    metadata = {
        "name": "Pac-Man",
        "description": "Classic Pac-Man game with sector-based ghost AI. "
                      "Features intelligent ghosts that patrol sectors, pathfinding through "
                      "corridors, line-of-sight detection, and power pellets. Created by AI bots.",
        "version": "1.0.0",
        "author": "Claude Code (Data Bot + Rendering Bot + Mechanics Bot)",
        "genre": "Arcade",
        "grid_size": "28x31",
        "features": "Sector-based ghost AI, Pathfinding with BFS, Line-of-sight detection, Power pellets, Dynamic scaling, Animated Pac-Man mouth"
    }

    print("Saving game to ChromaDB...")
    success = storage.save_game(
        game_id="pacman",
        code=game_code,
        metadata=metadata
    )

    if success:
        print("[OK] Pac-Man game successfully imported to ChromaDB!")
        print(f"  Game ID: pacman")
        print(f"  Name: {metadata['name']}")
        print(f"  Version: {metadata['version']}")

        # Verify by loading it back
        print("\nVerifying import...")
        loaded = storage.load_game("pacman")
        if loaded:
            print("[OK] Game verified successfully!")
            print(f"  Code length: {len(loaded['code'])} characters")
            print(f"  Metadata keys: {list(loaded['metadata'].keys())}")
        else:
            print("[ERROR] Failed to verify game import!")
    else:
        print("[ERROR] Failed to import Pac-Man game!")

    # List all games
    print("\nAll games in database:")
    games = storage.list_games()
    for game in games:
        print(f"  - {game['id']}: {game.get('name', 'Unknown')}")

    print(f"\nTotal games in database: {storage.get_game_count()}")


if __name__ == "__main__":
    import_pacman()
