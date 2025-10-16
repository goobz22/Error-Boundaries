"""
Example Usage of the Error Boundaries Multi-Agent Bot Framework

This demonstrates how to set up and use the bot framework.
"""

import asyncio
import logging
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Import framework components
from core.task_queue import TaskQueue
from core.communication import MessageBus
from core.orchestrator import OrchestratorBot
from tools.engine_api import EngineAPI

from specialists.rendering_bot import RenderingBot
from specialists.mechanics_bot import MechanicsBot
from specialists.story_bot import StoryBot
from specialists.data_bot import DataBot
from specialists.testing_bot import TestingBot
from specialists.asset_bot import AssetBot


class BotFramework:
    """Main framework coordinator"""

    def __init__(self):
        """Initialize the framework"""
        # Shared infrastructure
        self.task_queue = TaskQueue()
        self.message_bus = MessageBus()
        self.engine_api = EngineAPI()
        self.knowledge_base = {}

        # Initialize LLM Manager
        from core.llm_manager import get_llm_manager
        self.llm = get_llm_manager()
        print(f"LLM Manager initialized: {self.llm.get_info()}")

        # Initialize bots
        self.orchestrator: Optional[OrchestratorBot] = None
        self.specialists = {}

    def initialize(self):
        """Initialize all bots"""
        print("Initializing Error Boundaries Multi-Agent Framework...")

        # Create orchestrator
        self.orchestrator = OrchestratorBot(
            llm=self.llm,
            tools=[],
            task_queue=self.task_queue,
            knowledge_base=self.knowledge_base,
            engine_api=self.engine_api,
            message_bus=self.message_bus
        )

        # Create specialist bots
        self.specialists = {
            "rendering": RenderingBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
            "mechanics": MechanicsBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
            "story": StoryBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
            "data": DataBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
            "testing": TestingBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
            "asset": AssetBot(
                llm=self.llm,
                tools=[],
                task_queue=self.task_queue,
                knowledge_base=self.knowledge_base,
                engine_api=self.engine_api,
                message_bus=self.message_bus
            ),
        }

        # Register all bots with message bus
        self.message_bus.register_bot(self.orchestrator.bot_id)
        for bot in self.specialists.values():
            self.message_bus.register_bot(bot.bot_id)

        print(f"Framework initialized with {len(self.specialists)} specialist bots")

    async def start_bots(self):
        """Start all bot processing loops"""
        print("Starting bot processing loops...")

        # Start all specialists
        tasks = [bot.start() for bot in self.specialists.values()]
        await asyncio.gather(*tasks, return_exceptions=True)

    async def stop_bots(self):
        """Stop all bots"""
        print("Stopping bots...")

        # Stop orchestrator
        if self.orchestrator:
            await self.orchestrator.stop()

        # Stop all specialists
        for bot in self.specialists.values():
            await bot.stop()

        print("All bots stopped")

    async def process_prompt(self, prompt: str, context: Optional[dict] = None):
        """
        Process a user prompt through the orchestrator.

        Args:
            prompt: User prompt
            context: Optional context dictionary

        Returns:
            Result from orchestrator
        """
        if not self.orchestrator:
            raise RuntimeError("Framework not initialized")

        print(f"\nProcessing prompt: {prompt}\n")

        result = await self.orchestrator.process_mcp_prompt(prompt, context)

        print(f"\nResult: {result}\n")

        return result

    def get_status(self):
        """Get status of all bots"""
        status = {
            "orchestrator": self.orchestrator.get_status() if self.orchestrator else None,
            "specialists": {
                name: bot.get_status()
                for name, bot in self.specialists.items()
            },
            "task_queue": self.task_queue.get_queue_stats(),
            "message_bus": self.message_bus.get_stats(),
            "engine": asyncio.run(self.engine_api.get_stats())
        }

        return status


