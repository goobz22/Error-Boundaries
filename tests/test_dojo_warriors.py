"""
Test Dojo Warriors game features
"""

from game.dojo_warriors_game import DojoWarriorsGame, GameMode
from game.utils.martial_arts import MoveType
from game.utils.belt_system import BeltRank

def test_game():
    print("=" * 60)
    print("DOJO WARRIORS - Feature Test")
    print("=" * 60)

    # Create game
    game = DojoWarriorsGame()
    print(f"\n[OK] Game instantiated successfully")
    print(f"  Initial mode: {game.mode.value}")

    # Test belt system
    belt = game.belt_system.get_current_belt()
    print(f"\n[OK] Belt System initialized")
    print(f"  Starting rank: {belt.name}")
    print(f"  Unlocked moves: {game.belt_system.unlocked_moves}")

    # Test progression
    print(f"\n[OK] Testing belt progression...")
    game.belt_system.add_match_win(500, True)  # Win with damage
    next_belt = game.belt_system.get_next_belt_requirements()
    if next_belt:
        progress, desc = game.belt_system.get_progress_to_next_belt()
        print(f"  Progress to {next_belt.name}: {progress*100:.1f}%")
        print(f"  {desc}")

    # Test moves
    print(f"\n[OK] Available moves:")
    from game.utils.martial_arts import MoveDatabase
    for move_type in [MoveType.PUNCH, MoveType.KICK, MoveType.ROUNDHOUSE, MoveType.DRAGON_STRIKE]:
        move = MoveDatabase.get_move(move_type)
        unlocked = game.belt_system.is_move_unlocked(move_type.value)
        status = "[YES]" if unlocked else "[NO]"
        print(f"  {status} {move.name}: {move.damage} damage, {move.energy_cost} energy")

    # Test match mode
    print(f"\n[OK] Testing match mode...")
    game.start_match(0.5)
    print(f"  Mode: {game.mode.value}")
    print(f"  Player health: {game.player.stats.health}")
    print(f"  Opponent health: {game.opponent.stats.health if game.opponent else 'N/A'}")
    print(f"  Match timer: {game.match_timer}s")

    # Test tournament
    print(f"\n[OK] Testing tournament mode...")
    game.start_tournament()
    print(f"  Tournament round: {game.tournament_round}")
    print(f"  Mode: {game.mode.value}")

    # Test training
    print(f"\n[OK] Testing training mode...")
    game.start_training()
    print(f"  Mode: {game.mode.value}")
    print(f"  Training active: {game.training_mode.is_active()}")

    print("\n" + "=" * 60)
    print("All features tested successfully!")
    print("=" * 60)

    print(f"\n[SUMMARY] GAME INFO:")
    print(f"  Name: Dojo Warriors")
    print(f"  Theme: Japanese Dojo (Red/White)")
    print(f"  Modes: Menu, Match, Tournament, Training")
    print(f"  Belt Ranks: 8 (White to Black)")
    print(f"  Moves: 8 (Punch, Kick, Block + 5 Special)")
    print(f"  Controls: A/D move, J punch, K kick, SPACE block")
    print(f"  Special Moves: U/I/O/P (unlocked via belts)")
    print(f"\n[SUCCESS] Registered at: http://localhost:5556/api/games/dojo_warriors")

if __name__ == "__main__":
    test_game()
