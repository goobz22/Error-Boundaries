"""
Game Registration HTTP API Server

Provides endpoints for registering and managing mini-games.
Runs on port 5556 for Claude Code integration.
"""

import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
from typing import Dict, Any, Optional
import importlib
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


class GameRegistry:
    """Registry for managing registered games"""

    def __init__(self):
        """Initialize game registry"""
        self.games: Dict[str, dict] = {}

    def register_game(self, game_id: str, game_class: Any, metadata: dict) -> bool:
        """
        Register a new game.

        Args:
            game_id: Unique game identifier
            game_class: Game class reference
            metadata: Game metadata (name, description, etc.)

        Returns:
            True if registered successfully
        """
        if game_id in self.games:
            logger.warning(f"Game {game_id} already registered, overwriting")

        self.games[game_id] = {
            'id': game_id,
            'class': game_class,
            'metadata': metadata,
            'active': False,
            'instance': None
        }

        logger.info(f"Registered game: {game_id} - {metadata.get('name', 'Unknown')}")
        return True

    def get_game(self, game_id: str) -> Optional[dict]:
        """Get game data by ID"""
        return self.games.get(game_id)

    def list_games(self) -> list:
        """List all registered games"""
        return [
            {
                'id': game['id'],
                'name': game['metadata'].get('name', 'Unknown'),
                'description': game['metadata'].get('description', ''),
                'active': game['active']
            }
            for game in self.games.values()
        ]

    def activate_game(self, game_id: str, engine_world=None) -> Optional[Any]:
        """
        Activate a game (create instance).

        Args:
            game_id: Game ID to activate
            engine_world: Optional ECS world to integrate with

        Returns:
            Game instance or None
        """
        game = self.get_game(game_id)
        if not game:
            return None

        # Deactivate other games
        for g in self.games.values():
            g['active'] = False
            g['instance'] = None

        # Create game instance
        game['instance'] = game['class']()
        game['active'] = True

        logger.info(f"Activated game: {game_id}")
        return game['instance']

    def get_active_game(self) -> Optional[tuple]:
        """
        Get currently active game.

        Returns:
            Tuple of (game_id, instance) or None
        """
        for game_id, game in self.games.items():
            if game['active'] and game['instance']:
                return (game_id, game['instance'])
        return None


