"""
Event Bus System for Error Boundaries Game Engine.

This module provides a complete event-driven architecture for decoupling systems:
- Event class hierarchy
- Publisher-subscriber pattern
- Event queue management
- Priority-based event handling
- Event filtering and wildcards
"""

from __future__ import annotations
from typing import Dict, Set, List, Callable, Any, Optional, Type
from dataclasses import dataclass, field
from abc import ABC
from enum import Enum
import time
from collections import deque


class EventPriority(Enum):
    """Event priority levels for handling order."""
    IMMEDIATE = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


@dataclass
class Event(ABC):
    """
    Base class for all events.

    Events are immutable data structures that represent something that happened.
    """
    timestamp: float = field(default_factory=time.time, init=False)
    handled: bool = field(default=False, init=False)
    cancelled: bool = field(default=False, init=False)

    def cancel(self) -> None:
        """Cancel the event (prevents further propagation)."""
        self.cancelled = True

    def mark_handled(self) -> None:
        """Mark the event as handled."""
        self.handled = True


# ============================================================================
# GAME EVENTS
# ============================================================================

@dataclass
class EntityEvent(Event):
    """Base class for entity-related events."""
    entity_id: int = 0


@dataclass
class EntityCreatedEvent(EntityEvent):
    """Fired when an entity is created."""
    component_types: List[str] = field(default_factory=list)


@dataclass
class EntityDestroyedEvent(EntityEvent):
    """Fired when an entity is destroyed."""
    reason: str = "unknown"


@dataclass
class ComponentAddedEvent(EntityEvent):
    """Fired when a component is added to an entity."""
    component_type: str = ""


@dataclass
class ComponentRemovedEvent(EntityEvent):
    """Fired when a component is removed from an entity."""
    component_type: str = ""


@dataclass
class CollisionEvent(Event):
    """Fired when two entities collide."""
    entity_a: int = 0
    entity_b: int = 0
    collision_point_x: float = 0.0
    collision_point_y: float = 0.0
    collision_normal_x: float = 0.0
    collision_normal_y: float = 0.0
    is_trigger: bool = False


@dataclass
class DamageEvent(Event):
    """Fired when an entity takes damage."""
    target_id: int = 0
    source_id: Optional[int] = None
    damage_amount: float = 0.0
    damage_type: str = "physical"
    is_critical: bool = False
    position_x: float = 0.0
    position_y: float = 0.0


@dataclass
class DeathEvent(Event):
    """Fired when an entity dies."""
    entity_id: int = 0
    killer_id: Optional[int] = None
    death_type: str = "killed"


@dataclass
class HealEvent(Event):
    """Fired when an entity is healed."""
    target_id: int = 0
    source_id: Optional[int] = None
    heal_amount: float = 0.0


@dataclass
class ItemEvent(Event):
    """Base class for item-related events."""
    entity_id: int = 0
    item_id: str = ""
    quantity: int = 1


@dataclass
class ItemPickedUpEvent(ItemEvent):
    """Fired when an item is picked up."""
    position_x: float = 0.0
    position_y: float = 0.0


@dataclass
class ItemDroppedEvent(ItemEvent):
    """Fired when an item is dropped."""
    position_x: float = 0.0
    position_y: float = 0.0


@dataclass
class ItemUsedEvent(ItemEvent):
    """Fired when an item is used."""
    target_id: Optional[int] = None


@dataclass
class QuestEvent(Event):
    """Base class for quest-related events."""
    entity_id: int = 0
    quest_id: str = ""


@dataclass
class QuestStartedEvent(QuestEvent):
    """Fired when a quest is started."""
    quest_name: str = ""


@dataclass
class QuestCompletedEvent(QuestEvent):
    """Fired when a quest is completed."""
    rewards: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QuestFailedEvent(QuestEvent):
    """Fired when a quest fails."""
    reason: str = ""


@dataclass
class QuestObjectiveUpdatedEvent(QuestEvent):
    """Fired when a quest objective is updated."""
    objective_id: str = ""
    progress: float = 0.0
    completed: bool = False


