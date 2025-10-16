"""
Rendering subsystem for the Error Boundaries game engine.

This module provides a complete rendering pipeline with sprite management,
camera system, layered rendering, and particle effects.
"""

from .renderer import Renderer
from .pygame_renderer import PygameRenderer
from .sprite_manager import SpriteManager
from .camera import Camera
from .layer_manager import LayerManager, RenderLayer, Renderable
from .particle_system import (
    Particle,
    ParticleEmitter,
    ParticleSystem,
    ParticleBlendMode
)

__all__ = [
    # Core renderer
    "Renderer",
    "PygameRenderer",

    # Sprite management
    "SpriteManager",

    # Camera
    "Camera",

    # Layer management
    "LayerManager",
    "RenderLayer",
    "Renderable",

    # Particle system
    "Particle",
    "ParticleEmitter",
    "ParticleSystem",
    "ParticleBlendMode",
]
