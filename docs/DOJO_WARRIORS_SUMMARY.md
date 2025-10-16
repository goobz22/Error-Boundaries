# Dojo Warriors - Martial Arts Action Game

**Status:** ✅ Complete and Registered
**Game ID:** `dojo_warriors`
**API Endpoint:** `http://localhost:5556/api/games/dojo_warriors`

## Overview

Dojo Warriors is a martial arts fighting game set in a traditional Japanese dojo with a red/white color theme. Players fight opponents in matches, learn different martial arts moves, earn belt ranks from white to black, and compete in tournament mode.

## Game Features

### 🥋 Core Gameplay
- **Fighting System:** Execute various martial arts moves including punch, kick, and special techniques
- **Block Mechanic:** Defensive blocking reduces damage and can counter attacks
- **Special Move Meter:** Build energy during combat to unleash powerful moves
- **AI Opponents:** Smart AI with adjustable difficulty that uses tactics and special moves

### 🎖️ Belt Progression System
- **8 Belt Ranks:** White → Yellow → Orange → Green → Blue → Purple → Brown → Black
- **Progression Requirements:** Win matches, deal damage, achieve perfect rounds
- **Move Unlocking:** Higher belts unlock more powerful techniques
- **Japanese Display:** Belt names shown in both English and Japanese (e.g., "白帯 White")

### 🎮 Game Modes

#### 1. Single Match
- One-on-one fight against AI opponent
- 90-second rounds
- Win by knockout or judges' decision

#### 2. Tournament Mode
- 5-round tournament with increasing difficulty
- Each round features a stronger opponent
- Win tournament to earn prestige and belts

#### 3. Training Mode
- Practice moves on training dummies
- Build stats and perfect techniques
- Timed exercises with scoring

## Martial Arts Moves

### Basic Moves
- **Straight Punch** (J key) - 10 damage, fast attack
- **Front Kick** (K key) - 15 damage, medium range
- **Defensive Block** (SPACE) - Reduce incoming damage by 67%

### Special Moves (Unlocked via Belt Progression)
- **Roundhouse Kick** (U key) - 25 damage, breaks guard [Yellow Belt]
- **Rising Uppercut** (I key) - 30 damage, strong knockback [Orange Belt]
- **Spinning Kick** (O key) - 35 damage, breaks guard [Green Belt]
- **Tiger Claw** (P key) - 45 damage, can counter [Blue Belt]
- **Dragon Strike** (P key) - 50 damage, ultimate move [Purple Belt]

## Resource Management

### Fighter Stats
- **Health (HP):** Player vitality, depleted by damage
- **Stamina (ST):** Used for moves, regenerates when not blocking
- **Energy (EN):** Special move meter, builds when dealing/taking damage

### Move Costs
- Basic moves: Low stamina cost, no energy
- Special moves: Higher stamina + energy cost
- Blocking: Minimal stamina drain, prevents energy gain

## Controls

### Movement
- **A/D Keys:** Move left/right
- **Arrow Keys:** Navigate menus

### Combat
- **J:** Punch
- **K:** Kick
- **SPACE:** Block
- **U:** Roundhouse (Yellow Belt+)
- **I:** Uppercut (Orange Belt+)
- **O:** Spinning Kick (Green Belt+)
- **P:** Dragon Strike/Tiger Claw (Purple/Blue Belt+)

### System
- **ENTER:** Select/Continue
- **ESC:** Exit training mode
- **UP/DOWN:** Menu navigation

## Visual Theme

### Japanese Dojo Aesthetic
- **Colors:** Red (敵 enemy), White (player), Beige (tatami mats), Dark Wood (walls)
- **Decorations:** Japanese kanji "道場" (dojo), tatami mat patterns
- **Belt Colors:** Authentic martial arts belt progression colors
- **Particle Effects:** Impact sparks, hit flashes, visual feedback

## Technical Implementation

### Utilities Created

#### 1. `game/utils/martial_arts.py`
- **MoveDatabase:** Repository of all martial arts moves
- **FighterStats:** Health, stamina, energy management
- **MartialArtsMove:** Move definitions with damage, speed, range, costs

#### 2. `game/utils/belt_system.py`
- **BeltSystem:** Progression tracking and unlocks
- **BeltRank Enum:** 8 belt levels from White to Black
- **BeltRequirements:** Win counts, damage thresholds, perfect rounds

#### 3. `game/utils/training_mode.py`
- **TrainingMode:** Exercise management system
- **TrainingTarget:** Practice dummies with health and hit tracking
- **TrainingExercise:** Timed drills with stat bonuses

### Existing Utilities Used
- **Collision System** (`engine/subsystems/physics/collision.py`) - Hit detection
- **Particle System** (`engine/subsystems/rendering/particle_system.py`) - Visual effects
- **Physics** - Movement and knockback calculations

## Game Files

### Main Game
- `C:\Users\Matt-PC\Documents\Error Boundaries\game\dojo_warriors_game.py`

### Utility Modules
- `C:\Users\Matt-PC\Documents\Error Boundaries\game\utils\martial_arts.py`
- `C:\Users\Matt-PC\Documents\Error Boundaries\game\utils\belt_system.py`
- `C:\Users\Matt-PC\Documents\Error Boundaries\game\utils\training_mode.py`

### Registration
- `C:\Users\Matt-PC\Documents\Error Boundaries\register_dojo_warriors.py`

## API Registration

Successfully registered with MCP HTTP API:
```bash
POST http://localhost:5556/api/games
```

Response:
```json
{
  "game_id": "dojo_warriors",
  "message": "Game 'Dojo Warriors' created successfully",
  "success": true
}
```

## Game Flow

1. **Menu** → Select mode (Match/Tournament/Training)
2. **Match Start** → Players face off in dojo
3. **Combat** → Execute moves, manage resources, strategic blocking
4. **Victory/Defeat** → Award belt progression or retry
5. **Belt Rank Up** → Unlock new moves and continue journey to Black Belt
6. **Tournament** → 5 rounds of increasing difficulty
7. **Master Rank** → Achieve Black Belt and complete all tournaments

## Key Features Summary

✅ **Complete Fighting System** with strikes, blocks, and special moves
✅ **Belt Progression** from White to Black with 8 ranks
✅ **3 Game Modes:** Single Match, Tournament, Training
✅ **8 Martial Arts Moves** with different properties and unlock requirements
✅ **Resource Management:** Health, Stamina, Energy systems
✅ **AI Opponent** with difficulty scaling and tactical behavior
✅ **Japanese Dojo Theme** with authentic aesthetics and kanji
✅ **Particle Effects** for hits, sparks, and visual feedback
✅ **Tournament Mode** with 5-round progressive difficulty
✅ **Perfect Round Tracking** for additional belt progression

## Future Enhancement Ideas

- Additional martial art styles (Karate, Kung Fu, Taekwondo)
- Multiple fighters with unique move sets
- Combo system for chaining moves
- More training exercises and mini-games
- Multiplayer local VS mode
- Replay system for epic matches
- Character customization
- More belt dans (1st degree to 10th degree black belt)
