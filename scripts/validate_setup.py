"""
Setup validation script for Error Boundaries.

Checks that all modules can be imported and basic configuration is valid.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("Error Boundaries - Setup Validation")
print("=" * 60)
print()

errors = []
warnings = []

# Test 1: Check Python version
print("[1/10] Checking Python version...")
if sys.version_info < (3, 10):
    errors.append(f"Python 3.10+ required, found {sys.version}")
    print("  ERROR: Python version too old")
else:
    print(f"  OK: Python {sys.version_info.major}.{sys.version_info.minor}")

# Test 2: Import config
print("[2/10] Importing config...")
try:
    from config import Config
    print("  OK: Config imported")
except Exception as e:
    errors.append(f"Failed to import config: {e}")
    print(f"  ERROR: {e}")

# Test 3: Import engine core
print("[3/10] Importing engine core...")
try:
    from engine.core import GameEngine
    from engine.core.event_bus import EventBus
    print("  OK: Engine core imported")
except Exception as e:
    errors.append(f"Failed to import engine core: {e}")
    print(f"  ERROR: {e}")

# Test 4: Import ECS
print("[4/10] Importing ECS...")
try:
    from engine.ecs import World, System, Component, Transform, Health
    print("  OK: ECS imported")
except Exception as e:
    errors.append(f"Failed to import ECS: {e}")
    print(f"  ERROR: {e}")

# Test 5: Import boundaries
print("[5/10] Importing error boundaries...")
try:
    from engine.boundaries import ErrorBoundary, BoundaryRegistry, Contract, Validator
    print("  OK: Error boundaries imported")
except Exception as e:
    errors.append(f"Failed to import boundaries: {e}")
    print(f"  ERROR: {e}")

# Test 6: Import renderer
print("[6/10] Importing renderer...")
try:
    from engine.subsystems.rendering import PygameRenderer
    print("  OK: Renderer imported")
except Exception as e:
    errors.append(f"Failed to import renderer: {e}")
    print(f"  ERROR: {e}")

# Test 7: Import game systems
print("[7/10] Importing game systems...")
try:
    from game.systems import (
        InputSystem, AISystem, PhysicsSystem, GameplaySystem,
        QuestSystem, CombatSystem, InventorySystem, ProgressionSystem,
        BugFixingSystem, RenderingSystem, UISystem
    )
    print("  OK: All game systems imported")
except Exception as e:
    errors.append(f"Failed to import game systems: {e}")
    print(f"  ERROR: {e}")

# Test 8: Import entity factory
print("[8/10] Importing entity factory...")
try:
    from engine.gameplay.entity_factory import EntityFactory
    print("  OK: Entity factory imported")
except Exception as e:
    errors.append(f"Failed to import entity factory: {e}")
    print(f"  ERROR: {e}")

# Test 9: Check pygame
print("[9/10] Checking pygame...")
try:
    import pygame
    print(f"  OK: Pygame {pygame.version.ver} installed")
except ImportError:
    errors.append("Pygame not installed")
    print("  ERROR: Pygame not installed")

# Test 10: Check directories
print("[10/10] Checking directories...")
try:
    from config import Config
    Config.create_directories()

    required_dirs = [
        Config.ASSETS_DIR,
        Config.SPRITES_DIR,
        Config.DATA_DIR,
        Config.TEMPLATES_DIR,
        Config.SAVES_DIR,
    ]

    missing = []
    for directory in required_dirs:
        if not directory.exists():
            missing.append(str(directory))

    if missing:
        warnings.append(f"Missing directories: {', '.join(missing)}")
        print(f"  WARNING: {len(missing)} directories missing (will be created)")
    else:
        print("  OK: All directories present")
except Exception as e:
    errors.append(f"Failed to check directories: {e}")
    print(f"  ERROR: {e}")

# Summary
print()
print("=" * 60)
print("Validation Summary")
print("=" * 60)

if errors:
    print(f"\nERRORS ({len(errors)}):")
    for error in errors:
        print(f"  - {error}")

if warnings:
    print(f"\nWARNINGS ({len(warnings)}):")
    for warning in warnings:
        print(f"  - {warning}")

if not errors:
    print("\nAll validation checks PASSED!")
    print("\nYou can now run the game:")
    print("  python main.py")
    print("\nOr run the test:")
    print("  python test_basic.py")

    # Check API key
    try:
        from config import Config
        if not Config.ANTHROPIC_API_KEY:
            print("\nNOTE: ANTHROPIC_API_KEY not set")
            print("  - Copy .env.example to .env")
            print("  - Add your API key")
            print("  - Or run with --no-bots to disable AI")
    except:
        pass
else:
    print("\nSetup has ERRORS. Please fix them before running the game.")
    sys.exit(1)

print("=" * 60)
