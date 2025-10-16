"""
HTTP API Wrapper for MCP Server

Exposes MCP tools via REST API so they can be called from external clients.
"""

import asyncio
import logging
from flask import Flask, request, jsonify
from typing import Dict, Any
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.storage.game_storage import GameStorage
from engine.storage.utility_storage import UtilityStorage
from mcp_server.tools.game_manager import (
    create_game, update_game, load_game, list_games, delete_game, search_games
)
from mcp_server.tools.utility_manager import (
    create_utility, update_utility, load_utility, list_utilities, delete_utility, search_utilities
)

logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize storage
game_storage = None
utility_storage = None


def init_storage():
    """Initialize storage instances."""
    global game_storage, utility_storage
    game_storage = GameStorage()
    utility_storage = UtilityStorage()
    logger.info("Storage initialized")


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "message": "MCP HTTP API is running"})


# Game Management Endpoints

@app.route('/api/games', methods=['POST'])
def create_game_endpoint():
    """Create a new game."""
    data = request.json
    result = asyncio.run(create_game(
        game_id=data.get('game_id'),
        code=data.get('code'),
        name=data.get('name'),
        description=data.get('description', ''),
        version=data.get('version', '1.0.0'),
        author=data.get('author', 'AI'),
        game_storage=game_storage
    ))
    return jsonify(result)


@app.route('/api/games/<game_id>', methods=['PUT'])
def update_game_endpoint(game_id):
    """Update an existing game."""
    data = request.json
    data['game_id'] = game_id
    result = asyncio.run(update_game(
        game_id=game_id,
        code=data.get('code'),
        name=data.get('name'),
        description=data.get('description'),
        version=data.get('version'),
        game_storage=game_storage
    ))
    return jsonify(result)


@app.route('/api/games/<game_id>', methods=['GET'])
def load_game_endpoint(game_id):
    """Load a game."""
    result = asyncio.run(load_game(
        game_id=game_id,
        game_storage=game_storage
    ))
    return jsonify(result)


@app.route('/api/games', methods=['GET'])
def list_games_endpoint():
    """List all games."""
    result = asyncio.run(list_games(game_storage=game_storage))
    return jsonify(result)


@app.route('/api/games/<game_id>', methods=['DELETE'])
def delete_game_endpoint(game_id):
    """Delete a game."""
    result = asyncio.run(delete_game(
        game_id=game_id,
        game_storage=game_storage
    ))
    return jsonify(result)


@app.route('/api/games/search', methods=['POST'])
def search_games_endpoint():
    """Search for games."""
    data = request.json
    result = asyncio.run(search_games(
        query=data.get('query'),
        n_results=data.get('n_results', 5),
        game_storage=game_storage
    ))
    return jsonify(result)


# Utility Management Endpoints

@app.route('/api/utilities', methods=['POST'])
def create_utility_endpoint():
    """Create a new utility."""
    data = request.json
    result = asyncio.run(create_utility(
        utility_id=data.get('utility_id'),
        code=data.get('code'),
        name=data.get('name'),
        category=data.get('category', 'general'),
        description=data.get('description', ''),
        tags=data.get('tags', []),
        parameters=data.get('parameters', ''),
        returns=data.get('returns', ''),
        use_cases=data.get('use_cases', ''),
        version=data.get('version', '1.0.0'),
        author=data.get('author', 'AI'),
        utility_storage=utility_storage
    ))
    return jsonify(result)


@app.route('/api/utilities/<utility_id>', methods=['PUT'])
def update_utility_endpoint(utility_id):
    """Update an existing utility."""
    data = request.json
    result = asyncio.run(update_utility(
        utility_id=utility_id,
        code=data.get('code'),
        name=data.get('name'),
        category=data.get('category'),
        tags=data.get('tags'),
        description=data.get('description'),
        parameters=data.get('parameters'),
        returns=data.get('returns'),
        use_cases=data.get('use_cases'),
        version=data.get('version'),
        utility_storage=utility_storage
    ))
    return jsonify(result)


@app.route('/api/utilities/<utility_id>', methods=['GET'])
def load_utility_endpoint(utility_id):
    """Load a utility."""
    result = asyncio.run(load_utility(
        utility_id=utility_id,
        utility_storage=utility_storage
    ))
    return jsonify(result)


@app.route('/api/utilities', methods=['GET'])
def list_utilities_endpoint():
    """List all utilities."""
    category = request.args.get('category')
    result = asyncio.run(list_utilities(
        category=category,
        utility_storage=utility_storage
    ))
    return jsonify(result)


@app.route('/api/utilities/<utility_id>', methods=['DELETE'])
def delete_utility_endpoint(utility_id):
    """Delete a utility."""
    result = asyncio.run(delete_utility(
        utility_id=utility_id,
        utility_storage=utility_storage
    ))
    return jsonify(result)


@app.route('/api/utilities/search', methods=['POST'])
def search_utilities_endpoint():
    """Search for utilities."""
    data = request.json
    result = asyncio.run(search_utilities(
        query=data.get('query'),
        category=data.get('category'),
        n_results=data.get('n_results', 5),
        utility_storage=utility_storage
    ))
    return jsonify(result)


def run_server(host='0.0.0.0', port=5556):
    """Run the HTTP API server."""
    init_storage()
    logger.info(f"Starting MCP HTTP API on {host}:{port}")
    app.run(host=host, port=port, debug=False)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    run_server()
