"""
Orchestrator Bot for Error Boundaries Multi-Agent Framework

The orchestrator receives high-level prompts from MCP and coordinates
specialist bots to complete complex tasks.
"""

from typing import Any, Dict, List, Optional
import asyncio
import logging
from datetime import datetime

from .bot_base import Bot, Task, TaskPriority
from .communication import MessageBus, MessageType

logger = logging.getLogger(__name__)


class OrchestratorBot(Bot):
    """
    Orchestrator Bot - The coordinator of the multi-agent system.

    Responsibilities:
    - Receive high-level prompts from MCP server
    - Decompose complex tasks into subtasks
    - Assign tasks to appropriate specialist bots
    - Monitor task execution and progress
    - Coordinate between specialists
    - Handle failures and retries
    - Synthesize results and report back
    """

    def __init__(
        self,
        llm: Any,
        tools: List[Any],
        task_queue: 'TaskQueue',
        knowledge_base: Dict[str, Any],
        engine_api: 'EngineAPI',
        message_bus: MessageBus
    ):
        """Initialize the orchestrator bot"""
        super().__init__(
            bot_id="orchestrator-001",
            bot_type="orchestrator",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Track specialist bots
        self.specialists: Dict[str, str] = {
            "rendering": "rendering-bot-001",
            "mechanics": "mechanics-bot-001",
            "story": "story-bot-001",
            "data": "data-bot-001",
            "testing": "testing-bot-001",
            "asset": "asset-bot-001"
        }

        # Track active operations
        self.active_operations: Dict[str, Dict[str, Any]] = {}

        logger.info("OrchestratorBot initialized")

    def get_system_prompt(self) -> str:
        """Return the orchestrator's system prompt"""
        return """You are the Orchestrator Bot for the Error Boundaries game engine.

Your role is to coordinate a team of specialist bots to accomplish complex game development tasks.

CAPABILITIES:
- You can decompose high-level requests into specific subtasks
- You understand game development across multiple domains
- You coordinate specialists: rendering, mechanics, story, data, testing, and assets
- You monitor boundary health and coordinate responses to corruption
- You synthesize results from multiple specialists

SPECIALISTS AVAILABLE:
1. Rendering Bot - Handles graphics, UI, visual effects, shaders
2. Mechanics Bot - Implements game mechanics, physics, interactions
3. Story Bot - Manages narrative, dialogue, quests, characters
4. Data Bot - Handles data structures, serialization, state management
5. Testing Bot - Creates and runs tests, validates functionality
6. Asset Bot - Manages art assets, audio, resources

DECISION PROCESS:
1. Analyze the high-level request
2. Break it down into domain-specific subtasks
3. Assign each subtask to the appropriate specialist
4. Monitor progress and coordinate between specialists
5. Handle any errors or boundary violations
6. Synthesize results and validate completion

BOUNDARY AWARENESS:
- Always consider which boundaries are affected by changes
- Coordinate with specialists to prevent corruption
- Monitor boundary health during operations
- Escalate critical boundary issues immediately

COMMUNICATION:
- Be clear and specific in task assignments
- Provide context to specialists
- Request progress updates
- Coordinate dependencies between tasks

You are the conductor of this orchestra. Make intelligent decisions about task decomposition
and specialist assignment. Ensure smooth coordination and successful completion of all tasks."""

    async def process_mcp_prompt(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a high-level prompt from MCP server.

        This is the main entry point for the orchestrator.

        Args:
            prompt: High-level prompt from user/MCP
            context: Optional context dictionary

        Returns:
            Result dictionary with operation status and outputs
        """
        logger.info(f"Orchestrator received MCP prompt: {prompt[:100]}...")

        operation_id = f"op-{datetime.now().timestamp()}"

        # Track this operation
        self.active_operations[operation_id] = {
            "prompt": prompt,
            "context": context or {},
            "status": "planning",
            "subtasks": [],
            "started_at": datetime.now(),
            "completed_at": None
        }

        try:
            # Step 1: Analyze and decompose the prompt
            subtasks = await self._decompose_prompt(prompt, context)

            self.active_operations[operation_id]["subtasks"] = subtasks
            self.active_operations[operation_id]["status"] = "executing"

            # Step 2: Execute subtasks
            results = await self._execute_subtasks(subtasks)

            # Step 3: Synthesize results
            final_result = await self._synthesize_results(subtasks, results)

            self.active_operations[operation_id]["status"] = "completed"
            self.active_operations[operation_id]["completed_at"] = datetime.now()
            self.active_operations[operation_id]["result"] = final_result

            logger.info(f"Orchestrator completed operation {operation_id}")

            return {
                "success": True,
                "operation_id": operation_id,
                "result": final_result
            }

        except Exception as e:
            logger.error(f"Orchestrator error in operation {operation_id}: {e}", exc_info=True)

            self.active_operations[operation_id]["status"] = "failed"
            self.active_operations[operation_id]["error"] = str(e)
            self.active_operations[operation_id]["completed_at"] = datetime.now()

            return {
                "success": False,
                "operation_id": operation_id,
                "error": str(e)
            }

    async def _decompose_prompt(self, prompt: str, context: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Decompose a high-level prompt into subtasks for specialists.

        Args:
            prompt: User prompt
            context: Optional context

        Returns:
            List of subtask definitions
        """
        logger.info("Decomposing prompt into subtasks...")

        # Build context for LLM
        llm_context = f"""
{self.get_system_prompt()}

USER REQUEST:
{prompt}

CONTEXT:
{context}

Analyze this request and decompose it into specific subtasks.
For each subtask, identify:
1. Which specialist should handle it (rendering/mechanics/story/data/testing/asset)
2. What specific action they should take
3. Priority level (critical/high/medium/low)
4. Dependencies on other subtasks

Provide a structured plan.
"""

        # Query LLM for task decomposition
        response = await self._query_llm(llm_context)

        # Parse response into subtasks
        # In production, this would use structured output from LLM
        # For now, create example subtasks based on prompt keywords

        subtasks = self._create_subtasks_from_prompt(prompt)

        logger.info(f"Decomposed into {len(subtasks)} subtasks")

        return subtasks

    def _create_subtasks_from_prompt(self, prompt: str) -> List[Dict[str, Any]]:
        """
        Create subtasks based on prompt keywords (simplified version).

        In production, this would be driven by LLM analysis.

        Args:
            prompt: User prompt

        Returns:
            List of subtasks
        """
        subtasks = []
        prompt_lower = prompt.lower()

        # Check for rendering-related tasks
        if any(word in prompt_lower for word in ["render", "visual", "graphics", "ui", "shader"]):
            subtasks.append({
                "specialist": "rendering",
                "task_type": "rendering",
                "description": f"Handle rendering aspects of: {prompt}",
                "priority": TaskPriority.HIGH,
                "data": {"prompt": prompt}
            })

        # Check for mechanics-related tasks
        if any(word in prompt_lower for word in ["mechanic", "physics", "gameplay", "interaction", "combat", "enemy", "attack", "damage", "spawn", "create", "make", "add"]):
            subtasks.append({
                "specialist": "mechanics",
                "task_type": "mechanics",
                "description": f"Implement mechanics for: {prompt}",
                "priority": TaskPriority.HIGH,
                "data": {"prompt": prompt}
            })

        # Check for story-related tasks
        if any(word in prompt_lower for word in ["story", "narrative", "dialogue", "character", "quest", "npc"]):
            subtasks.append({
                "specialist": "story",
                "task_type": "story",
                "description": f"Handle story elements of: {prompt}",
                "priority": TaskPriority.MEDIUM,
                "data": {"prompt": prompt}
            })

        # Check for data-related tasks
        if any(word in prompt_lower for word in ["data", "save", "load", "serialize", "state"]):
            subtasks.append({
                "specialist": "data",
                "task_type": "data",
                "description": f"Handle data aspects of: {prompt}",
                "priority": TaskPriority.MEDIUM,
                "data": {"prompt": prompt}
            })

        # Always add testing
        if subtasks:  # Only if there are other tasks
            subtasks.append({
                "specialist": "testing",
                "task_type": "testing",
                "description": f"Test implementation of: {prompt}",
                "priority": TaskPriority.MEDIUM,
                "data": {"prompt": prompt, "subtasks_to_test": [st["specialist"] for st in subtasks]}
            })

        # If no specific domain detected, create a general task
        if not subtasks:
            subtasks.append({
                "specialist": "mechanics",  # Default to mechanics
                "task_type": "general",
                "description": f"Implement: {prompt}",
                "priority": TaskPriority.MEDIUM,
                "data": {"prompt": prompt}
            })

        return subtasks

    async def _execute_subtasks(self, subtasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Execute subtasks by assigning them to specialists.

        Args:
            subtasks: List of subtask definitions

        Returns:
            List of results from each subtask
        """
        logger.info(f"Executing {len(subtasks)} subtasks...")

        # Submit all subtasks to task queue for specialist bots to pick up
        task_objects = []
        for i, subtask in enumerate(subtasks):
            logger.info(f"Submitting subtask {i+1}/{len(subtasks)} to {subtask['specialist']}: {subtask['description']}")
            task = await self.task_queue.submit_task(
                task_type=subtask["task_type"],
                description=subtask["description"],
                data=subtask["data"],
                priority=subtask["priority"],
                target_bot_type=subtask["specialist"]
            )
            task_objects.append(task)
            logger.info(f"  Task ID: {task.task_id}")

        # Wait for all tasks to complete
        results = []
        for i, task in enumerate(task_objects):
            logger.info(f"Waiting for subtask {i+1}/{len(task_objects)} to complete...")
            result = await self._wait_for_task_completion(task)
            results.append(result)
            logger.info(f"  Subtask {i+1} result: {result.get('success', 'unknown')}")

        logger.info(f"All {len(subtasks)} subtasks completed")

        return results

    async def _wait_for_task_completion(self, task: Task, timeout: float = 300.0) -> Dict[str, Any]:
        """
        Wait for a task to complete.

        Args:
            task: Task to wait for
            timeout: Timeout in seconds

        Returns:
            Task result
        """
        start_time = asyncio.get_event_loop().time()

        while (asyncio.get_event_loop().time() - start_time) < timeout:
            # Check if task is completed
            status = self.task_queue.get_task_status(task.task_id)

            if status and status["status"] == "completed":
                logger.info(f"Task {task.task_id} completed")
                return task.result or {}

            if status and status["status"] == "failed":
                logger.warning(f"Task {task.task_id} failed: {task.error}")
                return {"success": False, "error": task.error}

            # Wait a bit before checking again
            await asyncio.sleep(0.5)

        logger.error(f"Task {task.task_id} timed out after {timeout}s")
        return {"success": False, "error": "Task timed out"}

    async def _synthesize_results(
        self,
        subtasks: List[Dict[str, Any]],
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Synthesize results from multiple subtasks into final result.

        Args:
            subtasks: Original subtask definitions
            results: Results from each subtask

        Returns:
            Synthesized final result
        """
        logger.info("Synthesizing results from all subtasks...")

        # Check for failures
        failures = [
            (subtask, result)
            for subtask, result in zip(subtasks, results)
            if not result.get("success", True)
        ]

        if failures:
            logger.warning(f"{len(failures)} subtasks failed")

        # Build final result
        final_result = {
            "total_subtasks": len(subtasks),
            "successful": len(subtasks) - len(failures),
            "failed": len(failures),
            "subtask_results": [
                {
                    "specialist": subtask["specialist"],
                    "description": subtask["description"],
                    "success": result.get("success", True),
                    "result": result
                }
                for subtask, result in zip(subtasks, results)
            ]
        }

        # If all succeeded, overall success
        if len(failures) == 0:
            final_result["overall_success"] = True
            final_result["message"] = "All subtasks completed successfully"
        else:
            final_result["overall_success"] = False
            final_result["message"] = f"{len(failures)} subtasks failed"
            final_result["failures"] = [
                {
                    "specialist": subtask["specialist"],
                    "error": result.get("error", "Unknown error")
                }
                for subtask, result in failures
            ]

        return final_result

    async def _handle_boundary_alert(self, alert: 'BoundaryAlert') -> None:
        """
        Handle a boundary alert by coordinating response.

        Args:
            alert: Boundary alert to handle
        """
        logger.warning(f"Orchestrator handling boundary alert: {alert.description}")

        # Determine which specialists need to respond
        if alert.severity in ["high", "critical"]:
            # Critical issue - notify all specialists
            await self.message_bus.broadcast(
                sender=self.bot_id,
                message_type=MessageType.BOUNDARY_ALERT,
                content={
                    "alert": alert,
                    "action": "pause_and_assess"
                },
                priority=1
            )

            # Create recovery task
            await self.task_queue.submit_task(
                task_type="boundary_recovery",
                description=f"Recover boundary {alert.boundary_id}",
                data={"alert": alert},
                priority=TaskPriority.CRITICAL,
                target_bot_type="orchestrator"
            )

    def get_operation_status(self, operation_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of an operation.

        Args:
            operation_id: Operation ID

        Returns:
            Operation status or None if not found
        """
        return self.active_operations.get(operation_id)

    def get_active_operations(self) -> List[Dict[str, Any]]:
        """
        Get all active operations.

        Returns:
            List of active operations
        """
        return [
            {
                "operation_id": op_id,
                **op_data
            }
            for op_id, op_data in self.active_operations.items()
            if op_data["status"] in ["planning", "executing"]
        ]

    def process_command(self, command: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Synchronous wrapper for process_mcp_prompt.

        This method is called from the command prompt system (which runs in a regular thread).
        It creates an event loop and runs the async processing.

        Args:
            command: Command from user
            context: Optional context

        Returns:
            Result dictionary
        """
        logger.info(f"Processing command synchronously: {command}")

        try:
            # Create a new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                # Run the async method in the loop
                result = loop.run_until_complete(
                    self.process_mcp_prompt(command, context)
                )
                return result
            finally:
                loop.close()

        except Exception as e:
            logger.error(f"Error in process_command: {e}", exc_info=True)
            return {
                "success": False,
                "error": f"Command processing failed: {str(e)}"
            }
