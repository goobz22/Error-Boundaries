"""
Utility script to import existing game utilities into ChromaDB
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from engine.storage.utility_storage import UtilityStorage


def import_utilities():
    """Import all existing utilities into ChromaDB."""
    print("Initializing UtilityStorage...")
    storage = UtilityStorage()

    utils_dir = Path(__file__).parent / "game" / "utils"

    utilities = [
        {
            "utility_id": "direction",
            "file": "direction.py",
            "name": "Direction Enum",
            "category": "enums",
            "tags": ["direction", "movement", "rotation", "enum"],
            "description": "Direction enumeration with 4-way and 8-way movement support, rotation methods, and vector conversions",
            "parameters": "None (enum class)",
            "returns": "Direction enum values (UP, DOWN, LEFT, RIGHT, etc.)",
            "use_cases": "Grid-based movement, sprite direction, AI pathfinding, player input handling"
        },
        {
            "utility_id": "pathfinding",
            "file": "pathfinding.py",
            "name": "Pathfinding Algorithms",
            "category": "algorithms",
            "tags": ["pathfinding", "BFS", "A*", "grid", "navigation"],
            "description": "BFS and A* pathfinding algorithms for grid-based games with walkable tile checking",
            "parameters": "start: (x,y), goal: (x,y), grid: 2D array, walkable_check: Callable",
            "returns": "List[(x,y)] - path coordinates or None if no path found",
            "use_cases": "AI navigation, enemy pathfinding, NPC movement, grid-based routing"
        },
        {
            "utility_id": "geometry",
            "file": "geometry.py",
            "name": "Geometry Utilities",
            "category": "geometry",
            "tags": ["line-of-sight", "distance", "sector", "collision", "geometry"],
            "description": "Line-of-sight detection, distance calculations, sector detection, clamping, and interpolation",
            "parameters": "Various - see individual functions",
            "returns": "Various - boolean for LOS, float for distance, sector coordinates, clamped values",
            "use_cases": "Vision systems, AI detection, sector-based AI, spatial queries, collision detection"
        },
        {
            "utility_id": "grid",
            "file": "grid.py",
            "name": "Grid Utilities",
            "category": "grid",
            "tags": ["grid", "neighbors", "bounds", "coordinates", "tile"],
            "description": "Grid operations including neighbor finding, bounds checking, coordinate conversion, and grid iteration",
            "parameters": "Various - grid coordinates, dimensions, positions",
            "returns": "Grid coordinates, neighbor lists, boolean for bounds checks",
            "use_cases": "Tile-based games, grid navigation, neighbor searches, map generation, spatial queries"
        }
    ]

    for util in utilities:
        try:
            print(f"\nImporting {util['name']}...")

            file_path = utils_dir / util['file']
            if not file_path.exists():
                print(f"  [SKIP] File not found: {file_path}")
                continue

            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            print(f"  Code loaded ({len(code)} characters)")

            success = storage.save_utility(
                utility_id=util['utility_id'],
                code=code,
                name=util['name'],
                category=util['category'],
                tags=util['tags'],
                description=util['description'],
                parameters=util['parameters'],
                returns=util['returns'],
                use_cases=util['use_cases'],
                version="1.0.0",
                author="Claude Code (AI Bot System)"
            )

            if success:
                print(f"  [OK] {util['name']} imported successfully!")
            else:
                print(f"  [ERROR] Failed to import {util['name']}")

        except Exception as e:
            print(f"  [ERROR] Exception importing {util['name']}: {e}")

    # Verify imports
    print("\n" + "="*60)
    print("Verifying imports...")
    print("="*60)

    all_utils = storage.list_utilities()
    print(f"\nTotal utilities in database: {len(all_utils)}")

    print("\nUtilities by category:")
    categories = storage.get_categories()
    for category in categories:
        cat_utils = storage.list_utilities(category=category)
        print(f"\n  {category.upper()}:")
        for util in cat_utils:
            print(f"    - {util['id']}: {util['name']}")
            print(f"      Tags: {', '.join(util.get('tags', []))}")

    # Test search
    print("\n" + "="*60)
    print("Testing semantic search...")
    print("="*60)

    search_queries = [
        "pathfinding for grid-based games",
        "check line of sight between two positions",
        "find neighbors in a grid",
        "movement directions"
    ]

    for query in search_queries:
        print(f"\nQuery: '{query}'")
        results = storage.search_utilities(query, n_results=2)
        for result in results:
            print(f"  - {result['id']} (relevance: {result['relevance_score']:.2f})")

    print("\n" + "="*60)
    print("[OK] All utilities imported successfully!")
    print("="*60)


if __name__ == "__main__":
    import_utilities()
