# Error Boundaries MCP Server

MCP (Model Context Protocol) server for integrating the Error Boundaries game engine with Claude Code.

## Overview

This MCP server exposes the Error Boundaries game engine's capabilities to Claude Code, enabling:

- **Natural language game modifications** - Send prompts to modify the game in real-time
- **Game state inspection** - Query entities, components, and system state
- **Boundary monitoring** - Track error boundary health and dependencies
- **Knowledge base queries** - Search game development concepts and best practices
- **Bot status tracking** - Monitor the multi-agent bot system
- **Error testing** - Force spawn errors for testing player debugging mechanics

## Architecture

```
mcp_server/
├── server.py              # Main MCP server with tool registration
├── protocol.py            # MCP protocol utilities
├── streaming.py           # Real-time event streaming
├── tools/                 # Tool implementations
│   ├── game_state.py      # Game state queries
│   ├── bot_status.py      # Bot system monitoring
│   ├── error_boundaries.py # Boundary health inspection
│   ├── prompt_handler.py  # Natural language prompt processing
│   └── knowledge_query.py # Knowledge base queries
└── requirements.txt       # Python dependencies
```

## Installation

### 1. Install MCP SDK

```bash
pip install mcp
```

### 2. Configure Claude Code

Add to your Claude Code MCP configuration:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "error-boundaries": {
      "command": "python",
      "args": [
        "C:\\Users\\Matt-PC\\Documents\\Error Boundaries\\mcp_server\\server.py"
      ],
      "env": {}
    }
  }
}
```

### 3. Start the Game Engine

The MCP server requires the game engine to be running. Initialize the server with:

```python
from mcp_server import ErrorBoundariesMCP
from engine.ecs.world import World
from engine.boundaries.registry import BoundaryRegistry
# ... other imports

# Create MCP server
mcp_server = ErrorBoundariesMCP()

# Initialize with engine components
await mcp_server.initialize_engine(
    world=world,
    boundary_registry=boundary_registry,
    knowledge_base=knowledge_base,
    orchestrator=orchestrator,
    engine_api=engine_api,
    task_queue=task_queue,
    message_bus=message_bus
)

# Run server
await mcp_server.run()
```

## Available Tools

### 1. `prompt_game_change`

Send natural language prompts to modify the game.

**Input:**
- `prompt` (string, required): Description of desired change
- `context` (object, optional): Additional context

**Example:**
```json
{
  "prompt": "Add a quest to collect 10 mushrooms",
  "context": {
    "priority": "medium"
  }
}
```

### 2. `get_game_state`

Query current game state.

**Input:**
- `filters` (object, optional): Filter options
  - `component_types`: Array of component types
  - `entity_ids`: Array of specific entity IDs
  - `limit`: Maximum entities to return

**Example:**
```json
{
  "filters": {
    "component_types": ["Transform", "Health"],
    "limit": 50
  }
}
```

### 3. `get_error_boundaries`

Get error boundary health and status.

**Input:**
- `boundary_name` (string, optional): Specific boundary to query
- `include_dependencies` (boolean, default: true): Include dependency info
- `health_threshold` (number, optional): Only return boundaries below threshold

**Example:**
```json
{
  "health_threshold": 0.7
}
```

### 4. `query_knowledge_base`

Query the knowledge base for game development concepts.

**Input:**
- `query` (string, required): Natural language query
- `n_results` (integer, default: 5): Number of results
- `filter` (object, optional): Metadata filters

**Example:**
```json
{
  "query": "how to implement a quest system",
  "n_results": 3
}
```

### 5. `get_bot_status`

Get bot system status.

**Input:**
- `bot_id` (string, optional): Specific bot to query
- `include_history` (boolean, default: false): Include operation history

**Example:**
```json
{
  "include_history": true
}
```

### 6. `force_spawn_error`

Force spawn an error for testing (use carefully!).

**Input:**
- `boundary` (string, required): Boundary name
- `error_type` (string, default: "validation"): Error type
- `severity` (string, default: "medium"): Severity level

**Example:**
```json
{
  "boundary": "rendering",
  "error_type": "corruption",
  "severity": "high"
}
```

## Usage Examples

### From Claude Code

Once configured, you can use the tools directly:

```
> Use the prompt_game_change tool to add a quest
```

```
> Check error boundary health with get_error_boundaries
```

```
> Query the knowledge base about quest systems
```

### Programmatic Usage

```python
from mcp_server.tools import handle_prompt, query_game_state

# Send a prompt
result = await handle_prompt(
    prompt="Create a new enemy that shoots fireballs",
    context={"priority": "high"},
    orchestrator=orchestrator_bot
)

# Query game state
state = query_game_state(
    world=world,
    filters={"component_types": ["Health"]}
)
```

## Real-time Streaming

The server supports real-time streaming of game events:

```python
from mcp_server.streaming import StreamingManager

# Create streaming manager
streaming = StreamingManager()

# Subscribe to events
async def on_boundary_health_change(event):
    print(f"Boundary health changed: {event}")

streaming.subscribe("boundary_health", on_boundary_health_change)

# Start monitoring
await streaming.start_monitoring(
    world=world,
    boundary_registry=boundary_registry,
    orchestrator=orchestrator,
    interval=1.0
)
```

## Error Handling

All tools return structured responses:

```json
{
  "success": true,
  "data": { ... },
  "timestamp": "2025-10-09T12:34:56"
}
```

On error:

```json
{
  "success": false,
  "error": "Error message",
  "timestamp": "2025-10-09T12:34:56"
}
```

## Development

### Running in Standalone Mode

For testing without the full game engine:

```bash
python server.py
```

**Warning:** Tools will fail until the engine is initialized via `initialize_engine()`.

### Adding New Tools

1. Create tool implementation in `tools/`
2. Define tool schema with `Tool()` from `mcp.types`
3. Register in `server.py` `list_tools()` handler
4. Add handler in `call_tool()` method

Example:

```python
# In tools/my_tool.py
from mcp.types import Tool

def my_tool_definition() -> Tool:
    return Tool(
        name="my_tool",
        description="My custom tool",
        inputSchema={
            "type": "object",
            "properties": {
                "param": {"type": "string"}
            }
        }
    )

async def my_tool_handler(param: str) -> Dict[str, Any]:
    return {"success": True, "result": param}
```

## Security Considerations

- **Force spawn error** tool can destabilize the game - use only for testing
- **Prompt handler** validates prompts to prevent dangerous operations
- All tool inputs are validated before processing
- Error messages don't expose internal implementation details

## Performance

- Tools respond within **1-5 seconds** for simple operations
- Complex prompts may take **30-60 seconds** depending on bot coordination
- Streaming updates run at **1 Hz** by default (configurable)
- Knowledge base queries are cached for performance

## Troubleshooting

### "Bot system not initialized"

The game engine hasn't initialized the MCP server. Call `initialize_engine()` with all required components.

### "Boundary registry not initialized"

Same as above - ensure all engine components are passed to `initialize_engine()`.

### Tools not appearing in Claude Code

Check your `claude_desktop_config.json` configuration and restart Claude Code.

### Server crashes on startup

Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Future Enhancements

- [ ] Bidirectional streaming (server-to-client notifications)
- [ ] Tool chaining for complex operations
- [ ] Batch operations for multiple changes
- [ ] Undo/redo support
- [ ] Operation history and replay
- [ ] Performance profiling tools
- [ ] Visual debugging tools integration

## License

Part of the Error Boundaries game engine project.

## Contact

For issues or questions, refer to the main project documentation.
