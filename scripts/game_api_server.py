"""
Simple HTTP API server for game registration
Runs on port 5556 to receive game registrations
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# In-memory storage for registered games
games_registry = {}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "service": "game-api-server",
        "port": 5556,
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/games', methods=['GET'])
def get_games():
    """Get all registered games"""
    return jsonify({
        "games": list(games_registry.values()),
        "count": len(games_registry)
    })


@app.route('/api/games', methods=['POST'])
def register_game():
    """Register a new game"""
    try:
        data = request.get_json()

        if not data or 'game_id' not in data:
            return jsonify({
                "error": "Missing 'game_id' in request"
            }), 400

        game_id = data['game_id']

        # Add metadata
        data['registered_at'] = datetime.now().isoformat()

        # Store game
        games_registry[game_id] = data

        logger.info(f"Game registered: {game_id} - {data.get('name', 'Unnamed Game')}")

        return jsonify({
            "success": True,
            "message": f"Game '{game_id}' registered successfully",
            "game": data
        }), 201

    except Exception as e:
        logger.error(f"Error registering game: {e}")
        return jsonify({
            "error": str(e)
        }), 500


@app.route('/api/games/<game_id>', methods=['GET'])
def get_game(game_id):
    """Get a specific game by ID"""
    game = games_registry.get(game_id)

    if not game:
        return jsonify({
            "error": f"Game '{game_id}' not found"
        }), 404

    return jsonify(game)


@app.route('/api/games/<game_id>', methods=['DELETE'])
def delete_game(game_id):
    """Delete a game registration"""
    if game_id in games_registry:
        del games_registry[game_id]
        logger.info(f"Game deleted: {game_id}")
        return jsonify({
            "success": True,
            "message": f"Game '{game_id}' deleted"
        })
    else:
        return jsonify({
            "error": f"Game '{game_id}' not found"
        }), 404


def main():
    """Start the API server"""
    print("=" * 60)
    print("Game API Server - Starting on port 5556")
    print("=" * 60)
    print("\nEndpoints:")
    print("  GET  /health           - Health check")
    print("  GET  /api/games        - List all registered games")
    print("  POST /api/games        - Register a new game")
    print("  GET  /api/games/<id>   - Get game by ID")
    print("  DELETE /api/games/<id> - Delete game")
    print("\n" + "=" * 60 + "\n")

    app.run(
        host='0.0.0.0',
        port=5556,
        debug=False,
        use_reloader=False
    )


if __name__ == "__main__":
    main()
