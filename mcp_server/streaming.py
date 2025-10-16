"""
Real-time Streaming Updates

Provides real-time updates from the game engine to Claude Code via MCP.
Streams game state changes, boundary health updates, and bot status.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Callable, Set
from datetime import datetime
from collections import deque

logger = logging.getLogger(__name__)


class StreamingManager:
    """
    Manages real-time streaming of game state changes to MCP clients.

    Subscribes to game engine events and forwards them to connected clients.
    """

    def __init__(self, max_buffer_size: int = 100):
        """
        Initialize the streaming manager.

        Args:
            max_buffer_size: Maximum number of events to buffer
        """
        self.subscribers: Dict[str, Set[Callable]] = {
            "game_state": set(),
            "boundary_health": set(),
            "bot_status": set(),
            "error_events": set(),
            "all": set()
        }

        self.event_buffer: deque = deque(maxlen=max_buffer_size)
        self.running: bool = False
        self._stream_task: Optional[asyncio.Task] = None

        logger.info("Streaming manager initialized")

    def subscribe(
        self,
        channel: str,
        callback: Callable[[Dict[str, Any]], None]
    ) -> None:
        """
        Subscribe to a streaming channel.

        Args:
            channel: Channel name (game_state, boundary_health, bot_status, error_events, all)
            callback: Callback function to receive updates
        """
        if channel not in self.subscribers:
            logger.warning(f"Unknown channel: {channel}, using 'all'")
            channel = "all"

        self.subscribers[channel].add(callback)
        logger.info(f"Subscriber added to channel: {channel}")

    def unsubscribe(self, channel: str, callback: Callable) -> None:
        """
        Unsubscribe from a streaming channel.

        Args:
            channel: Channel name
            callback: Callback to remove
        """
        if channel in self.subscribers:
            self.subscribers[channel].discard(callback)
            logger.info(f"Subscriber removed from channel: {channel}")

    async def publish(self, channel: str, event: Dict[str, Any]) -> None:
        """
        Publish an event to a channel.

        Args:
            channel: Channel name
            event: Event data
        """
        # Add timestamp if not present
        if "timestamp" not in event:
            event["timestamp"] = datetime.now().isoformat()

        # Add to buffer
        self.event_buffer.append({
            "channel": channel,
            "event": event
        })

        # Notify subscribers
        await self._notify_subscribers(channel, event)

    async def _notify_subscribers(
        self,
        channel: str,
        event: Dict[str, Any]
    ) -> None:
        """
        Notify all subscribers of an event.

        Args:
            channel: Channel name
            event: Event data
        """
        # Notify channel-specific subscribers
        if channel in self.subscribers:
            for callback in self.subscribers[channel]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(event)
                    else:
                        callback(event)
                except Exception as e:
                    logger.error(f"Error in subscriber callback: {e}", exc_info=True)

        # Notify 'all' subscribers
        for callback in self.subscribers.get("all", []):
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
            except Exception as e:
                logger.error(f"Error in 'all' subscriber callback: {e}", exc_info=True)

    def get_recent_events(
        self,
        channel: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get recent events from the buffer.

        Args:
            channel: Optional channel filter
            limit: Maximum number of events to return

        Returns:
            List of recent events
        """
        events = list(self.event_buffer)

        if channel:
            events = [e for e in events if e["channel"] == channel]

        return events[-limit:]

    async def start_monitoring(
        self,
        world: Any,
        boundary_registry: Any,
        orchestrator: Any,
        interval: float = 1.0
    ) -> None:
        """
        Start monitoring game systems and streaming updates.

        Args:
            world: ECS World instance
            boundary_registry: BoundaryRegistry instance
            orchestrator: Orchestrator bot instance
            interval: Update interval in seconds
        """
        self.running = True
        logger.info(f"Starting streaming updates (interval: {interval}s)")

        self._stream_task = asyncio.create_task(
            self._monitor_loop(world, boundary_registry, orchestrator, interval)
        )

    async def stop_monitoring(self) -> None:
        """Stop monitoring and streaming updates."""
        self.running = False

        if self._stream_task:
            self._stream_task.cancel()
            try:
                await self._stream_task
            except asyncio.CancelledError:
                pass

        logger.info("Streaming updates stopped")

    async def _monitor_loop(
        self,
        world: Any,
        boundary_registry: Any,
        orchestrator: Any,
        interval: float
    ) -> None:
        """
        Main monitoring loop.

        Args:
            world: ECS World
            boundary_registry: BoundaryRegistry
            orchestrator: Orchestrator
            interval: Update interval
        """
        last_state = {
            "entity_count": 0,
            "boundary_health": {},
            "active_operations": 0
        }

        while self.running:
            try:
                # Monitor game state
                if world:
                    current_count = world.get_entity_count()
                    if current_count != last_state["entity_count"]:
                        await self.publish("game_state", {
                            "type": "entity_count_changed",
                            "previous": last_state["entity_count"],
                            "current": current_count
                        })
                        last_state["entity_count"] = current_count

                # Monitor boundary health
                if boundary_registry:
                    current_health = {
                        b.name: b.health
                        for b in boundary_registry.get_all_boundaries()
                    }

                    for name, health in current_health.items():
                        prev_health = last_state["boundary_health"].get(name)
                        if prev_health is None or abs(health - prev_health) > 0.01:
                            await self.publish("boundary_health", {
                                "type": "health_changed",
                                "boundary": name,
                                "previous": prev_health,
                                "current": health,
                                "is_critical": health < 0.1
                            })

                    last_state["boundary_health"] = current_health

                # Monitor bot operations
                if orchestrator:
                    active_ops = len(orchestrator.get_active_operations())
                    if active_ops != last_state["active_operations"]:
                        await self.publish("bot_status", {
                            "type": "operations_changed",
                            "previous": last_state["active_operations"],
                            "current": active_ops
                        })
                        last_state["active_operations"] = active_ops

                # Wait for next interval
                await asyncio.sleep(interval)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}", exc_info=True)
                await asyncio.sleep(interval)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get streaming statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "running": self.running,
            "total_subscribers": sum(len(subs) for subs in self.subscribers.values()),
            "subscribers_by_channel": {
                channel: len(subs)
                for channel, subs in self.subscribers.items()
            },
            "buffer_size": len(self.event_buffer),
            "buffer_capacity": self.event_buffer.maxlen
        }


