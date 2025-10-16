"""
Inter-Bot Communication for Error Boundaries Multi-Agent Framework

Provides message bus for bot-to-bot communication and coordination.
"""

import asyncio
from typing import Any, Dict, Callable, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import uuid

logger = logging.getLogger(__name__)


class MessageType(Enum):
    """Types of inter-bot messages"""
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    BOUNDARY_ALERT = "boundary_alert"
    STATUS_UPDATE = "status_update"
    COORDINATION = "coordination"
    BROADCAST = "broadcast"
    QUERY = "query"
    RESPONSE = "response"


@dataclass
class Message:
    """Represents a message between bots"""
    message_id: str
    message_type: MessageType
    sender: str
    recipient: Optional[str] = None  # None for broadcast
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: Optional[str] = None  # For threaded conversations
    priority: int = 5  # 1-10, lower is higher priority

    def __lt__(self, other):
        """Compare messages by priority for queue ordering"""
        return self.priority < other.priority


class MessageBus:
    """
    Central message bus for inter-bot communication.

    Features:
    - Pub/sub messaging
    - Direct bot-to-bot messages
    - Broadcast messages
    - Message history
    - Async message delivery
    """

    def __init__(self):
        """Initialize the message bus"""
        # Message queues for each bot
        self.bot_queues: Dict[str, asyncio.PriorityQueue] = {}

        # Subscriptions: topic -> set of bot_ids
        self.subscriptions: Dict[str, Set[str]] = {}

        # Message history (limited to last 1000 messages)
        self.message_history: List[Message] = []
        self.max_history = 1000

        # Message handlers: bot_id -> message_type -> handler
        self.handlers: Dict[str, Dict[MessageType, Callable]] = {}

        # Stats
        self.stats = {
            "total_messages": 0,
            "messages_by_type": {},
            "messages_by_sender": {}
        }

        logger.info("MessageBus initialized")

    def register_bot(self, bot_id: str) -> None:
        """
        Register a bot with the message bus.

        Args:
            bot_id: ID of bot to register
        """
        if bot_id not in self.bot_queues:
            self.bot_queues[bot_id] = asyncio.PriorityQueue()
            logger.info(f"Bot {bot_id} registered with message bus")

    def unregister_bot(self, bot_id: str) -> None:
        """
        Unregister a bot from the message bus.

        Args:
            bot_id: ID of bot to unregister
        """
        if bot_id in self.bot_queues:
            del self.bot_queues[bot_id]

        # Remove from all subscriptions
        for topic_subs in self.subscriptions.values():
            topic_subs.discard(bot_id)

        logger.info(f"Bot {bot_id} unregistered from message bus")

    async def send_message(
        self,
        sender: str,
        recipient: str,
        message_type: MessageType,
        content: Dict[str, Any],
        priority: int = 5,
        reply_to: Optional[str] = None
    ) -> Message:
        """
        Send a direct message from one bot to another.

        Args:
            sender: Sender bot ID
            recipient: Recipient bot ID
            message_type: Type of message
            content: Message content dictionary
            priority: Message priority (1-10, lower is higher)
            reply_to: Optional message ID this is replying to

        Returns:
            Created Message object
        """
        message = Message(
            message_id=str(uuid.uuid4()),
            message_type=message_type,
            sender=sender,
            recipient=recipient,
            content=content,
            priority=priority,
            reply_to=reply_to
        )

        # Deliver to recipient
        if recipient in self.bot_queues:
            await self.bot_queues[recipient].put((priority, message))
            self._update_stats(message)
            self._add_to_history(message)
            logger.debug(f"Message {message.message_id} sent from {sender} to {recipient}")
        else:
            logger.warning(f"Recipient {recipient} not registered with message bus")

        return message

    async def broadcast(
        self,
        sender: str,
        message_type: MessageType,
        content: Dict[str, Any],
        priority: int = 5
    ) -> Message:
        """
        Broadcast a message to all bots.

        Args:
            sender: Sender bot ID
            message_type: Type of message
            content: Message content dictionary
            priority: Message priority

        Returns:
            Created Message object
        """
        message = Message(
            message_id=str(uuid.uuid4()),
            message_type=message_type,
            sender=sender,
            recipient=None,  # Broadcast
            content=content,
            priority=priority
        )

        # Deliver to all bots except sender
        for bot_id in self.bot_queues:
            if bot_id != sender:
                await self.bot_queues[bot_id].put((priority, message))

        self._update_stats(message)
        self._add_to_history(message)
        logger.info(f"Broadcast message {message.message_id} from {sender} to all bots")

        return message

    async def publish(
        self,
        sender: str,
        topic: str,
        content: Dict[str, Any],
        priority: int = 5
    ) -> Message:
        """
        Publish a message to a topic (pub/sub pattern).

        Args:
            sender: Sender bot ID
            topic: Topic to publish to
            content: Message content
            priority: Message priority

        Returns:
            Created Message object
        """
        message = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.BROADCAST,
            sender=sender,
            content={**content, "topic": topic},
            priority=priority
        )

        # Deliver to all subscribers
        if topic in self.subscriptions:
            for bot_id in self.subscriptions[topic]:
                if bot_id in self.bot_queues:
                    await self.bot_queues[bot_id].put((priority, message))

        self._update_stats(message)
        self._add_to_history(message)
        logger.debug(f"Published message {message.message_id} to topic '{topic}'")

        return message

    def subscribe(self, bot_id: str, topic: str) -> None:
        """
        Subscribe a bot to a topic.

        Args:
            bot_id: Bot ID to subscribe
            topic: Topic to subscribe to
        """
        if topic not in self.subscriptions:
            self.subscriptions[topic] = set()

        self.subscriptions[topic].add(bot_id)
        logger.info(f"Bot {bot_id} subscribed to topic '{topic}'")

    def unsubscribe(self, bot_id: str, topic: str) -> None:
        """
        Unsubscribe a bot from a topic.

        Args:
            bot_id: Bot ID to unsubscribe
            topic: Topic to unsubscribe from
        """
        if topic in self.subscriptions:
            self.subscriptions[topic].discard(bot_id)
            logger.info(f"Bot {bot_id} unsubscribed from topic '{topic}'")

    async def receive_message(self, bot_id: str, timeout: float = 1.0) -> Optional[Message]:
        """
        Receive next message for a bot.

        Args:
            bot_id: Bot ID to receive message for
            timeout: Timeout in seconds

        Returns:
            Next message or None if timeout
        """
        if bot_id not in self.bot_queues:
            logger.warning(f"Bot {bot_id} not registered with message bus")
            return None

        try:
            priority, message = await asyncio.wait_for(
                self.bot_queues[bot_id].get(),
                timeout=timeout
            )
            logger.debug(f"Bot {bot_id} received message {message.message_id}")
            return message

        except asyncio.TimeoutError:
            return None

    async def query(
        self,
        sender: str,
        recipient: str,
        query_content: Dict[str, Any],
        timeout: float = 10.0
    ) -> Optional[Message]:
        """
        Send a query and wait for response (request-response pattern).

        Args:
            sender: Sender bot ID
            recipient: Recipient bot ID
            query_content: Query content
            timeout: Timeout for response

        Returns:
            Response message or None if timeout
        """
        # Send query
        query_msg = await self.send_message(
            sender=sender,
            recipient=recipient,
            message_type=MessageType.QUERY,
            content=query_content,
            priority=3  # Higher priority for queries
        )

        # Wait for response
        start_time = asyncio.get_event_loop().time()
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            response = await self.receive_message(sender, timeout=0.5)

            if response and response.reply_to == query_msg.message_id:
                return response

        logger.warning(f"Query {query_msg.message_id} timed out after {timeout}s")
        return None

    def _update_stats(self, message: Message) -> None:
        """Update message statistics"""
        self.stats["total_messages"] += 1

        msg_type = message.message_type.value
        if msg_type not in self.stats["messages_by_type"]:
            self.stats["messages_by_type"][msg_type] = 0
        self.stats["messages_by_type"][msg_type] += 1

        if message.sender not in self.stats["messages_by_sender"]:
            self.stats["messages_by_sender"][message.sender] = 0
        self.stats["messages_by_sender"][message.sender] += 1

    def _add_to_history(self, message: Message) -> None:
        """Add message to history"""
        self.message_history.append(message)

        # Trim history if needed
        if len(self.message_history) > self.max_history:
            self.message_history = self.message_history[-self.max_history:]

    def get_stats(self) -> Dict[str, Any]:
        """Get message bus statistics"""
        return {
            **self.stats,
            "registered_bots": len(self.bot_queues),
            "active_subscriptions": {
                topic: len(subs) for topic, subs in self.subscriptions.items()
            },
            "queue_sizes": {
                bot_id: queue.qsize() for bot_id, queue in self.bot_queues.items()
            }
        }

    def get_message_history(
        self,
        sender: Optional[str] = None,
        recipient: Optional[str] = None,
        message_type: Optional[MessageType] = None,
        limit: int = 50
    ) -> List[Message]:
        """
        Get message history with optional filtering.

        Args:
            sender: Filter by sender
            recipient: Filter by recipient
            message_type: Filter by message type
            limit: Maximum messages to return

        Returns:
            List of messages
        """
        filtered = self.message_history

        if sender:
            filtered = [m for m in filtered if m.sender == sender]

        if recipient:
            filtered = [m for m in filtered if m.recipient == recipient]

        if message_type:
            filtered = [m for m in filtered if m.message_type == message_type]

        return filtered[-limit:]

    async def clear_queues(self) -> None:
        """Clear all message queues"""
        for bot_id, queue in self.bot_queues.items():
            while not queue.empty():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    break

        logger.info("All message queues cleared")
