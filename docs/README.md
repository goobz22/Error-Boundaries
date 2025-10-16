# Error Boundaries - A Self-Improving RPG

A metaprogramming RPG where you play as a developer fixing bugs in a game that's actively being developed by AI agents.

## Overview

Error Boundaries is a unique RPG that combines traditional gameplay with meta-programming concepts. The game features:

- **Error Boundary System**: Each game subsystem (rendering, mechanics, story, data) is protected by error boundaries that track health and corruption
- **AI Bot System**: Multiple specialist AI bots (using Claude) work together to fix bugs and improve the game while you play
- **Debugging as Gameplay**: Bugs manifest as in-game enemies that you must debug to defeat
- **Self-Modification**: The game evolves and improves itself through AI-driven development
- **MCP Integration**: Model Context Protocol server allows external tools to interact with the game

## Features

- **ECS Architecture**: Entity-Component-System for flexible game logic
- **Multi-Agent AI**: Orchestrator bot coordinates specialist bots (rendering, mechanics, story, data, testing, assets)
- **Knowledge Base**: Vector database and knowledge graph for AI memory
- **Hot Reload**: Game systems can be modified and reloaded without restarting
- **Boundary Monitoring**: Real-time health tracking of all game subsystems

## Requirements

- Python 3.10+
- Windows/Linux/Mac
- Anthropic API key (for AI bots)

## Installation

1. **Clone the repository** (or extract the files)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

4. **Add your API keys to `.env`:**
   ```
   ANTHROPIC_API_KEY=your_key_here
   ```

5. **Create necessary directories:**
   ```bash
   python config.py
   ```

## Quick Start

### Run the game:
```bash
python main.py
```

### Run the test:
```bash
python test_basic.py
```

### Command line options:
```bash
python main.py --help

Options:
  --no-bots        Disable AI bot system
  --no-mcp         Disable MCP server
  --debug          Enable debug mode
  --fps FPS        Target FPS (default: 60)
  --width WIDTH    Window width (default: 1280)
  --height HEIGHT  Window height (default: 720)
  --fullscreen     Start in fullscreen mode
```

## Controls

- **WASD / Arrow Keys**: Move player
- **ESC**: Exit game
- **F1**: Toggle debug UI
- **P / Pause**: Pause/Resume game

## Project Structure

```
Error Boundaries/
├── engine/                  # Core game engine
│   ├── core/               # Core systems (ECS, events, engine)
│   ├── ecs/                # Entity-Component-System
│   ├── boundaries/         # Error boundary system
│   ├── subsystems/         # Rendering, audio, physics
│   └── gameplay/           # Entity factory, game logic
├── game/                   # Game-specific code
│   ├── systems/            # Game systems (input, AI, combat, etc.)
│   └── entities/           # Entity templates
├── bots/                   # AI bot system
│   ├── core/               # Orchestrator, task queue, communication
│   ├── knowledge/          # Knowledge base, embeddings, graph DB
│   └── tools/              # Engine API, MCP tools
├── assets/                 # Game assets
│   ├── sprites/            # Sprite images
│   ├── audio/              # Sound effects and music
│   └── fonts/              # Font files
├── data/                   # Game data
│   ├── templates/          # Entity templates (JSON)
│   ├── saves/              # Save files
│   └── knowledge/          # Knowledge base data
├── config.py               # Configuration management
├── main.py                 # Entry point
└── requirements.txt        # Python dependencies
```

## Architecture

### ECS (Entity-Component-System)

The game uses a pure ECS architecture:

- **Entities**: Unique IDs with components attached
- **Components**: Pure data structures (Transform, Health, Inventory, etc.)
- **Systems**: Logic that operates on entities with specific components

### Error Boundaries

Each game subsystem is wrapped in an error boundary that:

- Validates all changes against contracts
- Tracks health (0.0 - 1.0)
- Logs errors and violations
- Triggers AI bots when health degrades

### AI Bot System

- **Orchestrator Bot**: Receives high-level requests, decomposes into tasks
- **Specialist Bots**: Handle specific domains (rendering, mechanics, story, data, testing, assets)
- **Knowledge Base**: Vector database + knowledge graph for context
- **Task Queue**: Prioritized task management

### Systems (in execution order)

1. **InputSystem** (Priority 0): Process player input
2. **AISystem** (Priority 10): Update NPC/enemy AI
3. **PhysicsSystem** (Priority 20): Update positions, apply physics
4. **GameplaySystem** (Priority 30): Handle interactions
5. **QuestSystem** (Priority 40): Track quest progress
6. **CombatSystem** (Priority 50): Handle combat and damage
7. **InventorySystem** (Priority 60): Manage inventory
8. **ProgressionSystem** (Priority 70): Handle XP and leveling
9. **BugFixingSystem** (Priority 80): Debug error entities
10. **RenderingSystem** (Priority 90): Render all entities
11. **UISystem** (Priority 100): Draw UI overlays

## Development

### Running Tests

```bash
# Run basic test
python test_basic.py

# Run unit tests (requires pytest)
pytest tests/
```

### Adding New Components

1. Define component in `engine/ecs/component.py`:
   ```python
   @dataclass
   class MyComponent(Component):
       my_field: int = 0
   ```

2. Add to `__init__.py` exports

3. Register in entity factory if needed

### Adding New Systems

1. Create system in `game/systems/my_system.py`:
   ```python
   class MySystem(System):
       def __init__(self):
           super().__init__(priority=X)  # Choose priority

       def update(self, world: World, dt: float) -> None:
           # Implement system logic
           pass
   ```

2. Import and initialize in `engine/core/engine.py`

### Creating Entity Templates

Create JSON files in `data/templates/`:

```json
{
  "components": {
    "Transform": {
      "x": 0,
      "y": 0
    },
    "Renderable": {
      "sprite_path": "assets/sprites/my_entity.png",
      "layer": 5
    },
    "Health": {
      "current": 100,
      "maximum": 100
    }
  }
}
```

## Configuration

See `config.py` for all configuration options. Override with environment variables or command-line arguments.

## Troubleshooting

### "ANTHROPIC_API_KEY not set"
- Add your API key to `.env` file
- Or run with `--no-bots` to disable AI system

### "Failed to initialize renderer"
- Ensure pygame is installed: `pip install pygame`
- Check that your system supports OpenGL

### "Template directory does not exist"
- Run: `python config.py` to create directories
- Or manually create: `data/templates/`

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## Credits

- Built with Python, Pygame, and Anthropic's Claude
- ECS architecture inspired by modern game engines
- Error boundary concept from React and fault-tolerant systems
