#!/usr/bin/env python3
"""Test bot orchestration with GPT-5."""
import sys
import asyncio
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

print("=" * 60)
print("Testing Bot Orchestration with GPT-5")
print("=" * 60)

async def test_bot_basic_task():
    """Test basic bot task processing."""
    from config import Config
    from bots.core.llm_manager import get_llm_manager
    from bots.core.task_queue import TaskQueue
    from bots.core.communication import MessageBus
    from bots.knowledge.knowledge_base import KnowledgeBase
    from bots.tools.engine_api import EngineAPI
    from bots.core.orchestrator import OrchestratorBot
    from bots.core.bot_base import TaskPriority

    print("\n[Step 1] Initializing LLM Manager...")
    llm_manager = get_llm_manager()
    info = llm_manager.get_info()
    print(f"  Provider: {info['provider']}")
    print(f"  Model: {info['model']}")
    print(f"  Initialized: {info['initialized']}")

    print("\n[Step 2] Initializing supporting systems...")
    task_queue = TaskQueue()
    message_bus = MessageBus()
    knowledge_base = KnowledgeBase(
        data_dir=str(Config.KNOWLEDGE_DB_PATH)
    )
    engine_api = EngineAPI()

    print("\n[Step 3] Creating orchestrator bot...")
    orchestrator = OrchestratorBot(
        llm=llm_manager,
        tools=[],
        task_queue=task_queue,
        knowledge_base=knowledge_base,
        engine_api=engine_api,
        message_bus=message_bus
    )
    print(f"  Orchestrator ID: {orchestrator.bot_id}")
    print(f"  Orchestrator type: {orchestrator.bot_type}")

    print("\n[Step 4] Testing LLM query...")
    try:
        # Test a simple LLM query
        messages = [
            {"role": "system", "content": orchestrator.get_system_prompt()},
            {"role": "user", "content": "Create a simple test enemy called 'Test Bug' with 50 health"}
        ]

        print("  Querying LLM...")
        response = llm_manager.generate(messages, max_tokens=2000)
        print(f"  LLM Response: {response[:200]}...")
        print(f"  Response length: {len(response)} characters")

    except Exception as e:
        print(f"  [ERROR] LLM query failed: {e}")
        return False

    print("\n[Step 5] Testing task decomposition...")
    try:
        prompt = "Add a glowing particle effect to the player"
        result = await orchestrator.process_mcp_prompt(prompt)

        print(f"  Success: {result.get('success')}")
        print(f"  Operation ID: {result.get('operation_id')}")
        if result.get('result'):
            final_result = result['result']
            print(f"  Subtasks: {final_result.get('total_subtasks', 0)}")
            print(f"  Overall success: {final_result.get('overall_success', False)}")

    except Exception as e:
        print(f"  [ERROR] Task processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n[Step 6] Getting orchestrator status...")
    status = orchestrator.get_status()
    print(f"  Is running: {status['is_running']}")
    print(f"  Completed tasks: {status['completed_tasks_count']}")
    print(f"  Monitored boundaries: {status['monitored_boundaries']}")

    return True


async def main():
    """Main test function."""
    try:
        success = await test_bot_basic_task()

        if success:
            print("\n" + "=" * 60)
            print("Bot orchestration test PASSED!")
            print("=" * 60)
            return 0
        else:
            print("\n" + "=" * 60)
            print("Bot orchestration test FAILED")
            print("=" * 60)
            return 1

    except Exception as e:
        print(f"\n[CRITICAL ERROR] {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
