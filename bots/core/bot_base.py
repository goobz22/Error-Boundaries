"""
Bot Base Class for Error Boundaries Multi-Agent Framework

This module provides the abstract base class for all bots in the system.
Each bot has access to an LLM, tools, task queue, knowledge base, and engine API.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging
import threading
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4


@dataclass
class Task:
    """Represents a task for a bot to execute"""
    task_id: str
    task_type: str
    description: str
    priority: TaskPriority
    data: Dict[str, Any]
    assigned_to: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    def __lt__(self, other):
        """Compare tasks by priority for queue ordering"""
        return self.priority.value < other.priority.value


@dataclass
class BoundaryAlert:
    """Alert about boundary corruption or issues"""
    alert_id: str
    boundary_id: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    description: str
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False


class Bot(ABC):
    """
    Abstract base class for all bots in the Error Boundaries framework.

    Each bot is an autonomous agent that can:
    - Process tasks from a queue
    - Monitor game boundaries for corruption
    - Interact with the game engine via API
    - Communicate with other bots
    - Use LLM for decision making
    """

    def __init__(
        self,
        bot_id: str,
        bot_type: str,
        llm: Any,
        tools: List[Any],
        task_queue: 'TaskQueue',
        knowledge_base: Dict[str, Any],
        engine_api: 'EngineAPI',
        message_bus: Optional['MessageBus'] = None
    ):
        """
        Initialize a bot instance.

        Args:
            bot_id: Unique identifier for this bot
            bot_type: Type/role of the bot (e.g., 'orchestrator', 'rendering')
            llm: Language model instance for reasoning
            tools: List of tools this bot can use
            task_queue: Queue for receiving tasks
            knowledge_base: Shared knowledge base dictionary
            engine_api: API for interacting with game engine
            message_bus: Optional message bus for inter-bot communication
        """
        self.bot_id = bot_id
        self.bot_type = bot_type
        self.llm = llm
        self.tools = tools
        self.task_queue = task_queue
        self.knowledge_base = knowledge_base
        self.engine_api = engine_api
        self.message_bus = message_bus

        # Bot state
        self.is_running = False
        self.current_task: Optional[Task] = None
        self.completed_tasks: List[Task] = []
        self.monitored_boundaries: Set[str] = set()

        logger.info(f"Bot initialized: {self.bot_id} (type: {self.bot_type})")

    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Return the system prompt that defines this bot's role and capabilities.

        This prompt is used to instruct the LLM about the bot's responsibilities,
        knowledge domain, and decision-making guidelines.

        Returns:
            System prompt string
        """
        pass

    async def start(self) -> None:
        """Start the bot's main processing loop"""
        self.is_running = True
        logger.info(f"Bot {self.bot_id} starting...")

        # Start concurrent tasks
        await asyncio.gather(
            self._process_task_loop(),
            self._monitor_boundaries_loop(),
            return_exceptions=True
        )

    def start_worker(self) -> None:
        """Start the bot in a background thread with its own event loop."""
        def run_in_thread():
            """Run the bot's async start() method in a new event loop."""
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(self.start())
            except Exception as e:
                logger.error(f"Bot {self.bot_id} worker error: {e}", exc_info=True)
            finally:
                loop.close()

        # Start the thread
        thread = threading.Thread(
            target=run_in_thread,
            daemon=True,
            name=f"Bot-{self.bot_id}"
        )
        thread.start()
        logger.info(f"Bot {self.bot_id} worker thread started")

    async def stop(self) -> None:
        """Stop the bot gracefully"""
        logger.info(f"Bot {self.bot_id} stopping...")
        self.is_running = False

        # Wait for current task to complete
        if self.current_task:
            logger.info(f"Waiting for current task {self.current_task.task_id} to complete...")
            await asyncio.sleep(0.5)  # Give it a moment to wrap up

    async def _process_task_loop(self) -> None:
        """Main loop for processing tasks from the queue"""
        while self.is_running:
            try:
                # Get next task from queue (with timeout to allow checking is_running)
                task = await self.task_queue.get_task(self.bot_type, timeout=1.0)

                if task:
                    await self.process_task(task)

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error in task processing loop for {self.bot_id}: {e}", exc_info=True)
                await asyncio.sleep(1.0)

    async def process_task(self, task: Task) -> Dict[str, Any]:
        """
        Process a task using LLM and available tools.

        Args:
            task: Task to process

        Returns:
            Result dictionary with task outcome
        """
        self.current_task = task
        task.assigned_to = self.bot_id

        logger.info(f"Bot {self.bot_id} processing task {task.task_id}: {task.description}")

        try:
            # Build context for LLM
            context = self._build_task_context(task)

            # Get LLM decision/response
            response = await self._query_llm(context)

            # Execute actions based on LLM response
            result = await self._execute_actions(response, task)

            # Mark task complete
            task.completed_at = datetime.now()
            task.result = result
            self.completed_tasks.append(task)

            # Notify task queue that task is complete
            self.task_queue.mark_completed(task.task_id, success=result.get("success", True))

            logger.info(f"Bot {self.bot_id} completed task {task.task_id}")

            return result

        except Exception as e:
            logger.error(f"Bot {self.bot_id} error processing task {task.task_id}: {e}", exc_info=True)
            task.error = str(e)
            task.completed_at = datetime.now()

            # Notify task queue that task failed
            self.task_queue.mark_completed(task.task_id, success=False)

            return {"success": False, "error": str(e)}

        finally:
            self.current_task = None

    async def monitor_boundary(self, boundary_id: str) -> Optional[BoundaryAlert]:
        """
        Monitor a specific boundary for corruption or issues.

        Args:
            boundary_id: ID of boundary to monitor

        Returns:
            BoundaryAlert if issue detected, None otherwise
        """
        try:
            # Query boundary health from engine
            health = await self.engine_api.get_boundary_health(boundary_id)

            if health["status"] != "healthy":
                alert = BoundaryAlert(
                    alert_id=str(uuid.uuid4()),
                    boundary_id=boundary_id,
                    severity=health["severity"],
                    description=health["description"]
                )

                logger.warning(f"Boundary alert: {alert.description}")

                # Notify other bots via message bus
                if self.message_bus:
                    await self.message_bus.broadcast({
                        "type": "boundary_alert",
                        "alert": alert,
                        "from": self.bot_id
                    })

                return alert

            return None

        except Exception as e:
            logger.error(f"Error monitoring boundary {boundary_id}: {e}", exc_info=True)
            return None

    async def _monitor_boundaries_loop(self) -> None:
        """Loop that periodically monitors assigned boundaries"""
        while self.is_running:
            try:
                for boundary_id in self.monitored_boundaries:
                    await self.monitor_boundary(boundary_id)

                # Check every 5 seconds
                await asyncio.sleep(5.0)

            except Exception as e:
                logger.error(f"Error in boundary monitoring loop for {self.bot_id}: {e}", exc_info=True)
                await asyncio.sleep(5.0)

    def _build_task_context(self, task: Task) -> str:
        """Build context string for LLM query"""
        context_parts = [
            f"System Prompt:\n{self.get_system_prompt()}\n",
            f"Task Type: {task.task_type}",
            f"Task Description: {task.description}",
            f"Task Priority: {task.priority.name}",
            f"Task Data: {task.data}",
            f"\nKnowledge Base Context:",
            f"- Available tools: {[tool.__class__.__name__ for tool in self.tools]}",
            f"- Relevant knowledge: {self._get_relevant_knowledge(task)}"
        ]

        return "\n".join(context_parts)

    def _get_relevant_knowledge(self, task: Task) -> Dict[str, Any]:
        """Extract relevant knowledge from knowledge base for this task"""
        # Basic implementation - can be enhanced with semantic search
        relevant = {}

        # knowledge_base is a KnowledgeBase object, not a dict
        # For now, return empty dict - can be enhanced later with actual queries
        try:
            if hasattr(self.knowledge_base, 'query'):
                # If knowledge base has a query method, use it
                results = self.knowledge_base.query(task.task_type)
                if results:
                    relevant[task.task_type] = results
        except Exception as e:
            logger.debug(f"Could not query knowledge base: {e}")

        return relevant

    async def _query_llm(self, context: str) -> Dict[str, Any]:
        """
        Query the LLM with context and get structured response.

        Args:
            context: Context string for LLM

        Returns:
            Structured response from LLM
        """
        if self.llm is None:
            logger.warning("No LLM configured, using rule-based fallback")
            return {"action": "execute", "reasoning": "Rule-based execution"}

        try:
            # Build messages for LLM
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": context}
            ]

            # Query LLM asynchronously
            response_text = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.llm.generate(messages, max_tokens=2000, temperature=0.7)
            )

            # Parse response into structured format
            # For now, return as-is. Could add JSON parsing if LLM returns structured data
            return {
                "action": "execute",
                "reasoning": response_text,
                "steps": []
            }

        except Exception as e:
            logger.error(f"Error querying LLM: {e}")
            return {"action": "error", "error": str(e)}

    async def _execute_actions(self, llm_response: Dict[str, Any], task: Task) -> Dict[str, Any]:
        """
        Execute actions based on LLM response.

        Args:
            llm_response: Response from LLM
            task: Original task

        Returns:
            Execution result
        """
        # This is where the bot would use its tools to execute the plan
        # Subclasses can override this for specialized behavior

        if llm_response.get("action") == "error":
            return {"success": False, "error": llm_response.get("error")}

        # Basic execution - delegate to specialized method if exists
        handler_method = f"_handle_{task.task_type}"
        if hasattr(self, handler_method):
            handler = getattr(self, handler_method)
            return await handler(task, llm_response)

        return {
            "success": True,
            "message": "Task processed",
            "llm_response": llm_response
        }

    def add_monitored_boundary(self, boundary_id: str) -> None:
        """Add a boundary to monitor"""
        self.monitored_boundaries.add(boundary_id)
        logger.info(f"Bot {self.bot_id} now monitoring boundary {boundary_id}")

    def remove_monitored_boundary(self, boundary_id: str) -> None:
        """Remove a boundary from monitoring"""
        self.monitored_boundaries.discard(boundary_id)
        logger.info(f"Bot {self.bot_id} stopped monitoring boundary {boundary_id}")

    def get_status(self) -> Dict[str, Any]:
        """Get current status of this bot"""
        return {
            "bot_id": self.bot_id,
            "bot_type": self.bot_type,
            "is_running": self.is_running,
            "current_task": self.current_task.task_id if self.current_task else None,
            "completed_tasks_count": len(self.completed_tasks),
            "monitored_boundaries": list(self.monitored_boundaries)
        }
