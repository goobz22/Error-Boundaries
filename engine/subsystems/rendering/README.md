# Error Boundaries Rendering Subsystem

A complete, production-ready 2D rendering system built on Pygame for the Error Boundaries game engine.

## Features

- **Abstract Renderer Interface** - Easily swap rendering backends
- **Pygame Implementation** - Fast, hardware-accelerated rendering
- **Sprite Management** - Efficient caching and loading
- **Camera System** - Smooth following, zoom, shake effects
- **Layer Management** - Z-ordering with automatic sorting
- **Particle System** - Rich particle effects with presets
- **60 FPS Performance** - Optimized for smooth gameplay

## Architecture

```
rendering/
├── renderer.py           - Abstract renderer interface
├── pygame_renderer.py    - Pygame implementation
├── sprite_manager.py     - Sprite loading and caching
├── camera.py            - 2D camera with transformations
├── layer_manager.py     - Z-ordering and layer management
├── particle_system.py   - Particle effects system
└── test_rendering.py    - Interactive test demo
```

## Quick Start

### Basic Usage

```python
from engine.subsystems.rendering import PygameRenderer, Camera

# Initialize renderer
renderer = PygameRenderer()
renderer.initialize(1280, 720, "My Game")

# Create camera
camera = Camera(1280, 720)

# Main game loop
while running:
    # Set camera
    renderer.set_camera(camera.get_position(), camera.get_zoom())

    # Clear screen
    renderer.clear((0, 0, 0, 255))

    # Draw sprites
    renderer.draw_sprite("player", (100, 100))

    # Present frame
    renderer.present()

# Cleanup
renderer.shutdown()
```

### Sprite Management

```python
from engine.subsystems.rendering import SpriteManager

# Sprite manager is automatically created by PygameRenderer
# But you can also use it standalone:

manager = SpriteManager()

# Load individual sprite
sprite = manager.load_sprite("player.png")

# Load sprite sheet
manager.load_sprite_sheet(
    sheet_name="enemies",
    sheet_path="enemies_sheet.png",
    sprite_width=32,
    sprite_height=32,
    sprite_names=["slime", "bat", "ghost"]
)

# Get sprite
sprite = manager.get_sprite("player")
```

### Camera System

```python
from engine.subsystems.rendering import Camera

# Create camera
camera = Camera(1280, 720, position=(0, 0), zoom=1.0)

# Set bounds
camera.set_bounds(min_x=0, max_x=2000, min_y=0, max_y=2000)

# Follow target
camera.follow(player_position, smoothness=0.15)

# Update camera (in game loop)
camera.update(dt)

# Camera shake
camera.shake(amount=10.0, decay=0.9)

# Coordinate conversion
screen_pos = camera.world_to_screen((100, 100))
world_pos = camera.screen_to_world((400, 300))

# Check visibility
if camera.is_visible(entity_pos):
    # Draw entity
    pass
```

### Layer Management

```python
from engine.subsystems.rendering import LayerManager, RenderLayer

# Create layer manager
layer_manager = LayerManager()

# Add renderables
layer_manager.add(
    render_func=lambda: renderer.draw_sprite("player", player_pos),
    layer=RenderLayer.PLAYER,
    depth=0.0,
    entity_id="player"
)

layer_manager.add(
    render_func=lambda: renderer.draw_sprite("enemy", enemy_pos),
    layer=RenderLayer.ENTITIES,
    depth=-enemy_pos[1],  # Y-sorting
    entity_id=f"enemy_{id}"
)

# Render all
camera_bounds = camera.get_visible_bounds()
layer_manager.render_all(camera_bounds)

# Remove by ID
layer_manager.remove_by_id("player")
```

### Particle System

```python
from engine.subsystems.rendering import ParticleSystem

# Create particle system
particle_system = ParticleSystem()

# Preset effects
particle_system.create_explosion(position=(100, 100), particle_count=50)
particle_system.create_error_spawn(position=(200, 200), particle_count=30)
particle_system.create_collect_effect(position=(300, 300))

# Custom emitter
emitter = particle_system.create_emitter(
    position=(400, 400),
    emission_rate=20.0,
    max_particles=100
)
emitter.lifetime_range = (0.5, 1.5)
emitter.speed_range = (50.0, 150.0)
emitter.start_color = (255, 100, 100, 255)
emitter.end_color = (255, 0, 0, 0)

# Update (in game loop)
particle_system.update(dt)

# Render particles
def render_particle(particle):
    renderer.draw_rect(
        (particle.x - particle.size/2, particle.y - particle.size/2,
         particle.size, particle.size),
        particle.color
    )

particle_system.render(render_particle)
```

## Predefined Render Layers

The `RenderLayer` enum provides standard layers with proper Z-ordering:

