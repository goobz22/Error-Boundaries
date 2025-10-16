# Pixel Dive - Underwater Adventure/Shooter

## Game Overview
**Pixel Dive** is an underwater exploration and combat game with treasure hunting, oxygen management, and creature encounters. Dive deep into the ocean, collect valuable treasures, shoot harpoons at hostile sea creatures, and upgrade your diving suit.

**API Endpoint:** `http://localhost:5556/api/games/pixel_dive`

## Features

### Core Gameplay
- **Swimming Physics** - Smooth 8-directional underwater movement with buoyancy and water resistance
- **Oxygen System** - Manage oxygen levels; drain faster at deeper depths, refill at surface
- **Treasure Hunting** - Collect coins, gems, pearls, chests, and rare artifacts
- **Combat** - Shoot harpoons at hostile sea creatures (sharks, jellyfish)
- **Depth-Based Difficulty** - Deeper levels have more danger and valuable treasures
- **Diving Upgrades** - Purchase suit improvements with collected coins

### Sea Creatures
- **Fish** - Peaceful creatures swimming in patterns (orange, yellow, blue variants)
- **Sharks** - Hostile predators that chase the player (20 damage)
- **Jellyfish** - Floating hostile creatures at deeper levels (10 damage)

### Treasure Types
- **Coin** - Common, 10 points
- **Gem** - Uncommon, 50 points
- **Pearl** - Rare, 100 points
- **Chest** - Very rare, 200 points
- **Artifact** - Ultra rare, 500 points (more common at greater depths)

### Game States
1. **Menu** - View stats, start diving, visit shop
2. **Diving** - Main gameplay - explore, collect, combat
3. **Shop** - Purchase upgrades at the surface
4. **Game Over** - Out of oxygen, display final stats

## Technical Implementation

### Utilities Created

#### 1. **Swimming Physics** (`game/utils/swimming_physics.py`)
- 8-directional underwater movement
- Water resistance and drag
- Buoyancy force (upward push)
- Surface/underwater state management
- Depth tracking and limits

#### 2. **Oxygen System** (`game/utils/oxygen_system.py`)
- Oxygen drain rate (faster at depth)
- Oxygen refill at surface
- Low oxygen warnings
- Upgrade capacity and efficiency

#### 3. **Treasure Hunting** (`game/utils/treasure_hunting.py`)
- Procedural treasure spawning
- Depth-based rarity distribution
- Treasure animation (bobbing)
- Collection detection
- Multiple treasure types with values

### Game Structure

**Main Game File:** `game/pixel_dive_game.py`

**Key Classes:**
- `PixelDiveGame` - Main game controller
- `Harpoon` - Projectile weapon
- `SeaCreature` - AI-driven creatures (hostile/neutral)
- `DivingUpgrade` - Shop upgrade items

## Color Palette (Ocean Theme)

- **Water Gradient:**
  - Surface: Light Blue `(180, 220, 255)`
  - Medium: Medium Blue `(30, 100, 180)`
  - Deep: Deep Blue `(10, 50, 100)`

- **Environment:**
  - Sand/Ocean Floor: `(210, 180, 140)`
  - Coral Pink: `(255, 127, 80)`
  - Coral Purple: `(138, 43, 226)`

- **Creatures:**
  - Fish Orange: `(255, 140, 0)`
  - Fish Yellow: `(255, 215, 0)`
  - Fish Blue: `(0, 191, 255)`
  - Shark: Gray `(100, 100, 120)`
  - Jellyfish: Purple `(200, 150, 255)`

## Controls

### Diving Mode
- **WASD / Arrow Keys** - Swim in 8 directions (up, down, left, right, diagonals)
- **SPACE** - Shoot harpoon (aims toward mouse cursor)
- **E** - Enter shop (only at surface)

### Menu
- **SPACE** - Start diving
- **S** - Visit shop

### Shop
- **SPACE** - Continue diving
- **ESC** - Return to main menu

### Game Over
- **R** - Return to menu

## Game Mechanics

### Swimming
- Underwater: 8-directional movement with acceleration
- Water resistance provides realistic drag
- Buoyancy force pushes player upward
- Surface: Basic gravity physics

### Oxygen Management
- Drains while underwater (8 oxygen/sec base rate)
- Drain rate increases with depth (up to 1.5x at max depth)
- Refills at surface (30 oxygen/sec)
- Low oxygen warning at 25%
- Health drains when oxygen depleted

### Combat
- Harpoons shoot toward mouse position
- Harpoon speed: 400 px/sec
- Cooldown: 0.5 seconds
- Creatures have health bars when damaged
- Score: +50 per creature defeated
- Coins: +10 per creature defeated

