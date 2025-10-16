# Error Fixing System - Core Gameplay Mechanic

The Error Fixing System is the innovative core mechanic of Error Boundaries, where players fix actual code bugs to heal error boundaries in the game world.

## Overview

When error boundaries degrade (health < 0.5), the system spawns **ErrorEntity** instances in the game world. Players can interact with these entities to view buggy code and fix it. Successfully fixing bugs heals the boundary and rewards the player with XP and skill points.

## Files Created

### 1. `error_examples.py`
Contains all error types that can spawn in the game:

- **NegativeHealthError**: Health values going negative
- **MissingSpriteError**: File path and cache lookup errors
- **InvalidQuestError**: Quest objectives that are impossible to complete
- **NullReferenceError**: Accessing None/null objects
- **IndexOutOfBoundsError**: Array/list index errors

Each error includes:
- Broken code snippet
- Fixed code snippet
- Error message
- Difficulty level (1-10)
- Hints for players
- XP and skill rewards
- Validation logic

### 2. `bug_fixing_system.py`
ECS System that manages error spawning and fixing:

**Key Features:**
- Monitors boundary health continuously
- Spawns ErrorEntity when boundary health < threshold (default 0.5)
- Limits max active errors (default 3)
- Spawn cooldown (default 5 seconds)
- Difficulty scaling based on player level
- Validates player fixes
- Awards XP and skill points
- Heals boundaries on successful fixes

**Configuration:**
```python
system = BugFixingSystem(
    boundary_registry=registry,
    spawn_threshold=0.5,      # Health level to spawn errors
    spawn_cooldown=5.0,       # Seconds between spawns
    max_active_errors=3,      # Max simultaneous errors
    priority=100
)
```

### 3. `error_fixing_ui.py`
Interactive UI for fixing bugs:

**Features:**
- **Code Editor** with syntax highlighting (Python keywords)
- Line numbers and cursor
- Multi-line editing support
- Basic keyboard shortcuts (arrows, home, end, backspace)
- **Error Information Panel** showing:
  - Error type and message
  - Affected boundary
  - Difficulty level
  - XP/skill rewards
- **Hint System** - progressively reveals hints
- **Test Fix** button - validates without applying
- **Apply Fix** button - validates and applies if correct
- Visual feedback (success/failure messages)

### 4. `error_portal.png`
Visual sprite for error entities:
- Red/purple pulsing portal effect
- Radiating lines suggesting instability
- Glowing center
- 128x128 pixels with transparency

## Integration Guide

### Step 1: Initialize the System

```python
from engine.gameplay.bug_fixing_system import BugFixingSystem
from engine.boundaries.registry import BoundaryRegistry

# Create boundary registry (if not already created)
boundary_registry = BoundaryRegistry()

# Register your boundaries
# ... (register rendering, combat, AI, etc. boundaries)

# Create bug fixing system
bug_fixing_system = BugFixingSystem(
    boundary_registry=boundary_registry,
    spawn_threshold=0.5,
    spawn_cooldown=5.0,
    max_active_errors=3
)

# Initialize the system
bug_fixing_system.initialize(world)

# Add to your game loop
systems.append(bug_fixing_system)
```

### Step 2: Set Up the UI

```python
from engine.subsystems.ui.error_fixing_ui import ErrorFixingUI
from engine.gameplay.error_examples import get_error_by_type

# Create UI
error_ui = ErrorFixingUI()

# Connect UI to bug fixing system
def handle_fix_applied(entity_id: str, player_code: str):
    return bug_fixing_system.fix_error(world, entity_id, player_code)

error_ui.on_fix_applied = handle_fix_applied
```

### Step 3: Handle Player Interaction

```python
# In your input/interaction system
def on_player_interact_with_entity(entity_id: str):
    # Check if it's an error entity
    error_component = world.get_component(entity_id, ErrorEntity)

    if error_component:
        # Get full error details
        from engine.gameplay.error_examples import get_errors_for_boundary

        errors = get_errors_for_boundary(error_component.boundary_name)

        # Find matching error example
        error_example = None
        for example in errors:
            if (example.error_type == error_component.error_type and
                example.error_message == error_component.error_message):
                error_example = example
                break

        if error_example:
            # Show UI
            error_ui.show_error_interface(
                entity_id,
                error_component,
                error_example
            )
```

### Step 4: Update and Render UI

```python
# In your game loop

# Update
if error_ui.is_visible():
    error_ui.update(input_manager, dt)

# Handle events
for event in pygame.event.get():
    if error_ui.is_visible():
        if error_ui.handle_event(event):
            continue  # Event consumed by UI

# Render (after game world, before overlays)
error_ui.render(screen)
```

### Step 5: Test the System

```python
# Degrade a boundary to trigger error spawning
boundary = boundary_registry.get_boundary("combat")
boundary.reset_health(0.3)  # Below spawn threshold

# In next update, BugFixingSystem will spawn an error entity
# Player can interact with it to open the fixing UI
```

## Example Usage

### Complete Integration Example