- `BACKGROUND` (0) - Background images
- `BACKGROUND_EFFECTS` (10) - Background particles
- `TERRAIN` (20) - Terrain and tiles
- `SHADOWS` (30) - Entity shadows
- `ENTITIES` (40) - Game entities
- `PLAYER` (50) - Player character
- `PROJECTILES` (60) - Bullets, projectiles
- `PARTICLES` (70) - Particle effects
- `EFFECTS` (80) - Visual effects
- `UI_BACKGROUND` (90) - UI background
- `UI` (100) - UI elements
- `UI_OVERLAY` (110) - Tooltips, overlays
- `DEBUG` (120) - Debug visuals

## API Reference

### PygameRenderer

```python
renderer = PygameRenderer()
renderer.initialize(width, height, title, fullscreen=False)
renderer.clear(color=(0, 0, 0, 255))
renderer.draw_sprite(sprite_name, position, rotation=0, scale=(1,1), tint=None)
renderer.draw_rect(rect, color, filled=True, width=1)
renderer.draw_text(text, position, font_size=24, color=(255,255,255,255))
renderer.present()
renderer.shutdown()
```

### Camera

```python
camera = Camera(viewport_width, viewport_height, position=(0,0), zoom=1.0)
camera.set_position(x, y)
camera.move(dx, dy)
camera.set_zoom(zoom)
camera.follow(target, smoothness=0.1)
camera.shake(amount, decay=0.9)
camera.update(dt)
camera.world_to_screen(world_pos)
camera.screen_to_world(screen_pos)
camera.is_visible(position, margin=0)
```

### ParticleSystem

```python
particle_system = ParticleSystem()
particle_system.create_explosion(position, particle_count=50)
particle_system.create_error_spawn(position, particle_count=30)
particle_system.create_collect_effect(position, particle_count=20)
particle_system.create_trail(position, emission_rate=30)
particle_system.create_sparks(position, particle_count=15, angle=0, spread=45)
particle_system.update(dt)
particle_system.render(render_func)
```

## Performance Tips

1. **Sprite Caching**: Sprites are automatically cached. Preload commonly used sprites.
2. **Frustum Culling**: Pass camera bounds to `layer_manager.render_all()` for automatic culling.
3. **Particle Limits**: Set reasonable `max_particles` limits on emitters.
4. **Layer Organization**: Group objects into appropriate layers for better sorting performance.
5. **Y-Sorting**: For isometric/top-down games, use negative Y position as depth value.

## Testing

Run the interactive test demo:

```bash
cd engine/subsystems/rendering
python test_rendering.py
```

### Test Controls
- WASD - Move player
- Arrow Keys - Move camera
- Q/E - Zoom in/out
- SPACE - Spawn explosion
- R - Spawn error effect
- T - Create/remove trail
- ESC - Exit

## Integration Example

```python
from engine.subsystems.rendering import (
    PygameRenderer, Camera, LayerManager, ParticleSystem, RenderLayer
)

class Game:
    def __init__(self):
        self.renderer = PygameRenderer()
        self.renderer.initialize(1280, 720, "Error Boundaries")

        self.camera = Camera(1280, 720)
        self.layer_manager = LayerManager()
        self.particle_system = ParticleSystem()

    def update(self, dt):
        # Update camera
        self.camera.follow(self.player.position)
        self.camera.update(dt)

        # Update particles
        self.particle_system.update(dt)

        # Clear layers for fresh frame
        self.layer_manager.clear()

        # Add renderables
        for entity in self.entities:
            self.layer_manager.add(
                render_func=lambda e=entity: self.render_entity(e),
                layer=RenderLayer.ENTITIES,
                depth=-entity.y,  # Y-sorting
                entity_id=entity.id,
                position=entity.position
            )

    def render(self):
        # Set camera
        self.renderer.set_camera(
            self.camera.get_position(),
            self.camera.get_zoom()
        )

        # Clear screen
        self.renderer.clear((20, 20, 40, 255))

        # Render layers
        bounds = self.camera.get_visible_bounds()
        self.layer_manager.render_all(bounds)

        # Render particles
        self.particle_system.render(self.render_particle)

        # Render UI (in screen space)
        self.renderer.set_camera((0, 0), 1.0)
        self.render_ui()

        # Present
        self.renderer.present()
```

## Error Handling

The rendering system handles errors gracefully:

- **Missing Sprites**: Draws a magenta placeholder with X
- **Invalid Paths**: Logs warning and continues
- **Failed Initialization**: Returns False, allowing fallback logic
- **Font Loading**: Falls back to default system font

## Requirements

- Python 3.7+
- Pygame 2.0+

## License

Part of the Error Boundaries game engine.
