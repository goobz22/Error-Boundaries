"""
Asset Specialist Bot for Error Boundaries

Handles all asset management: art, audio, resources, asset pipeline.
"""

from typing import Any, Dict, List
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.bot_base import Bot, Task

logger = logging.getLogger(__name__)


class AssetBot(Bot):
    """
    Asset Specialist Bot

    Responsibilities:
    - Manage game assets (art, audio, etc.)
    - Implement asset loading and caching
    - Optimize asset pipeline
    - Handle asset versioning
    - Ensure asset integrity across boundaries
    - Manage resource allocation
    """

    def __init__(
        self,
        llm: Any,
        tools: List[Any],
        task_queue: 'TaskQueue',
        knowledge_base: Dict[str, Any],
        engine_api: 'EngineAPI',
        message_bus: 'MessageBus'
    ):
        """Initialize the asset bot"""
        super().__init__(
            bot_id="asset-bot-001",
            bot_type="asset",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Asset-specific state
        self.loaded_assets = []
        self.asset_cache = {}
        self.asset_pipelines = []

        logger.info("AssetBot initialized")

    def get_system_prompt(self) -> str:
        """Return the asset bot's system prompt"""
        return """You are the Asset Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Asset management and organization
- Asset pipeline optimization
- Resource loading and caching
- Asset compression and optimization
- Audio systems and sound design
- Texture management and optimization
- Model and animation handling

RESPONSIBILITIES:
- Manage all game assets (textures, models, audio, etc.)
- Implement efficient asset loading systems
- Create and maintain asset pipelines
- Optimize asset storage and delivery
- Handle asset versioning and updates
- Ensure assets respect boundary constraints
- Monitor asset-related performance

TOOLS AT YOUR DISPOSAL:
- Engine API for asset entity management
- Asset loading systems
- Compression tools
- Cache management systems
- Asset validation tools

DECISION MAKING:
- Balance asset quality with performance
- Optimize loading times and memory usage
- Ensure proper asset organization
- Validate assets don't corrupt boundaries
- Coordinate with rendering bot for visual assets
- Implement efficient caching strategies

BOUNDARY CONSIDERATIONS:
- Assets must be properly scoped to boundaries
- Asset references should not cross boundaries inappropriately
- Asset loading should respect boundary constraints
- Asset corruption can indicate boundary violations
- Resource limits must be enforced per boundary

You are the resource manager. Ensure that all assets are properly managed,
optimized, and respect the boundaries of the game system."""

    async def _handle_asset(self, task: Task, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle asset-specific tasks.

        Args:
            task: Asset task
            llm_response: Response from LLM

        Returns:
            Task result
        """
        logger.info(f"AssetBot handling task: {task.description}")

        try:
            prompt = task.data.get("prompt", "")
            prompt_lower = prompt.lower()

            # Determine specific asset action
            if "texture" in prompt_lower or "image" in prompt_lower:
                return await self._handle_texture_task(task)
            elif "audio" in prompt_lower or "sound" in prompt_lower or "music" in prompt_lower:
                return await self._handle_audio_task(task)
            elif "model" in prompt_lower or "mesh" in prompt_lower:
                return await self._handle_model_task(task)
            else:
                return await self._handle_general_asset(task)

        except Exception as e:
            logger.error(f"AssetBot error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _handle_texture_task(self, task: Task) -> Dict[str, Any]:
        """Handle texture/image asset task"""
        logger.info("Managing texture asset")

        # Create texture asset entity
        texture_entity = await self.engine_api.add_entity(
            entity_type="texture_asset",
            name=f"Texture_{task.task_id}",
            attributes={
                "asset_path": "/assets/textures/placeholder.png",
                "format": "png",
                "resolution": {"width": 1024, "height": 1024},
                "mipmap_enabled": True,
                "compression": "dxt5",
                "loaded": False,
                "memory_size": 4194304  # bytes
            },
            components=["asset", "texture"]
        )

        self.loaded_assets.append(texture_entity.entity_id)

        return {
            "success": True,
            "message": "Texture asset created",
            "entity_id": texture_entity.entity_id,
            "entity_type": "texture_asset"
        }

    async def _handle_audio_task(self, task: Task) -> Dict[str, Any]:
        """Handle audio asset task"""
        logger.info("Managing audio asset")

        # Create audio asset entity
        audio_entity = await self.engine_api.add_entity(
            entity_type="audio_asset",
            name=f"Audio_{task.task_id}",
            attributes={
                "asset_path": "/assets/audio/placeholder.ogg",
                "format": "ogg",
                "duration": 5.0,  # seconds
                "sample_rate": 44100,
                "channels": 2,
                "compressed": True,
                "streaming": False,
                "loaded": False
            },
            components=["asset", "audio"]
        )

        self.loaded_assets.append(audio_entity.entity_id)

        return {
            "success": True,
            "message": "Audio asset created",
            "entity_id": audio_entity.entity_id,
            "entity_type": "audio_asset"
        }

    async def _handle_model_task(self, task: Task) -> Dict[str, Any]:
        """Handle 3D model asset task"""
        logger.info("Managing 3D model asset")

        # Create model asset entity
        model_entity = await self.engine_api.add_entity(
            entity_type="model_asset",
            name=f"Model_{task.task_id}",
            attributes={
                "asset_path": "/assets/models/placeholder.obj",
                "format": "obj",
                "vertex_count": 1000,
                "polygon_count": 500,
                "has_textures": True,
                "has_animations": False,
                "loaded": False
            },
            components=["asset", "model"]
        )

        self.loaded_assets.append(model_entity.entity_id)

        return {
            "success": True,
            "message": "Model asset created",
            "entity_id": model_entity.entity_id,
            "entity_type": "model_asset"
        }

    async def _handle_general_asset(self, task: Task) -> Dict[str, Any]:
        """Handle general asset task"""
        logger.info("Handling general asset task")

        # Create generic asset
        asset_entity = await self.engine_api.add_entity(
            entity_type="generic_asset",
            name=f"Asset_{task.task_id}",
            attributes={
                "asset_path": "/assets/generic/placeholder.dat",
                "asset_type": "generic",
                "file_size": 1024,
                "loaded": False,
                "cached": False
            },
            components=["asset"]
        )

        self.loaded_assets.append(asset_entity.entity_id)

        return {
            "success": True,
            "message": "Generic asset created",
            "entity_id": asset_entity.entity_id,
            "entity_type": "generic_asset"
        }

    async def load_asset(self, asset_id: str) -> Dict[str, Any]:
        """
        Load an asset into memory.

        Args:
            asset_id: ID of asset to load

        Returns:
            Load result
        """
        entity = await self.engine_api.get_entity(asset_id)

        if not entity:
            return {"success": False, "error": "Asset not found"}

        # Simulate loading
        await self.engine_api.modify_entity(asset_id, {
            "attributes": {"loaded": True}
        })

        # Add to cache
        self.asset_cache[asset_id] = entity

        logger.info(f"Loaded asset: {asset_id}")

        return {"success": True, "asset_id": asset_id}

    async def unload_asset(self, asset_id: str) -> Dict[str, Any]:
        """
        Unload an asset from memory.

        Args:
            asset_id: ID of asset to unload

        Returns:
            Unload result
        """
        if asset_id in self.asset_cache:
            del self.asset_cache[asset_id]

        await self.engine_api.modify_entity(asset_id, {
            "attributes": {"loaded": False}
        })

        logger.info(f"Unloaded asset: {asset_id}")

        return {"success": True, "asset_id": asset_id}

    def get_asset_stats(self) -> Dict[str, Any]:
        """Get asset statistics"""
        return {
            "total_assets": len(self.loaded_assets),
            "cached_assets": len(self.asset_cache),
            "asset_pipelines": len(self.asset_pipelines),
            "cache_memory": sum(
                entity.attributes.get("memory_size", 0)
                for entity in self.asset_cache.values()
            ),
            "bot_status": self.get_status()
        }
