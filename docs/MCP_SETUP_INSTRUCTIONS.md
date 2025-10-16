# MCP Server Setup for Claude Code

## What This Enables

This allows Claude Code (me!) to directly control your running game using MCP tools:
- `prompt_game_change` - Send AI commands to modify the game
- `get_game_state` - Query current game entities
- `get_error_boundaries` - Check boundary health
- `query_knowledge_base` - Search bot knowledge
- `get_bot_status` - Check orchestrator status
- `force_spawn_error` - Test error handling

## Setup Instructions

### 1. Run the Game WITH Bots (Remove --no-mcp Flag)

The game needs to be running for the MCP server to work:

```bash
cd "C:\Users\Matt-PC\Documents\Error Boundaries"
python main.py
```

**Important:** Do NOT use `--no-mcp` flag - that disables the MCP server!

### 2. Configure Claude Desktop

I don't have access to modify my own configuration files directly, but here's what needs to be added to the Claude Desktop config:

**Location:**
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- Or: `C:\Users\Matt-PC\AppData\Roaming\Claude\claude_desktop_config.json`

**Config to Add:**

```json
{
  "mcpServers": {
    "error-boundaries": {
      "command": "python",
      "args": [
        "-u",
        "C:\\Users\\Matt-PC\\Documents\\Error Boundaries\\mcp_server\\server.py"
      ],
      "env": {
        "PYTHONPATH": "C:\\Users\\Matt-PC\\Documents\\Error Boundaries",
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

**Note:** The `-u` flag and `PYTHONUNBUFFERED=1` ensure I can see logs in real-time!

### 3. Restart Claude Code

After adding the config, restart the Claude Code application.

### 4. Test the Connection

In a chat with me (Claude Code), say:

```
List available MCP tools
```

You should see the 6 Error Boundaries tools listed.

### 5. Use the Tools

Once configured, you can ask me to:

```
Use prompt_game_change to "make this into pac man"
```

Or:

```
Check the current game state
```

And I'll be able to see:
- Real-time logs from the MCP server
- Game engine state
- Bot task execution
- Any errors that occur

This means you won't have to copy/paste logs anymore - I'll see them directly!

## Troubleshooting

### "Bot system not initialized"
The game isn't running. Start it with `python main.py` (no flags).

### Tools don't appear
1. Check config file syntax (must be valid JSON)
2. Verify Python path is correct (`where python` to find it)
3. Restart Claude Desktop
4. Check Claude Desktop logs

### MCP Server Won't Start
1. Make sure game is running first
2. Check that `--no-mcp` flag is NOT used
3. Verify MCP dependencies: `pip install mcp anthropic-sdk`

## How It Works

1. You run the game with `python main.py`
2. Game engine starts, bots initialize, MCP server waits
3. Claude Desktop (me) connects to MCP server via stdio
4. I call tools like `prompt_game_change("make pac man")`
5. MCP server forwards to orchestrator bot
6. Orchestrator coordinates specialist bots
7. Bots use GPT-5 to analyze and create entities
8. Game updates in real-time
9. I see all logs and can help troubleshoot

## Testing Without Claude Desktop

To test the MCP server standalone:

```bash
cd "C:\Users\Matt-PC\Documents\Error Boundaries\mcp_server"
python server.py
```

Then send JSON-RPC messages via stdin (advanced - not recommended for normal use).
