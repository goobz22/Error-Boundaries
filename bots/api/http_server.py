"""
HTTP API Server for Claude Code Integration

This server allows Claude Code to act as the orchestrator,
delegating tasks directly to specialist bots via HTTP endpoints.
"""

import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class BotHTTPServer:
    """
    HTTP server for Claude Code to delegate tasks to bots.

    Endpoints:
    - POST /task/rendering - Send task to rendering bot
    - POST /task/mechanics - Send task to mechanics bot
    - POST /task/story - Send task to story bot
    - POST /task/data - Send task to data bot
    - POST /task/testing - Send task to testing bot
    - POST /task/asset - Send task to asset bot
    - GET /status - Get status of all bots
    - GET /world - Get current game world state
    """

    def __init__(self, port: int = 5555):
        """Initialize the HTTP server."""
        self.port = port
        self.app = Flask(__name__)
        CORS(self.app)

        # Bot references (will be set by engine)
        self.orchestrator = None
        self.bots = {}
        self.engine_api = None
        self.world = None

        self._setup_routes()
        self.server_thread = None

        logger.info(f"BotHTTPServer initialized on port {port}")

    def connect_bots(self, orchestrator, bots: Dict[str, Any], engine_api, world):
        """
        Connect the server to the bot system.

        Args:
            orchestrator: Orchestrator bot instance
            bots: Dictionary of bot_type -> bot instance
            engine_api: Engine API instance
            world: ECS World instance
        """
        self.orchestrator = orchestrator
        self.bots = bots
        self.engine_api = engine_api
        self.world = world
        logger.info(f"Connected to {len(bots)} specialist bots")

    def _setup_routes(self):
        """Setup Flask routes."""

        @self.app.route('/health', methods=['GET'])
        def health():
            """Health check endpoint."""
            return jsonify({"status": "ok", "service": "bot-http-server"})

        @self.app.route('/status', methods=['GET'])
        def status():
            """Get status of all bots."""
            if not self.bots:
                return jsonify({"error": "Bots not connected"}), 503

            bot_status = {}
            for bot_type, bot in self.bots.items():
                bot_status[bot_type] = {
                    "bot_id": bot.bot_id,
                    "is_running": bot.is_running,
                    "completed_tasks": len(bot.completed_tasks)
                }

            return jsonify({
                "bots": bot_status,
                "orchestrator_running": self.orchestrator.is_running if self.orchestrator else False
            })

        @self.app.route('/world', methods=['GET'])
        def get_world_state():
            """Get current game world state."""
            if not self.world:
                return jsonify({"error": "World not connected"}), 503

            entities = []
            for entity_id in self.world.entities.keys():
                entity_data = {
                    "id": entity_id,
                    "components": {}
                }

                # Get all components for this entity
                entity = self.world.entities[entity_id]
                for comp_type, component in entity.components.items():
                    entity_data["components"][comp_type.__name__] = str(component)

                entities.append(entity_data)

            return jsonify({
                "entity_count": len(entities),
                "entities": entities[:50]  # Limit to first 50 for performance
            })

        @self.app.route('/task/<bot_type>', methods=['POST'])
        def delegate_task(bot_type):
            """
            Delegate a task to a specific bot.

            Request body:
            {
                "description": "Task description",
                "priority": "high|medium|low",
                "context": {...}
            }
            """
            if not self.bots:
                return jsonify({"error": "Bots not connected"}), 503

            # Get the bot
            bot = self.bots.get(bot_type)
            if not bot:
                return jsonify({
                    "error": f"Unknown bot type: {bot_type}",
                    "available_bots": list(self.bots.keys())
                }), 400

            # Parse request
            data = request.get_json()
            if not data or 'description' not in data:
                return jsonify({"error": "Missing 'description' in request"}), 400

            description = data['description']
            priority = data.get('priority', 'medium')
            context = data.get('context', {})

            logger.info(f"Claude Code delegating task to {bot_type}: {description[:100]}...")

            try:
                # Create task and add to bot's queue
                from bots.core.task import Task

                task = Task(
                    task_id=f"claude-code-{bot_type}-{id(data)}",
                    bot_type=bot_type,
                    description=description,
                    priority=priority,
                    context=context,
                    source="claude_code"
                )

                # Add to bot's task queue
                if self.engine_api and hasattr(self.engine_api, 'task_queue'):
                    self.engine_api.task_queue.add_task(task)

                    return jsonify({
                        "success": True,
                        "task_id": task.task_id,
                        "bot": bot_type,
                        "status": "queued",
                        "message": f"Task delegated to {bot_type} bot"
                    })
                else:
                    return jsonify({"error": "Task queue not available"}), 503

            except Exception as e:
                logger.error(f"Error delegating task: {e}", exc_info=True)
                return jsonify({
                    "success": False,
                    "error": str(e)
                }), 500

        @self.app.route('/entity/create', methods=['POST'])
        def create_entity():
            """
            Create a new entity directly.

            Request body:
            {
                "entity_id": "optional-id",
                "components": {
                    "Position": {"x": 100, "y": 200},
                    "Sprite": {"color": [255, 0, 0]}
                }
            }
            """
            if not self.world:
                return jsonify({"error": "World not connected"}), 503

            data = request.get_json()
            entity_id = data.get('entity_id')
            components = data.get('components', {})

            try:
                # Create entity
                if entity_id:
                    entity = self.world.create_entity(entity_id)
                else:
                    entity = self.world.create_entity()

                # Add components (this would need proper component instantiation)
                # For now, just return success

                return jsonify({
                    "success": True,
                    "entity_id": entity.entity_id,
                    "message": f"Entity {entity.entity_id} created"
                })

            except Exception as e:
                logger.error(f"Error creating entity: {e}", exc_info=True)
                return jsonify({
                    "success": False,
                    "error": str(e)
                }), 500

    def start(self):
        """Start the HTTP server in a background thread."""
        if self.server_thread and self.server_thread.is_alive():
            logger.warning("Server already running")
            return

        def run_server():
            logger.info(f"Starting HTTP server on port {self.port}...")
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
            name="BotHTTPServer"
        )
        self.server_thread.start()
        logger.info(f"HTTP server started on http://localhost:{self.port}")

    def stop(self):
        """Stop the HTTP server."""
        # Flask doesn't have a clean shutdown method in dev mode
        # In production, we'd use waitress or gunicorn
        logger.info("HTTP server stopping...")
