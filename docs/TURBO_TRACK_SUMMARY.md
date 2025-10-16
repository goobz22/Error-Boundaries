# Turbo Track - Side-View Racing Game

## Summary

Successfully created "Turbo Track" - a complete side-view racing game with desert sunset theme for the Error Boundaries engine.

## Implementation Details

### 1. Utilities Created

**File:** `C:\Users\Matt-PC\Documents\Error Boundaries\game\utils\side_scrolling.py`

Created three main utility classes:

- **Track**: Manages side-scrolling track generation with procedural obstacles, boosts, and hazards
  - Dynamic chunk generation with difficulty scaling
  - Automatic cleanup of off-screen chunks
  - Supports obstacles (barriers), speed boosts, and hazards (oil slicks)

- **VehiclePhysics**: Handles vehicle physics for side-scrolling racing
  - Realistic acceleration and velocity
  - Jump mechanics with gravity
  - Boost system with duration tracking
  - Oil slip effects
  - Ground collision detection
  - Obstacle and pickup collision checking

- **Helper Functions**:
  - `generate_finish_line()`: Creates finish line at specified distance
  - `calculate_time_bonus()`: Calculates bonus points based on completion time

### 2. Main Game

**File:** `C:\Users\Matt-PC\Documents\Error Boundaries\game\turbo_track_game.py`

**TurboTrackGame** class with complete game loop:

#### Features Implemented:
- Side-scrolling race to the finish (8000 pixels)
- Jump over obstacles using SPACE/UP keys
- Collect speed boosts (golden pickups)
- Avoid hazards (oil slicks that cause slipping)
- Time trial mode with par time (60 seconds)
- Multiple vehicles to unlock (5 total)
- Dynamic difficulty scaling
- Particle effects system
- Score system with bonuses and penalties

#### Game States:
- **Menu**: Vehicle selection and game start
- **Racing**: Main gameplay
- **Finished**: Results screen with scoring

#### Desert Racing Theme:
- Sunset gradient sky (orange to yellow)
- Desert ground (tan/sand colors)
- Background elements: cacti, dunes, rocks with parallax scrolling
- Dust particle effects
- Warm color palette throughout

#### Vehicles:
1. Desert Runner (Red) - Balanced starter vehicle
2. Sand Speeder (Blue) - High speed, good acceleration
3. Dune Racer (Green) - Good handling
4. Canyon Cruiser (Purple) - Best handling
5. Sunset Streak (Orange) - Fastest, requires skill (unlockable)

Vehicles unlock by achieving score 800+ in races.

#### Scoring System:
- Base score: 1000 points
- Time bonus: +100 points per second under par time
- Boost collection: +50 points per boost
- Crash penalty: -100 points per crash
- Oil slick penalty: -25 points per slip

### 3. HTTP API Server

**File:** `C:\Users\Matt-PC\Documents\Error Boundaries\game\game_api_server.py`

Created a Flask-based HTTP API server for game registration on port **5557**.

#### Endpoints:

- `GET /health` - Health check
- `GET /api/status` - Server status and active game info
- `GET /api/games` - List all registered games
- `GET /api/games/<game_id>` - Get specific game details
- `POST /api/games` - Register a new game
- `POST /api/games/<game_id>/activate` - Activate a game
- `POST /api/games/<game_id>/deactivate` - Deactivate a game

#### Features:
- Game registry system with metadata
- Automatic module importing
- Game activation/deactivation
- Auto-activation when first game is registered
- Integration with ECS world (optional)
- CORS enabled for web access

### 4. Testing

**File:** `C:\Users\Matt-PC\Documents\Error Boundaries\test_turbo_track.py`

Comprehensive test suite that verifies:
- Server connectivity
- Game registration
- Game listing
- Game detail retrieval
- Status endpoint

## API Usage

### Register Turbo Track

```bash
POST http://localhost:5557/api/games
Content-Type: application/json

{
    "game_id": "turbo_track",
    "module_path": "game.turbo_track_game",
    "class_name": "TurboTrackGame",
    "metadata": {
        "name": "Turbo Track",
        "description": "Side-view racing game with desert sunset theme",
        "author": "Claude Code",
        "genre": "Racing"
    }
}
```

### Response

```json
{
    "success": true,
    "game_id": "turbo_track",
    "message": "Game 'turbo_track' registered successfully",
    "auto_activated": true
}
```

## Game Controls

- **SPACE** or **UP** - Jump
- **LEFT/RIGHT** (menu) - Select vehicle
- **SPACE** (menu) - Start race
- **R** (finish) - Return to menu
- **SPACE** (finish) - Race again

## Game Mechanics

### Physics
- Auto-acceleration (no manual acceleration needed)
- Gravity: 1200 px/s²
- Base speed: 300 px/s (varies by vehicle)
- Max speed: 600 px/s
- Jump power: 400 px/s upward velocity

### Track Elements
- **Obstacles**: Jump over these or crash (slow down significantly)
- **Speed Boosts**: Golden pickups that double speed for 2 seconds
- **Oil Slicks**: Dark hazards that cause slipping (halve speed for 1.5 seconds)
- **Finish Line**: Checkered pattern at 8000 pixels

### Progression
- Complete races to earn score
- Score 800+ to unlock next vehicle
- Each vehicle has different stats (speed, acceleration, handling)

## Testing Results

All tests passed successfully:

✓ Server running on port 5557
✓ Game registered successfully
✓ Game auto-activated
✓ Game details retrievable
✓ Game listed in registry

## Files Created

1. `game/utils/side_scrolling.py` - Side-scrolling utilities (Track, VehiclePhysics)
2. `game/turbo_track_game.py` - Main game implementation (TurboTrackGame)
3. `game/game_api_server.py` - HTTP API server for game registration
4. `test_turbo_track.py` - Test suite for game registration

## Technical Details

### Dependencies
- pygame (rendering and input)
- flask (HTTP API)
- flask-cors (CORS support)
- requests (testing)

### Architecture
- Follows Error Boundaries engine patterns
- Implements `update(dt, keys, mouse_pos)` and `render(screen)` methods
- Fully self-contained game with no external dependencies
- Modular design with reusable utilities

### Performance
- Efficient chunk-based track generation
- Particle system with lifetime management
- Smooth camera following with interpolation
- Dynamic background parallax scrolling
- Optimized collision detection

## Server Status

The Game API server is currently running on:
- **URL**: http://localhost:5557
- **Status**: Active
- **Games Registered**: 1 (Turbo Track)
- **Active Game**: turbo_track

## Next Steps

To play the game:
1. Ensure the game API server is running (currently active)
2. The game can be activated via the API
3. Integrate with the main Error Boundaries engine for rendering
4. The game instance is available via `registry.get_active_game()`

## Conclusion

Turbo Track is a complete, feature-rich side-view racing game with:
- Engaging gameplay mechanics
- Beautiful desert sunset aesthetic
- Progressive difficulty
- Vehicle unlocking system
- Comprehensive scoring system
- Full integration with HTTP API for game registration

The game successfully demonstrates the modular game architecture and can be registered and activated through the HTTP API on port 5557.