### Treasure Collection
- Auto-collect within 40 pixel radius
- Score increases by treasure value
- Coins = treasure value / 10
- Particle effects on collection
- Bobbing animation for visibility

### Depth System
- Surface: 100px
- Max Depth: 2000px (ocean floor)
- Deeper treasures are more valuable
- More hostile creatures at depth
- Oxygen drains faster at depth

## Upgrades Available

1. **Oxygen Tank +** (100 coins) - Increase oxygen capacity
2. **Efficient Lungs** (150 coins) - Reduce oxygen consumption
3. **Reinforced Suit** (200 coins) - Increase max health
4. **Power Harpoon** (250 coins) - Faster harpoon reload
5. **Speed Fins** (180 coins) - Swim faster

## Scoring System

- **Treasure Collection** - Points based on treasure type
- **Combat** - 50 points per creature defeated
- **Survival** - Longer dives earn more coins for upgrades
- **Depth Bonus** - Rarer treasures at greater depths

## World Parameters

- **World Width:** 3000 pixels
- **Max Depth:** 2000 pixels
- **Screen Size:** 1200x800
- **Camera:** Smooth follow (lerp factor: 5.0)
- **Creature Count:** 15 fish + 5 jellyfish
- **Treasure Count:** 60 items per dive

## Visual Effects

### Particle Systems
- **Bubble Trail** - Rising air bubbles while swimming
- **Treasure Collection** - Colorful particle burst
- **Creature Death** - Particle explosion in creature color
- **Crash Effects** - Debris particles

### Background Elements
- **Coral Reef** - 40 procedural coral formations at ocean floor
- **Ocean Gradient** - Dynamic color based on depth
- **Water Surface** - White line indicator
- **Sandy Floor** - Tan colored ocean bottom

### UI Elements
- **Oxygen Bar** - Color-coded (green > yellow > red)
- **Health Bar** - Color-coded status indicator
- **Depth Meter** - Shows current depth in meters
- **Score Display** - Top right corner
- **Coins Display** - Currency counter
- **Warning Messages** - Low oxygen alert

## API Registration

The game has been registered with the MCP HTTP API server:

```bash
POST http://localhost:5556/api/games
{
  "game_id": "pixel_dive",
  "code": "[Full game code including utilities]",
  "name": "Pixel Dive",
  "description": "Underwater adventure/shooter - Dive deep, collect treasures, shoot harpoons at sea creatures, manage oxygen",
  "version": "1.0.0",
  "author": "Claude Code"
}
```

### Access Game
```bash
# Get game details
curl http://localhost:5556/api/games/pixel_dive

# List all games
curl http://localhost:5556/api/games
```

## Files Created

1. **`game/pixel_dive_game.py`** - Main game implementation (820 lines)
2. **`game/utils/swimming_physics.py`** - Underwater movement physics (92 lines)
3. **`game/utils/oxygen_system.py`** - Oxygen management system (58 lines)
4. **`game/utils/treasure_hunting.py`** - Treasure spawning and collection (122 lines)
5. **`register_pixel_dive.py`** - API registration script (63 lines)

**Total Lines of Code:** ~1,155 lines

## Game Loop

### Update Cycle (60 FPS)
1. Process input (keyboard + mouse)
2. Update player swimming physics
3. Update oxygen based on depth
4. Update camera position (smooth follow)
5. Update harpoons and check hits
6. Update sea creatures (AI + physics)
7. Check treasure collection
8. Update particle effects
9. Check game over conditions

### Render Cycle
1. Draw ocean gradient (depth-based)
2. Draw water surface line
3. Draw ocean floor
4. Draw background coral
5. Draw treasures with bobbing animation
6. Draw sea creatures
7. Draw harpoons
8. Draw particle effects
9. Draw player diver
10. Draw UI overlays

## Summary

**Pixel Dive** successfully combines exploration, resource management, and combat in an underwater setting. The game features:

- ✅ **Swimming physics** with buoyancy and water resistance
- ✅ **Oxygen system** with depth-based drain rates
- ✅ **Treasure hunting** with 5 treasure types and depth-based spawning
- ✅ **Combat system** with harpoon shooting and hostile creatures
- ✅ **Upgrade system** for diving suit improvements
- ✅ **Ocean theme** with blue gradient waters and colorful sea life
- ✅ **Particle effects** for bubbles, collection, and combat
- ✅ **Complete game states** (menu, diving, shop, game over)

The game has been successfully registered with the API at:
**`http://localhost:5556/api/games/pixel_dive`**
