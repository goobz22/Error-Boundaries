"""
Gameplay utilities for the Error Boundaries game engine.

This module contains gameplay-related utilities:
- Entity creation and management

Note: Gameplay systems (QuestSystem, CombatSystem, etc.) are in game/systems/
"""

from .entity_factory import EntityFactory

__all__ = [
    "EntityFactory",
]
