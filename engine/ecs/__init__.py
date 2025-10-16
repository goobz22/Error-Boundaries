"""
Entity Component System (ECS) implementation.

This module provides the core ECS architecture for the game engine.
"""

from .component import (
    Component,
    Transform,
    Renderable,
    Health,
    Inventory,
    Stats,
    Experience,
    Skills,
    Quest,
    QuestGiver,
    Dialogue,
    Combat,
    AI,
    Item,
    PlayerTag,
    ErrorEntity,
    Velocity,
    Tags,
)
from .world import World, Entity
from .system import System

__all__ = [
    # Core
    "Component",
    "World",
    "Entity",
    "System",
    # Components
    "Transform",
    "Renderable",
    "Health",
    "Inventory",
    "Stats",
    "Experience",
    "Skills",
    "Quest",
    "QuestGiver",
    "Dialogue",
    "Combat",
    "AI",
    "Item",
    "PlayerTag",
    "ErrorEntity",
    "Velocity",
    "Tags",
]
