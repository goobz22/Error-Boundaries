# Error Boundaries Multi-Agent Bot Framework

A production-ready multi-agent system for the Error Boundaries game engine. This framework uses specialized AI bots to collaboratively develop and maintain game features while preserving boundary integrity.

## Architecture Overview

The framework consists of:

### Core Components

1. **Bot Base Class** (`core/bot_base.py`)
   - Abstract base class for all bots
   - Async task processing
   - Boundary monitoring
   - LLM integration points
   - Tool management

2. **Orchestrator Bot** (`core/orchestrator.py`)
   - Receives high-level prompts from MCP
   - Decomposes tasks into subtasks
   - Assigns work to specialists
   - Monitors execution
   - Synthesizes results

3. **Message Bus** (`core/communication.py`)
   - Inter-bot messaging
   - Pub/sub pattern support
   - Request-response queries
   - Message history tracking

4. **Task Queue** (`core/task_queue.py`)
   - Priority-based task distribution
   - Per-bot-type queues
   - Task tracking and statistics

5. **Engine API** (`tools/engine_api.py`)
   - High-level game engine interface
   - Entity CRUD operations
   - Boundary management
   - Validation system
   - Change tracking

### Specialist Bots

Each specialist has deep expertise in their domain:

1. **Rendering Bot** (`specialists/rendering_bot.py`)
   - Graphics systems
   - UI/UX implementation
   - Shaders and visual effects
   - Performance optimization

2. **Mechanics Bot** (`specialists/mechanics_bot.py`)
   - Game mechanics
   - Physics systems
   - Interaction systems
   - Combat and gameplay

3. **Story Bot** (`specialists/story_bot.py`)
   - Narrative design
   - Character development
   - Dialogue systems
   - Quest design

4. **Data Bot** (`specialists/data_bot.py`)
   - Data structures
   - Serialization systems
   - Save/load functionality
   - Data validation

5. **Testing Bot** (`specialists/testing_bot.py`)
   - Test creation
   - Test execution
   - Boundary validation
   - Quality assurance

6. **Asset Bot** (`specialists/asset_bot.py`)
   - Asset management
   - Asset pipeline
   - Resource optimization
   - Loading systems

## Features

### Production Ready

- ✅ Full async/await support with asyncio
- ✅ Type hints throughout
- ✅ Comprehensive logging
- ✅ Error handling and recovery
- ✅ Clean abstractions and interfaces
- ✅ Modular, extensible design

### Boundary Awareness

- ✅ Each bot monitors boundary health
- ✅ Changes validated against boundaries
- ✅ Corruption detection and alerts
- ✅ Coordinated boundary recovery

### LangChain Integration

- ✅ LLM integration points in all bots
- ✅ System prompts define bot roles
- ✅ Context building for queries
- ✅ Structured response handling
- 🔄 Ready for API key configuration

## Quick Start

### Installation

```python
# No external dependencies required for basic usage
# For LLM integration, install:
pip install langchain openai
```

### Basic Usage

```python
import asyncio
from bots import BotFramework

async def main():
    # Initialize framework
    framework = BotFramework()
    framework.initialize()

    # Process a prompt
    result = await framework.process_prompt(
        "Create a magic spell system with visual effects"
    )

    print(result)

asyncio.run(main())
```

### With Bot Processing Loops

```python
import asyncio
from bots import BotFramework

async def main():
    framework = BotFramework()
    framework.initialize()

    # Start bot processing loops
    bot_task = asyncio.create_task(framework.start_bots())

    # Process multiple prompts
    await framework.process_prompt("Create a combat system")
    await framework.process_prompt("Add particle effects")

    # Wait for processing
    await asyncio.sleep(5)

    # Stop bots
    await framework.stop_bots()

asyncio.run(main())
```

## How It Works

### 1. User Submits Prompt

```
User → MCP → Orchestrator Bot
```

The orchestrator receives high-level requests through the MCP server.

### 2. Task Decomposition

```
Orchestrator → LLM Analysis → Subtasks
```

The orchestrator uses its LLM to analyze the request and break it into domain-specific subtasks.

### 3. Task Distribution

```
Orchestrator → Task Queue → Specialist Bots
```

Subtasks are submitted to the task queue and picked up by appropriate specialists.

### 4. Specialist Execution

```
Specialist Bot → LLM Decision → Engine API → Game Changes
```

Each specialist:
- Receives its task
- Queries its LLM for decisions
- Uses the Engine API to make changes
- Validates boundary integrity
- Reports results

### 5. Result Synthesis

```
Specialists → Results → Orchestrator → Synthesis → User
```

The orchestrator collects all results and synthesizes them into a final response.

## Example Workflow

### Creating a Combat Feature

1. **User Prompt**: "Create a sword combat system with hit effects and damage"