class EventStream:
    """
    Async iterator for streaming events.

    Usage:
        async for event in event_stream:
            print(event)
    """

    def __init__(self, streaming_manager: StreamingManager, channel: str):
        """
        Initialize event stream.

        Args:
            streaming_manager: StreamingManager instance
            channel: Channel to stream from
        """
        self.streaming_manager = streaming_manager
        self.channel = channel
        self.queue: asyncio.Queue = asyncio.Queue()

    async def callback(self, event: Dict[str, Any]) -> None:
        """
        Callback to receive events.

        Args:
            event: Event data
        """
        await self.queue.put(event)

    async def __aenter__(self):
        """Start streaming."""
        self.streaming_manager.subscribe(self.channel, self.callback)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Stop streaming."""
        self.streaming_manager.unsubscribe(self.channel, self.callback)

    def __aiter__(self):
        """Return self as async iterator."""
        return self

    async def __anext__(self):
        """Get next event."""
        try:
            event = await asyncio.wait_for(self.queue.get(), timeout=10.0)
            return event
        except asyncio.TimeoutError:
            raise StopAsyncIteration


def create_event_filter(
    event_types: Optional[List[str]] = None,
    min_severity: Optional[str] = None
) -> Callable[[Dict[str, Any]], bool]:
    """
    Create a filter function for events.

    Args:
        event_types: List of event types to allow
        min_severity: Minimum severity level

    Returns:
        Filter function
    """
    severity_levels = {
        "low": 0,
        "medium": 1,
        "high": 2,
        "critical": 3
    }

    def filter_func(event: Dict[str, Any]) -> bool:
        # Filter by event type
        if event_types:
            if event.get("type") not in event_types:
                return False

        # Filter by severity
        if min_severity:
            event_severity = event.get("severity", "low")
            if severity_levels.get(event_severity, 0) < severity_levels.get(min_severity, 0):
                return False

        return True

    return filter_func


async def stream_filtered_events(
    streaming_manager: StreamingManager,
    channel: str,
    filter_func: Callable[[Dict[str, Any]], bool],
    callback: Callable[[Dict[str, Any]], None]
) -> None:
    """
    Stream filtered events to a callback.

    Args:
        streaming_manager: StreamingManager instance
        channel: Channel to stream from
        filter_func: Filter function
        callback: Callback for filtered events
    """
    async def filtered_callback(event: Dict[str, Any]) -> None:
        if filter_func(event):
            if asyncio.iscoroutinefunction(callback):
                await callback(event)
            else:
                callback(event)

    streaming_manager.subscribe(channel, filtered_callback)