@dataclass
class DialogueEvent(Event):
    """Base class for dialogue events."""
    entity_id: int = 0
    npc_id: int = 0
    dialogue_id: str = ""


@dataclass
class DialogueStartedEvent(DialogueEvent):
    """Fired when a dialogue starts."""
    pass


@dataclass
class DialogueEndedEvent(DialogueEvent):
    """Fired when a dialogue ends."""
    outcome: str = "normal"


@dataclass
class DialogueChoiceSelectedEvent(DialogueEvent):
    """Fired when a dialogue choice is selected."""
    choice_id: str = ""
    choice_text: str = ""


@dataclass
class InputEvent(Event):
    """Base class for input events."""
    pass


@dataclass
class KeyPressedEvent(InputEvent):
    """Fired when a key is pressed."""
    key: str = ""
    modifiers: Set[str] = field(default_factory=set)
    repeat: bool = False


@dataclass
class KeyReleasedEvent(InputEvent):
    """Fired when a key is released."""
    key: str = ""


@dataclass
class MouseButtonEvent(InputEvent):
    """Base class for mouse button events."""
    button: int = 0
    x: float = 0.0
    y: float = 0.0


@dataclass
class MouseButtonPressedEvent(MouseButtonEvent):
    """Fired when a mouse button is pressed."""
    pass


@dataclass
class MouseButtonReleasedEvent(MouseButtonEvent):
    """Fired when a mouse button is released."""
    pass


@dataclass
class MouseMovedEvent(InputEvent):
    """Fired when the mouse moves."""
    x: float = 0.0
    y: float = 0.0
    dx: float = 0.0
    dy: float = 0.0


@dataclass
class ErrorEntityEvent(Event):
    """Base class for error/corruption events."""
    entity_id: int = 0
    error_type: str = ""


@dataclass
class CorruptionSpreadEvent(ErrorEntityEvent):
    """Fired when corruption spreads."""
    source_id: int = 0
    target_id: int = 0
    corruption_amount: float = 0.0


@dataclass
class ErrorFixedEvent(ErrorEntityEvent):
    """Fired when an error is debugged/fixed."""
    debugger_id: int = 0
    difficulty: int = 1


@dataclass
class SystemCrashEvent(Event):
    """Fired when a system encounters a critical error."""
    system_name: str = ""
    error_message: str = ""
    severity: str = "warning"


@dataclass
class GameStateEvent(Event):
    """Base class for game state events."""
    pass


@dataclass
class GamePausedEvent(GameStateEvent):
    """Fired when the game is paused."""
    pass


@dataclass
class GameResumedEvent(GameStateEvent):
    """Fired when the game is resumed."""
    pass


@dataclass
class LevelLoadedEvent(GameStateEvent):
    """Fired when a level is loaded."""
    level_id: str = ""
    level_name: str = ""


@dataclass
class LevelCompletedEvent(GameStateEvent):
    """Fired when a level is completed."""
    level_id: str = ""
    completion_time: float = 0.0
    score: int = 0


@dataclass
class SaveGameEvent(GameStateEvent):
    """Fired when the game is saved."""
    save_slot: str = ""
    save_name: str = ""


@dataclass
class LoadGameEvent(GameStateEvent):
    """Fired when the game is loaded."""
    save_slot: str = ""


# ============================================================================
# EVENT BUS
# ============================================================================

EventCallback = Callable[[Event], None]


class EventListener:
    """Wraps an event callback with metadata."""

    def __init__(
        self,
        callback: EventCallback,
        priority: EventPriority = EventPriority.NORMAL,
        once: bool = False
    ) -> None:
        """
        Initialize an event listener.

        Args:
            callback: Function to call when event fires.
            priority: Priority level for this listener.
            once: If True, automatically unsubscribe after first call.
        """
        self.callback = callback
        self.priority = priority
        self.once = once
        self.call_count = 0

    def __call__(self, event: Event) -> None:
        """Call the callback."""
        self.callback(event)
        self.call_count += 1


