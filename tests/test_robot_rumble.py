"""
Test Robot Rumble game initialization and state.
"""

from game.robot_rumble_game import RobotRumbleGame

# Create game
game = RobotRumbleGame()
game.reset()

print('=== ROBOT RUMBLE TEST ===')
print(f'State: {game.state}')
print(f'Wave: {game.wave}')
print(f'AI Robots: {len(game.ai_robots)}')
print(f'Projectiles: {len(game.projectiles)}')
print(f'Power Cores: {len(game.power_cores)}')
print(f'Hazards: {len(game.hazards)}')
print()

print('Player Stats:')
print(f'  Health: {game.player.health}/{game.player.max_health}')
print(f'  Energy: {game.player.energy}/{game.player.max_energy}')
print(f'  Position: ({game.player.x:.0f}, {game.player.y:.0f})')
print(f'  Weapons: {len(game.player.weapons)}')
print()

print('Weapons:')
for i, w in enumerate(game.player.weapons):
    print(f'  {i+1}. {w.weapon_type.value.upper()} - Damage: {w.damage}, Fire Rate: {w.fire_rate}s, Speed: {w.projectile_speed}')
print()

print('Hazards:')
for hazard in game.hazards[:4]:  # Show first 4
    print(f'  {hazard.type}: {hazard.width}x{hazard.height} at ({hazard.x:.0f}, {hazard.y:.0f})')
print(f'  ... and {len(game.hazards) - 4} more')
print()

print('Game ready to play!')
print()
print('To register with HTTP API:')
print('  python register_robot_rumble.py')
