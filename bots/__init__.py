"""
Error Boundaries Multi-Agent Bot Framework

A production-ready multi-agent system for the Error Boundaries game engine.
"""

__version__ = "1.0.0"

from .core.bot_base import Bot, Task, TaskPriority, BoundaryAlert
from .core.orchestrator import OrchestratorBot
from .core.communication import MessageBus, Message, MessageType
from .core.task_queue import TaskQueue
from .tools.engine_api import EngineAPI, Entity, Boundary, ValidationResult

from .specialists.rendering_bot import RenderingBot
from .specialists.mechanics_bot import MechanicsBot
from .specialists.story_bot import StoryBot
from .specialists.data_bot import DataBot
from .specialists.testing_bot import TestingBot
from .specialists.asset_bot import AssetBot

__all__ = [
    # Core
    "Bot",
    "Task",
    "TaskPriority",
    "BoundaryAlert",
    "OrchestratorBot",
    "MessageBus",
    "Message",
    "MessageType",
    "TaskQueue",

    # Engine API
    "EngineAPI",
    "Entity",
    "Boundary",
    "ValidationResult",

    # Specialists
    "RenderingBot",
    "MechanicsBot",
    "StoryBot",
    "DataBot",
    "TestingBot",
    "AssetBot",
]
