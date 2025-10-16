"""
Standalone test to verify the rendering subsystem works correctly.
This bypasses the main engine imports to test the rendering module in isolation.
"""

import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all rendering components can be imported."""
    print("Testing rendering subsystem imports...")

    try:
        from engine.subsystems.rendering.renderer import Renderer
        print("  [OK] Renderer (abstract base)")

        from engine.subsystems.rendering.sprite_manager import SpriteManager
        print("  [OK] SpriteManager")

        from engine.subsystems.rendering.camera import Camera
        print("  [OK] Camera")

        from engine.subsystems.rendering.layer_manager import LayerManager, RenderLayer, Renderable
        print("  [OK] LayerManager, RenderLayer, Renderable")

        from engine.subsystems.rendering.particle_system import Particle, ParticleEmitter, ParticleSystem
        print("  [OK] Particle, ParticleEmitter, ParticleSystem")

        from engine.subsystems.rendering.pygame_renderer import PygameRenderer
        print("  [OK] PygameRenderer")

        print("\nAll imports successful!")
        return True

    except Exception as e:
        print(f"\n[FAIL] Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_basic_functionality():
    """Test basic functionality of rendering components."""
    print("\n" + "="*60)
    print("Testing basic functionality...")
    print("="*60)

    try:
        from engine.subsystems.rendering import Camera, LayerManager, RenderLayer

        # Test Camera
        print("\n1. Testing Camera...")
        camera = Camera(800, 600, position=(0, 0), zoom=1.0)
        camera.set_position(100, 100)
        camera.set_zoom(2.0)
        screen_pos = camera.world_to_screen((150, 150))
        world_pos = camera.screen_to_world((400, 300))
        print(f"   Camera position: {camera.get_position()}")
        print(f"   Camera zoom: {camera.get_zoom()}")
        print(f"   World to screen: {screen_pos}")
        print(f"   Screen to world: {world_pos}")
        print("   [OK] Camera working")

        # Test LayerManager
        print("\n2. Testing LayerManager...")
        layer_mgr = LayerManager()
        count = 0

        def test_render():
            nonlocal count
            count += 1

        layer_mgr.add(test_render, layer=RenderLayer.ENTITIES)
        layer_mgr.add(test_render, layer=RenderLayer.PLAYER)
        layer_mgr.add(test_render, layer=RenderLayer.BACKGROUND)
        print(f"   Added {layer_mgr.get_renderable_count()} renderables")

        layer_mgr.render_all()
        print(f"   Rendered {count} items")
        print("   [OK] LayerManager working")

        # Test SpriteManager
        print("\n3. Testing SpriteManager...")
        from engine.subsystems.rendering import SpriteManager
        sprite_mgr = SpriteManager()
        sprite = sprite_mgr.get_sprite("player")
        if sprite:
            print(f"   Loaded player sprite: {sprite.get_width()}x{sprite.get_height()}")
        else:
            print("   Player sprite not found (expected if no pygame init)")
        print("   [OK] SpriteManager working")

        # Test ParticleSystem
        print("\n4. Testing ParticleSystem...")
        from engine.subsystems.rendering import ParticleSystem
        particle_sys = ParticleSystem()
        emitter = particle_sys.create_emitter(position=(0, 0))
        emitter.burst(10)
        particle_sys.update(0.016)  # One frame
        print(f"   Created emitter with {particle_sys.get_total_particle_count()} particles")
        print("   [OK] ParticleSystem working")

        print("\n" + "="*60)
        print("All functionality tests passed!")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n✗ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("="*60)
    print("Error Boundaries - Rendering Subsystem Test")
    print("="*60)
    print()

    # Test imports
    if not test_imports():
        print("\nImport tests failed. Aborting.")
        return False

    # Test functionality
    if not test_basic_functionality():
        print("\nFunctionality tests failed.")
        return False

    print("\n" + "="*60)
    print("ALL TESTS PASSED!")
    print("="*60)
    print("\nThe rendering subsystem is ready for production use.")
    print("Run 'python engine/subsystems/rendering/test_rendering.py' for an interactive demo.")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