async def example_basic_usage():
    """Example: Basic framework usage"""
    print("="*80)
    print("Example 1: Basic Framework Usage")
    print("="*80)

    framework = BotFramework()
    framework.initialize()

    # Process a simple prompt
    result = await framework.process_prompt(
        "Create a glowing particle effect for a magic spell"
    )

    # Get framework status
    print("\nFramework Status:")
    print(f"Queue Stats: {framework.task_queue.get_queue_stats()}")

    # Give bots time to process
    await asyncio.sleep(2)


async def example_complex_request():
    """Example: Complex multi-domain request"""
    print("\n" + "="*80)
    print("Example 2: Complex Multi-Domain Request")
    print("="*80)

    framework = BotFramework()
    framework.initialize()

    # Start bot processing loops in background
    bot_task = asyncio.create_task(framework.start_bots())

    # Process a complex prompt that requires multiple specialists
    result = await framework.process_prompt(
        "Create a combat system with visual effects, sound, and a save system"
    )

    # Wait a bit for processing
    await asyncio.sleep(3)

    # Check individual specialist stats
    print("\nSpecialist Stats:")
    for name, bot in framework.specialists.items():
        print(f"  {name}: {bot.get_status()}")

    # Stop bots
    await framework.stop_bots()


async def example_boundary_creation():
    """Example: Creating boundaries and entities"""
    print("\n" + "="*80)
    print("Example 3: Boundary and Entity Management")
    print("="*80)

    framework = BotFramework()
    framework.initialize()

    # Create a boundary directly via engine API
    boundary = await framework.engine_api.create_boundary(
        name="Magic System Boundary",
        boundary_type="mechanics",
        rules=[
            {"rule": "magic_points_required", "value": True},
            {"rule": "max_spell_level", "value": 10}
        ]
    )

    print(f"Created boundary: {boundary.boundary_id}")

    # Check boundary health
    health = await framework.engine_api.get_boundary_health(boundary.boundary_id)
    print(f"Boundary health: {health}")

    # Create entities in the boundary
    spell_entity = await framework.engine_api.add_entity(
        entity_type="spell",
        name="Fireball",
        attributes={
            "damage": 50,
            "cost": 20,
            "level": 5
        },
        boundary_id=boundary.boundary_id
    )

    print(f"Created spell entity: {spell_entity.entity_id}")

    # Query entities
    entities = await framework.engine_api.query_entities(boundary_id=boundary.boundary_id)
    print(f"Found {len(entities)} entities in boundary")


async def example_inter_bot_communication():
    """Example: Inter-bot communication"""
    print("\n" + "="*80)
    print("Example 4: Inter-Bot Communication")
    print("="*80)

    framework = BotFramework()
    framework.initialize()

    # Send a direct message between bots
    rendering_bot = framework.specialists["rendering"]
    mechanics_bot = framework.specialists["mechanics"]

    await framework.message_bus.send_message(
        sender=rendering_bot.bot_id,
        recipient=mechanics_bot.bot_id,
        message_type=framework.message_bus.MessageType.QUERY,
        content={
            "question": "What visual effects are needed for the new combat system?"
        }
    )

    print("Message sent from rendering bot to mechanics bot")

    # Broadcast a message
    await framework.message_bus.broadcast(
        sender=framework.orchestrator.bot_id,
        message_type=framework.message_bus.MessageType.COORDINATION,
        content={
            "announcement": "New game feature in development"
        }
    )

    print("Broadcast sent to all bots")

    # Check message stats
    print(f"Message bus stats: {framework.message_bus.get_stats()}")


async def main():
    """Run all examples"""
    print("\n" + "="*80)
    print("Error Boundaries Multi-Agent Bot Framework - Examples")
    print("="*80 + "\n")

    # Run examples
    await example_basic_usage()
    await example_complex_request()
    await example_boundary_creation()
    await example_inter_bot_communication()

    print("\n" + "="*80)
    print("Examples Complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())