class GameAPIServer:
    """
    HTTP API server for game registration and management.

    Endpoints:
    - POST /api/games - Register a new game
    - GET /api/games - List all games
    - GET /api/games/<game_id> - Get game details
    - POST /api/games/<game_id>/activate - Activate a game
    - GET /api/status - Server status
    """

    def __init__(self, port: int = 5556):
        """
        Initialize the game API server.

        Args:
            port: Port to run server on
        """
        self.port = port
        self.app = Flask(__name__)
        CORS(self.app)

        # Game registry
        self.registry = GameRegistry()

        # Engine reference (optional, set by main engine)
        self.engine_world = None

        self._setup_routes()
        self.server_thread = None

        logger.info(f"GameAPIServer initialized on port {port}")

    def connect_engine(self, world):
        """
        Connect to game engine world.

        Args:
            world: ECS World instance
        """
        self.engine_world = world
        logger.info("GameAPIServer connected to engine world")

    def _setup_routes(self):
        """Setup Flask routes"""

        @self.app.route('/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({"status": "ok", "service": "game-api-server"})

        @self.app.route('/api/status', methods=['GET'])
        def status():
            """Get server status"""
            active_game = self.registry.get_active_game()
            return jsonify({
                "server": "game-api-server",
                "port": self.port,
                "games_registered": len(self.registry.games),
                "active_game": active_game[0] if active_game else None
            })

        @self.app.route('/api/games', methods=['GET'])
        def list_games():
            """List all registered games"""
            games = self.registry.list_games()
            return jsonify({
                "success": True,
                "count": len(games),
                "games": games
            })

        @self.app.route('/api/games/<game_id>', methods=['GET'])
        def get_game(game_id):
            """Get game details"""
            game = self.registry.get_game(game_id)
            if not game:
                return jsonify({
                    "success": False,
                    "error": f"Game not found: {game_id}"
                }), 404

            return jsonify({
                "success": True,
                "game": {
                    "id": game['id'],
                    "name": game['metadata'].get('name', 'Unknown'),
                    "description": game['metadata'].get('description', ''),
                    "author": game['metadata'].get('author', ''),
                    "active": game['active']
                }
            })

        @self.app.route('/api/games', methods=['POST'])
        def register_game():
            """
            Register a new game.

            Request body:
            {
                "game_id": "unique_id",
                "module_path": "game.my_game",
                "class_name": "MyGame",
                "metadata": {
                    "name": "My Game",
                    "description": "Game description",
                    "author": "Author name"
                }
            }
            """
            data = request.get_json()

            # Validate request
            required_fields = ['game_id', 'module_path', 'class_name']
            missing_fields = [f for f in required_fields if f not in data]
            if missing_fields:
                return jsonify({
                    "success": False,
                    "error": f"Missing required fields: {', '.join(missing_fields)}"
                }), 400

            game_id = data['game_id']
            module_path = data['module_path']
            class_name = data['class_name']
            metadata = data.get('metadata', {})

            try:
                # Import the game module
                logger.info(f"Importing game module: {module_path}")

                # Add project root to path if not already there
                project_root = str(Path(__file__).parent.parent)
                if project_root not in sys.path:
                    sys.path.insert(0, project_root)

                module = importlib.import_module(module_path)

                # Get the game class
                if not hasattr(module, class_name):
                    return jsonify({
                        "success": False,
                        "error": f"Class '{class_name}' not found in module '{module_path}'"
                    }), 400

                game_class = getattr(module, class_name)

                # Register the game
                self.registry.register_game(game_id, game_class, metadata)

                # Auto-activate if no game is active
                active_game = self.registry.get_active_game()
                if not active_game:
                    instance = self.registry.activate_game(game_id, self.engine_world)

                return jsonify({
                    "success": True,
                    "game_id": game_id,
                    "message": f"Game '{game_id}' registered successfully",
                    "auto_activated": not bool(active_game)
                })

            except ImportError as e:
                logger.error(f"Failed to import module {module_path}: {e}", exc_info=True)
                return jsonify({
                    "success": False,
                    "error": f"Failed to import module: {str(e)}"
                }), 500

            except Exception as e:
                logger.error(f"Error registering game: {e}", exc_info=True)
                return jsonify({
                    "success": False,
                    "error": str(e)
                }), 500

        @self.app.route('/api/games/<game_id>/activate', methods=['POST'])
        def activate_game(game_id):
            """Activate a specific game"""
            instance = self.registry.activate_game(game_id, self.engine_world)

            if not instance:
                return jsonify({
                    "success": False,
                    "error": f"Game not found: {game_id}"
                }), 404

            return jsonify({
                "success": True,
                "game_id": game_id,
                "message": f"Game '{game_id}' activated"
            })

        @self.app.route('/api/games/<game_id>/deactivate', methods=['POST'])
        def deactivate_game(game_id):
            """Deactivate a specific game"""
            game = self.registry.get_game(game_id)
            if not game:
                return jsonify({
                    "success": False,
                    "error": f"Game not found: {game_id}"
                }), 404

            game['active'] = False
            game['instance'] = None

            return jsonify({
                "success": True,
                "game_id": game_id,
                "message": f"Game '{game_id}' deactivated"
            })

    def start(self):
        """Start the HTTP server in a background thread"""
        if self.server_thread and self.server_thread.is_alive():
            logger.warning("Server already running")
            return

        def run_server():
            logger.info(f"Starting Game API server on port {self.port}...")
            self.app.run(
                host='0.0.0.0',
                port=self.port,
                debug=False,
                use_reloader=False,
                threaded=True
            )

        self.server_thread = threading.Thread(
            target=run_server,
            daemon=True,
            name="GameAPIServer"
        )
        self.server_thread.start()
        logger.info(f"Game API server started on http://localhost:{self.port}")

    def stop(self):
        """Stop the HTTP server"""
        logger.info("Game API server stopping...")

    def get_active_game(self) -> Optional[Any]:
        """Get the currently active game instance"""
        active = self.registry.get_active_game()
        return active[1] if active else None


# Singleton instance
_game_server_instance: Optional[GameAPIServer] = None


def get_game_server(port: int = 5557) -> GameAPIServer:
    """
    Get or create the game API server singleton.

    Args:
        port: Port to run server on

    Returns:
        GameAPIServer instance
    """
    global _game_server_instance
    if _game_server_instance is None:
        _game_server_instance = GameAPIServer(port)
    return _game_server_instance


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Create and start server
    server = GameAPIServer(5557)
    server.start()

    print("Game API Server running on http://localhost:5557")
    print("\nExample registration:")
    print("POST http://localhost:5557/api/games")
    print("""
    {
        "game_id": "turbo_track",
        "module_path": "game.turbo_track_game",
        "class_name": "TurboTrackGame",
        "metadata": {
            "name": "Turbo Track",
            "description": "Side-view racing game",
            "author": "Claude Code"
        }
    }
    """)

    # Keep server running
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")