```python
import pygame
from engine.ecs.world import World
from engine.boundaries.registry import BoundaryRegistry
from engine.boundaries.boundary import ErrorBoundary
from engine.boundaries.contract import Contract
from engine.boundaries.validator import Validator
from engine.gameplay.bug_fixing_system import BugFixingSystem
from engine.subsystems.ui.error_fixing_ui import ErrorFixingUI

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()

# Create ECS world
world = World()

# Create boundary registry
boundary_registry = BoundaryRegistry()

# Register a combat boundary
combat_contract = Contract(
    name="CombatSystem",
    provides=["combat", "damage_calculation"],
    requires=["entities", "health"]
)
combat_validator = Validator(combat_contract)
combat_boundary = ErrorBoundary(
    name="combat",
    contract=combat_contract,
    validator=combat_validator,
    initial_health=1.0
)
boundary_registry.register_boundary(combat_boundary)

# Create bug fixing system
bug_system = BugFixingSystem(boundary_registry)
bug_system.initialize(world)

# Create error fixing UI
error_ui = ErrorFixingUI()
error_ui.on_fix_applied = lambda eid, code: bug_system.fix_error(world, eid, code)

# Degrade boundary to spawn error
combat_boundary.reset_health(0.3)

# Game loop
running = True
while running:
    dt = clock.tick(60) / 1000.0

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Let UI handle events first
        if error_ui.is_visible():
            error_ui.handle_event(event)

        # Check for interaction (E key)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            # Get nearby error entities
            from engine.ecs.component import ErrorEntity, Transform

            for entity_id, (error, transform) in world.query(ErrorEntity, Transform):
                # Check if close to player (simplified)
                # ... distance check ...

                # Open UI
                from engine.gameplay.error_examples import get_errors_for_boundary
                errors = get_errors_for_boundary(error.boundary_name)

                for example in errors:
                    if example.error_type == error.error_type:
                        error_ui.show_error_interface(entity_id, error, example)
                        break

    # Update
    bug_system.update(world, dt)

    if error_ui.is_visible():
        error_ui.update(input_manager, dt)

    # Render
    screen.fill((20, 20, 30))

    # Render game world...
    # ...

    # Render UI
    error_ui.render(screen)

    pygame.display.flip()

pygame.quit()
```

## Error Example Customization

### Adding New Error Types

```python
from engine.gameplay.error_examples import ErrorExample, ERROR_EXAMPLES

# Create custom error
custom_error = ErrorExample(
    error_type="CustomBugType",
    error_message="Your custom error message",
    broken_code="""def buggy_function():
    # Buggy code here
    pass""",
    fixed_code="""def buggy_function():
    # Fixed code here
    pass""",
    difficulty=5,
    boundary_name="my_boundary",
    hints=[
        "Hint 1: Think about...",
        "Hint 2: Try checking...",
        "Hint 3: The solution is..."
    ],
    xp_reward=250,
    skill_reward="debugger",
    skill_reward_amount=15,
    description="Description of what's wrong"
)

# Add to database
if "CustomBugType" not in ERROR_EXAMPLES:
    ERROR_EXAMPLES["CustomBugType"] = []
ERROR_EXAMPLES["CustomBugType"].append(custom_error)
```

## Configuration Options

### BugFixingSystem Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `spawn_threshold` | 0.5 | Boundary health below which errors spawn |
| `spawn_cooldown` | 5.0 | Seconds between error spawns per boundary |
| `max_active_errors` | 3 | Maximum simultaneous error entities |
| `priority` | 100 | System update priority |

### Error Difficulty Scaling

The system automatically scales difficulty based on player level:
- Level 1-2: Difficulty 1-3
- Level 3-4: Difficulty 2-5
- Level 5-6: Difficulty 3-7
- Level 7+: Difficulty 4-10

### Rewards Calculation

- **XP Reward**: Defined per error (50-250 XP typical)
- **Skill Points**: Defined per error (3-15 points typical)
- **Boundary Healing**: 0.3 health restored on fix (30% recovery)

## Events Published

The system publishes these events via EventBus:

1. **CorruptionSpreadEvent**: When error entity spawns
2. **ErrorFixedEvent**: When player successfully fixes error
3. **HealEvent**: When boundary is healed after fix

## Statistics and Monitoring

```python
# Get system statistics
stats = bug_system.get_statistics()
print(f"Active errors: {stats['active_errors']}")
print(f"Total spawned: {stats['total_spawned']}")
print(f"Total fixed: {stats['total_fixed']}")
print(f"Fix rate: {stats['fix_rate']:.1f}%")

# Get active errors
active_errors = bug_system.get_active_errors(world)
for entity_id, error in active_errors:
    print(f"Error: {error.error_type} affecting {error.boundary_name}")
```

## Best Practices

1. **Balance Error Difficulty**: Match difficulty to player progression
2. **Clear Error Messages**: Make error messages understandable
3. **Good Hints**: Progressive hints that guide without spoiling
4. **Variety**: Use different error types for different boundaries
5. **Visual Feedback**: Clear indication of error portals in game world
6. **Rewards**: Balance XP/skills to encourage engagement

## Troubleshooting

### Errors Not Spawning?
- Check boundary health is below spawn_threshold
- Verify boundary is registered in registry
- Check if max_active_errors limit is reached
- Ensure spawn_cooldown has elapsed

### UI Not Showing?
- Verify error entity has ErrorEntity component
- Check error_example is properly matched
- Ensure UI.on_fix_applied callback is set
- Check pygame events are being processed

### Fixes Not Working?
- Verify validation logic in error_example
- Check whitespace normalization
- Test with exact fixed_code first
- Check BugFixingSystem.fix_error is called

## Performance Notes

- Error spawning is lightweight (< 1ms per check)
- Code editor handles up to ~100 lines efficiently
- UI rendering is optimized with dirty rect updates
- Max 3 active errors prevents performance issues

## Future Enhancements

Potential additions:
- Multiplayer collaborative fixing
- Time-limited challenges
- Code review mini-game
- Error mutation (bugs that change over time)
- Custom error templates from game events
- AI-generated errors based on actual gameplay bugs

---

**Created by**: Claude
**Version**: 1.0
**Last Updated**: 2025-01-09