2. **Orchestrator Decomposes**:
   - Mechanics Bot: Implement combat mechanics and damage calculation
   - Rendering Bot: Create hit effects and animations
   - Asset Bot: Load sword model and sound effects
   - Testing Bot: Test combat system

3. **Specialists Execute**:
   - Each bot works on its assigned task
   - Bots communicate for coordination
   - Changes validated against boundaries

4. **Testing Validates**:
   - Testing bot runs tests
   - Verifies boundary integrity
   - Reports any issues

5. **Orchestrator Returns**:
   - Aggregated results
   - Success/failure status
   - Created entities and systems

## Configuration

### Adding LLM Integration

```python
from langchain.chat_models import ChatOpenAI

# Initialize with LLM
llm = ChatOpenAI(
    model="gpt-4",
    temperature=0.7,
    openai_api_key="your-key-here"
)

# Pass to framework
framework.llm = llm
```

### Custom Specialist

```python
from bots.core.bot_base import Bot

class CustomBot(Bot):
    def get_system_prompt(self):
        return "Your custom prompt here"

    async def _handle_custom_task(self, task, llm_response):
        # Your implementation
        pass
```

## API Reference

### OrchestratorBot

```python
async def process_mcp_prompt(prompt: str, context: dict) -> dict
```

Process a high-level prompt and coordinate specialists.

### Bot Base Class

```python
async def process_task(task: Task) -> dict
async def monitor_boundary(boundary_id: str) -> BoundaryAlert
def get_system_prompt() -> str  # Abstract
```

### Engine API

```python
async def add_entity(entity_type, name, attributes, ...) -> Entity
async def modify_entity(entity_id, updates) -> Entity
async def remove_entity(entity_id) -> bool
async def query_entities(filters...) -> List[Entity]
async def validate_change(change_type, data) -> ValidationResult
async def get_boundary_health(boundary_id) -> dict
```

### Message Bus

```python
async def send_message(sender, recipient, type, content) -> Message
async def broadcast(sender, type, content) -> Message
async def publish(sender, topic, content) -> Message
async def query(sender, recipient, content, timeout) -> Message
```

### Task Queue

```python
async def submit_task(type, description, data, priority) -> Task
async def get_task(bot_type, timeout) -> Task
def get_queue_stats() -> dict
```

## System Prompts

Each bot has a carefully crafted system prompt that defines:

- **Expertise**: What they know and can do
- **Responsibilities**: What they're accountable for
- **Tools**: What resources they can use
- **Decision Making**: How they should think
- **Boundary Considerations**: How to respect boundaries

Example (Rendering Bot):

```
You are the Rendering Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Graphics rendering systems and pipelines
- UI/UX design and implementation
- Visual effects (particles, lighting, post-processing)
...

RESPONSIBILITIES:
- Implement rendering components for entities
- Create visual effects for game events
...
```

## Testing

Run the example file to see the framework in action:

```bash
python example_usage.py
```

This runs several examples demonstrating:
- Basic prompt processing
- Complex multi-domain requests
- Boundary and entity management
- Inter-bot communication

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         MCP Server                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator Bot                         │
│  - Receives prompts                                         │
│  - Decomposes tasks                                         │
│  - Coordinates specialists                                  │
└──────────┬──────────────────────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────────┐
│                      Task Queue                             │
│  - Priority-based distribution                              │
│  - Per-bot-type queues                                      │
└──────┬───────────┬───────────┬──────────┬──────────┬────────┘
       │           │           │          │          │
       ▼           ▼           ▼          ▼          ▼
┌──────────┐ ┌──────────┐ ┌────────┐ ┌──────┐ ┌────────┐
│Rendering │ │Mechanics │ │ Story  │ │ Data │ │Testing │ ...
│   Bot    │ │   Bot    │ │  Bot   │ │ Bot  │ │  Bot   │
└────┬─────┘ └────┬─────┘ └───┬────┘ └──┬───┘ └───┬────┘
     │            │            │         │         │
     └────────────┴────────────┴─────────┴─────────┘
                         │
                         ▼
            ┌────────────────────────┐
            │     Message Bus        │
            │  - Inter-bot comms     │
            │  - Pub/sub support     │
            └────────┬───────────────┘
                     │
                     ▼
            ┌────────────────────────┐
            │     Engine API         │
            │  - Entity management   │
            │  - Boundary monitoring │
            │  - Validation          │
            └────────────────────────┘
```

## Future Enhancements

- [ ] LLM API key integration with LangChain
- [ ] Persistent storage for entities and boundaries
- [ ] Web UI for monitoring bot activity
- [ ] Advanced boundary recovery strategies
- [ ] Bot performance metrics and optimization
- [ ] Custom tool integration per specialist
- [ ] Multi-game support
- [ ] Real-time collaboration features

## License

This framework is part of the Error Boundaries game engine project.

## Support

For issues or questions, please refer to the main Error Boundaries documentation.

---

**Built with production quality in mind. Ready for game development at scale.**