class EventBus:
    """
    Central event bus for publish-subscribe messaging.

    Features:
    - Type-safe event subscription
    - Priority-based event handling
    - Event queuing and deferred processing
    - One-time listeners
    - Wildcard subscriptions
    - Event history tracking
    """

    def __init__(self, max_history: int = 100) -> None:
        """
        Initialize the event bus.

        Args:
            max_history: Maximum number of events to keep in history.
        """
        self.listeners: Dict[Type[Event], List[EventListener]] = {}
        self.wildcard_listeners: List[EventListener] = []
        self.event_queue: deque = deque()
        self.event_history: deque = deque(maxlen=max_history)
        self.enabled: bool = True
        self.stats: Dict[str, int] = {
            'total_published': 0,
            'total_processed': 0,
            'total_queued': 0,
        }

    def subscribe(
        self,
        event_type: Type[Event],
        callback: EventCallback,
        priority: EventPriority = EventPriority.NORMAL,
        once: bool = False
    ) -> EventListener:
        """
        Subscribe to an event type.

        Args:
            event_type: Type of event to listen for.
            callback: Function to call when event fires.
            priority: Priority level for this listener.
            once: If True, automatically unsubscribe after first call.

        Returns:
            EventListener instance for management.
        """
        listener = EventListener(callback, priority, once)

        if event_type not in self.listeners:
            self.listeners[event_type] = []

        self.listeners[event_type].append(listener)
        self.listeners[event_type].sort(key=lambda l: l.priority.value)

        return listener

    def subscribe_all(
        self,
        callback: EventCallback,
        priority: EventPriority = EventPriority.NORMAL
    ) -> EventListener:
        """
        Subscribe to all events (wildcard subscription).

        Args:
            callback: Function to call for any event.
            priority: Priority level for this listener.

        Returns:
            EventListener instance for management.
        """
        listener = EventListener(callback, priority, False)
        self.wildcard_listeners.append(listener)
        self.wildcard_listeners.sort(key=lambda l: l.priority.value)
        return listener

    def unsubscribe(self, event_type: Type[Event], listener: EventListener) -> bool:
        """
        Unsubscribe a listener from an event type.

        Args:
            event_type: Type of event.
            listener: Listener to remove.

        Returns:
            True if listener was removed.
        """
        if event_type in self.listeners and listener in self.listeners[event_type]:
            self.listeners[event_type].remove(listener)
            return True
        return False

    def unsubscribe_all(self, listener: EventListener) -> bool:
        """
        Unsubscribe a wildcard listener.

        Args:
            listener: Listener to remove.

        Returns:
            True if listener was removed.
        """
        if listener in self.wildcard_listeners:
            self.wildcard_listeners.remove(listener)
            return True
        return False

    def publish(self, event: Event, immediate: bool = False) -> None:
        """
        Publish an event.

        Args:
            event: Event to publish.
            immediate: If True, process immediately. Otherwise, queue for later.
        """
        if not self.enabled:
            return

        self.stats['total_published'] += 1

        if immediate:
            self._process_event(event)
        else:
            self.event_queue.append(event)
            self.stats['total_queued'] += 1

    def process_events(self, max_events: Optional[int] = None) -> int:
        """
        Process queued events.

        Args:
            max_events: Maximum number of events to process. None = all.

        Returns:
            Number of events processed.
        """
        if not self.enabled:
            return 0

        processed = 0
        events_to_process = max_events if max_events is not None else len(self.event_queue)

        while self.event_queue and processed < events_to_process:
            event = self.event_queue.popleft()
            self._process_event(event)
            processed += 1

        return processed

    def _process_event(self, event: Event) -> None:
        """
        Process a single event immediately.

        Args:
            event: Event to process.
        """
        self.stats['total_processed'] += 1
        self.event_history.append(event)

        event_type = type(event)
        listeners_to_remove: List[Tuple[Type[Event], EventListener]] = []

        # Call type-specific listeners
        if event_type in self.listeners:
            for listener in self.listeners[event_type]:
                if event.cancelled:
                    break

                try:
                    listener(event)
                    if listener.once:
                        listeners_to_remove.append((event_type, listener))
                except Exception as e:
                    print(f"Error in event listener: {e}")

        # Call wildcard listeners
        for listener in self.wildcard_listeners:
            if event.cancelled:
                break

            try:
                listener(event)
            except Exception as e:
                print(f"Error in wildcard event listener: {e}")

        # Remove one-time listeners
        for event_type, listener in listeners_to_remove:
            self.unsubscribe(event_type, listener)

    def clear_queue(self) -> int:
        """
        Clear all queued events.

        Returns:
            Number of events cleared.
        """
        count = len(self.event_queue)
        self.event_queue.clear()
        return count

    def get_history(
        self,
        event_type: Optional[Type[Event]] = None,
        limit: Optional[int] = None
    ) -> List[Event]:
        """
        Get event history.

        Args:
            event_type: Filter by event type. None = all events.
            limit: Maximum number of events to return.

        Returns:
            List of historical events.
        """
        events = list(self.event_history)

        if event_type is not None:
            events = [e for e in events if isinstance(e, event_type)]

        if limit is not None:
            events = events[-limit:]

        return events

    def clear_history(self) -> None:
        """Clear event history."""
        self.event_history.clear()

    def get_stats(self) -> Dict[str, int]:
        """
        Get event bus statistics.

        Returns:
            Dictionary of statistics.
        """
        return {
            **self.stats,
            'queued_events': len(self.event_queue),
            'history_size': len(self.event_history),
            'listener_count': sum(len(listeners) for listeners in self.listeners.values()),
            'wildcard_listeners': len(self.wildcard_listeners),
        }

    def reset_stats(self) -> None:
        """Reset statistics counters."""
        self.stats = {
            'total_published': 0,
            'total_processed': 0,
            'total_queued': 0,
        }


