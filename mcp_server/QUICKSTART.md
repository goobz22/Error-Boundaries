# MCP Server Quick Start Guide

Get the Error Boundaries MCP server running with Claude Code in 5 minutes.

## Prerequisites

- Python 3.11+
- Claude Code (Claude Desktop app)
- Error Boundaries game engine installed

## Step 1: Install Dependencies

```bash
cd "C:\Users\Matt-PC\Documents\Error Boundaries\mcp_server"
pip install -r requirements.txt
```

## Step 2: Configure Claude Code

1. Open your Claude Code configuration file:
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
   - **Mac:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Linux:** `~/.config/Claude/claude_desktop_config.json`

2. Add the Error Boundaries MCP server:

```json
{
  "mcpServers": {
    "error-boundaries": {
      "command": "python",
      "args": [
        "C:\\Users\\Matt-PC\\Documents\\Error Boundaries\\mcp_server\\server.py"
      ],
      "env": {
        "PYTHONPATH": "C:\\Users\\Matt-PC\\Documents\\Error Boundaries"
      }
    }
  }
}
```

3. Save and restart Claude Code

## Step 3: Test the Connection

In Claude Code, type:

```
List available MCP tools
```

You should see:
- `prompt_game_change`
- `get_game_state`
- `get_error_boundaries`
- `query_knowledge_base`
- `get_bot_status`
- `force_spawn_error`

## Step 4: Use the Tools

### Send a Game Change Prompt

```
Use prompt_game_change to "Add a quest to collect 10 mushrooms"
```

### Check Game State

```
Use get_game_state to see all entities
```

### Monitor Boundary Health

```
Use get_error_boundaries to check system health
```

### Query Knowledge Base

```
Use query_knowledge_base to search for "quest system implementation"
```

## Common Issues

### "Bot system not initialized"

The game engine isn't running. The MCP server needs the game engine to be initialized first.

**Solution:** Integrate the MCP server with your game engine:

```python
from mcp_server import ErrorBoundariesMCP

mcp_server = ErrorBoundariesMCP()
await mcp_server.initialize_engine(
    world=world,
    boundary_registry=boundary_registry,
    knowledge_base=knowledge_base,
    orchestrator=orchestrator,
    engine_api=engine_api,
    task_queue=task_queue,
    message_bus=message_bus
)
```

See `integration_example.py` for full example.

### Tools not appearing

1. Check Claude Code config file syntax (must be valid JSON)
2. Verify Python path is correct
3. Restart Claude Code
4. Check Claude Code logs for errors

### Python not found

Ensure Python is in your PATH or use full Python path:

```json
{
  "command": "C:\\Python311\\python.exe",
  "args": [...]
}
```

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Run integration_example.py** to see all features
3. **Customize config.json** for your needs
4. **Enable streaming** for real-time updates

## Tool Usage Examples

### Prompt Game Change
```
Create a new enemy type that shoots fireballs and has 100 health
```

### Get Game State
```
Show me all entities with Health components
```

### Check Boundaries
```
Which error boundaries have health below 0.5?
```

### Query Knowledge
```
How do I implement a quest reward system?
```

### Bot Status
```
What is the orchestrator currently working on?
```

### Test Error (Careful!)
```
Force spawn a medium severity error in the rendering boundary
```

## Tips

- Be specific in prompts for best results
- Check boundary health regularly
- Query knowledge base before complex implementations
- Use error spawning only for testing
- Monitor bot status during long operations

## Documentation

- **Full docs:** See `README.md`
- **Integration:** See `integration_example.py`
- **Configuration:** See `config.json`
- **Architecture:** See main project `ARCHITECTURE.md`

## Support

For issues or questions:
1. Check the logs (stderr from MCP server)
2. Review `integration_example.py`
3. Consult main project documentation

---

**You're ready!** Start building your game with AI assistance through Claude Code.
