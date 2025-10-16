"""
Task Queue for Error Boundaries Multi-Agent Framework

Manages task distribution and prioritization for bot agents.
"""

import asyncio
from typing import Optional, Dict, List, Set
from dataclasses import dataclass
import logging
from collections import defaultdict

from .bot_base import Task, TaskPriority

logger = logging.getLogger(__name__)


class TaskQueue:
    """
    Manages task queues for different bot types with priority support.

    Tasks are organized by bot type and prioritized using asyncio.PriorityQueue.
    """

    def __init__(self):
        """Initialize task queue system"""
        # Separate queue for each bot type
        self.queues: Dict[str, asyncio.PriorityQueue] = defaultdict(asyncio.PriorityQueue)

        # Track all tasks
        self.all_tasks: Dict[str, Task] = {}
        self.pending_tasks: Set[str] = set()
        self.completed_tasks: Set[str] = set()

        # Statistics
        self.stats = {
            "total_submitted": 0,
            "total_completed": 0,
            "total_failed": 0
        }

        logger.info("TaskQueue initialized")

    async def submit_task(
        self,
        task_type: str,
        description: str,
        data: Dict,
        priority: TaskPriority = TaskPriority.MEDIUM,
        target_bot_type: Optional[str] = None
    ) -> Task:
        """
        Submit a new task to the queue.

        Args:
            task_type: Type of task
            description: Human-readable task description
            data: Task data dictionary
            priority: Task priority level
            target_bot_type: Specific bot type to handle this (if None, use task_type)

        Returns:
            Created Task object
        """
        import uuid

        task = Task(
            task_id=str(uuid.uuid4()),
            task_type=task_type,
            description=description,
            priority=priority,
            data=data
        )

        # Determine which bot type should handle this
        bot_type = target_bot_type or task_type

        # Add to queue
        await self.queues[bot_type].put((priority.value, task))

        # Track task
        self.all_tasks[task.task_id] = task
        self.pending_tasks.add(task.task_id)
        self.stats["total_submitted"] += 1

        logger.info(f"Task submitted: {task.task_id} ({task_type}) with priority {priority.name} to {bot_type}")

        return task

    async def get_task(self, bot_type: str, timeout: float = 1.0) -> Optional[Task]:
        """
        Get next task for a specific bot type.

        Args:
            bot_type: Type of bot requesting task
            timeout: Timeout in seconds

        Returns:
            Next task or None if timeout
        """
        try:
            # Get from priority queue
            priority, task = await asyncio.wait_for(
                self.queues[bot_type].get(),
                timeout=timeout
            )

            logger.debug(f"Task {task.task_id} retrieved by {bot_type} bot")
            return task

        except asyncio.TimeoutError:
            return None

    def mark_completed(self, task_id: str, success: bool = True) -> None:
        """
        Mark a task as completed.

        Args:
            task_id: ID of completed task
            success: Whether task completed successfully
        """
        if task_id in self.pending_tasks:
            self.pending_tasks.remove(task_id)
            self.completed_tasks.add(task_id)

            if success:
                self.stats["total_completed"] += 1
            else:
                self.stats["total_failed"] += 1

            logger.info(f"Task {task_id} marked as {'completed' if success else 'failed'}")

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """
        Get status of a specific task.

        Args:
            task_id: Task ID to query

        Returns:
            Task status dictionary or None if not found
        """
        task = self.all_tasks.get(task_id)
        if not task:
            return None

        status = "unknown"
        if task_id in self.pending_tasks:
            status = "pending"
        elif task_id in self.completed_tasks:
            status = "completed" if task.error is None else "failed"

        return {
            "task_id": task.task_id,
            "status": status,
            "task_type": task.task_type,
            "priority": task.priority.name,
            "description": task.description,
            "assigned_to": task.assigned_to,
            "created_at": task.created_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "error": task.error
        }

    def get_queue_stats(self) -> Dict:
        """
        Get statistics about the queue.

        Returns:
            Statistics dictionary
        """
        queue_sizes = {
            bot_type: queue.qsize()
            for bot_type, queue in self.queues.items()
        }

        return {
            "total_submitted": self.stats["total_submitted"],
            "total_completed": self.stats["total_completed"],
            "total_failed": self.stats["total_failed"],
            "pending_count": len(self.pending_tasks),
            "queue_sizes": queue_sizes,
            "registered_bot_types": list(self.queues.keys())
        }

    async def clear_queue(self, bot_type: Optional[str] = None) -> int:
        """
        Clear tasks from queue(s).

        Args:
            bot_type: Specific bot type to clear, or None for all

        Returns:
            Number of tasks cleared
        """
        cleared = 0

        if bot_type:
            # Clear specific queue
            queues_to_clear = [bot_type]
        else:
            # Clear all queues
            queues_to_clear = list(self.queues.keys())

        for bt in queues_to_clear:
            if bt in self.queues:
                while not self.queues[bt].empty():
                    try:
                        self.queues[bt].get_nowait()
                        cleared += 1
                    except asyncio.QueueEmpty:
                        break

        logger.info(f"Cleared {cleared} tasks from queue(s)")
        return cleared

    def get_pending_tasks(self, bot_type: Optional[str] = None) -> List[Task]:
        """
        Get list of pending tasks.

        Args:
            bot_type: Filter by bot type, or None for all

        Returns:
            List of pending tasks
        """
        pending = []

        for task_id in self.pending_tasks:
            task = self.all_tasks[task_id]
            if bot_type is None or task.task_type == bot_type:
                pending.append(task)

        return sorted(pending, key=lambda t: t.priority.value)