# ============================================================================
# GLOBAL EVENT BUS INSTANCE
# ============================================================================

_global_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """
    Get the global event bus instance.

    Returns:
        Global EventBus instance.
    """
    global _global_event_bus
    if _global_event_bus is None:
        _global_event_bus = EventBus()
    return _global_event_bus


def set_event_bus(event_bus: EventBus) -> None:
    """
    Set the global event bus instance.

    Args:
        event_bus: EventBus to use as global instance.
    """
    global _global_event_bus
    _global_event_bus = event_bus


# ============================================================================
# CONVENIENCE DECORATORS
# ============================================================================

def event_handler(
    event_type: Type[Event],
    priority: EventPriority = EventPriority.NORMAL,
    once: bool = False
):
    """
    Decorator for event handler methods.

    Usage:
        @event_handler(DamageEvent)
        def on_damage(self, event: DamageEvent):
            print(f"Damage dealt: {event.damage_amount}")

    Args:
        event_type: Type of event to listen for.
        priority: Priority level.
        once: If True, unsubscribe after first call.
    """
    def decorator(func: EventCallback) -> EventCallback:
        # Store metadata on the function
        if not hasattr(func, '_event_handlers'):
            func._event_handlers = []
        func._event_handlers.append({
            'event_type': event_type,
            'priority': priority,
            'once': once,
        })
        return func
    return decorator


class EventHandlerMixin:
    """
    Mixin class for automatic event handler registration.

    Classes inheriting from this mixin can use the @event_handler decorator
    and call register_event_handlers() to automatically subscribe all methods.
    """

    def register_event_handlers(self, event_bus: Optional[EventBus] = None) -> None:
        """
        Register all methods decorated with @event_handler.

        Args:
            event_bus: EventBus to register with. If None, uses global instance.
        """
        if event_bus is None:
            event_bus = get_event_bus()

        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if hasattr(attr, '_event_handlers'):
                for handler_info in attr._event_handlers:
                    event_bus.subscribe(
                        handler_info['event_type'],
                        attr,
                        handler_info['priority'],
                        handler_info['once']
                    )

    def unregister_event_handlers(self, event_bus: Optional[EventBus] = None) -> None:
        """
        Unregister all event handlers.

        Args:
            event_bus: EventBus to unregister from. If None, uses global instance.
        """
        # Note: This is a basic implementation. For full cleanup, you'd need to
        # track listener instances during registration.
        pass
