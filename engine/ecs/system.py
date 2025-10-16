"""
System base class for the ECS architecture.

Systems contain logic but no data. They operate on entities
with specific component combinations.
"""

from abc import ABC, abstractmethod
from typing import Optional
from .world import World


class System(ABC):
    """
    Base class for all ECS systems.

    Systems process entities with specific component combinations.
    They should be stateless - all state lives in components.
    """

    def __init__(self, priority: int = 0):
        """
        Initialize the system.

        Args:
            priority: Lower values run first. Use for system ordering.
        """
        self.priority = priority
        self.enabled = True
        self.world: Optional[World] = None

    def initialize(self, world: World) -> None:
        """
        Called once when the system is added to the engine.

        Override this to perform one-time setup.
        """
        self.world = world

    @abstractmethod
    def update(self, world: World, dt: float) -> None:
        """
        Update the system. Called every frame.

        Args:
            world: The ECS world containing all entities and components
            dt: Delta time in seconds since last frame
        """
        pass

    def shutdown(self) -> None:
        """
        Called when the system is being removed or the game is shutting down.

        Override this to perform cleanup.
        """
        pass

    def enable(self) -> None:
        """Enable this system."""
        self.enabled = True

    def disable(self) -> None:
        """Disable this system (update won't be called)."""
        self.enabled = False

    def __repr__(self):
        return f"{self.__class__.__name__}(priority={self.priority}, enabled={self.enabled})"
