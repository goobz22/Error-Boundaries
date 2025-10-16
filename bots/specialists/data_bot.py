"""
Data Specialist Bot for Error Boundaries

Handles all data management: serialization, state management, save/load systems.
"""

from typing import Any, Dict, List
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.bot_base import Bot, Task

logger = logging.getLogger(__name__)


class DataBot(Bot):
    """
    Data Specialist Bot

    Responsibilities:
    - Design and implement data structures
    - Handle serialization and deserialization
    - Manage save/load systems
    - Implement data validation
    - Ensure data integrity across boundaries
    - Optimize data storage and retrieval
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
        """Initialize the data bot"""
        super().__init__(
            bot_id="data-bot-001",
            bot_type="data",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Data-specific state
        self.data_schemas = []
        self.serializers = []
        self.data_stores = []

        logger.info("DataBot initialized")

    def get_system_prompt(self) -> str:
        """Return the data bot's system prompt"""
        return """You are the Data Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Data structure design and optimization
- Serialization formats (JSON, binary, etc.)
- Database design and management
- State management patterns
- Data validation and integrity
- Performance optimization for data operations

RESPONSIBILITIES:
- Design efficient data structures for game entities
- Implement serialization/deserialization systems
- Create save/load functionality
- Validate data integrity across boundaries
- Optimize data storage and retrieval
- Handle data migration and versioning
- Monitor data-related boundary health

TOOLS AT YOUR DISPOSAL:
- Engine API for data entity management
- Serialization libraries
- Data validation tools
- Schema definition systems
- Database interfaces

DECISION MAKING:
- Prioritize data integrity and consistency
- Design for scalability and performance
- Ensure data structures respect boundary constraints
- Validate data changes don't corrupt boundaries
- Coordinate with other specialists for data requirements
- Consider future extensibility in data design

BOUNDARY CONSIDERATIONS:
- Data must be properly scoped to boundaries
- Serialization must preserve boundary relationships
- State changes must validate boundary constraints
- Data corruption can indicate boundary violations
- Save/load systems must handle boundary states correctly

You are the data architect. Design systems that are robust, efficient,
and maintain the integrity of data across all boundaries."""

    async def _handle_data(self, task: Task, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle data-specific tasks.

        Args:
            task: Data task
            llm_response: Response from LLM

        Returns:
            Task result
        """
        logger.info(f"DataBot handling task: {task.description}")

        try:
            prompt = task.data.get("prompt", "")
            prompt_lower = prompt.lower()

            # Determine specific data action
            if "save" in prompt_lower or "load" in prompt_lower:
                return await self._handle_save_load_task(task)
            elif "serialize" in prompt_lower or "deserialize" in prompt_lower:
                return await self._handle_serialization_task(task)
            elif "schema" in prompt_lower or "structure" in prompt_lower:
                return await self._handle_schema_task(task)
            else:
                return await self._handle_general_data(task)

        except Exception as e:
            logger.error(f"DataBot error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _handle_save_load_task(self, task: Task) -> Dict[str, Any]:
        """Handle save/load system task"""
        logger.info("Creating save/load system")

        # Create save/load entity
        save_system_entity = await self.engine_api.add_entity(
            entity_type="save_system",
            name=f"SaveSystem_{task.task_id}",
            attributes={
                "save_format": "json",
                "auto_save_enabled": True,
                "auto_save_interval": 300,  # seconds
                "max_save_slots": 10,
                "compression_enabled": True
            },
            components=["data", "persistence"]
        )

        return {
            "success": True,
            "message": "Save/load system created",
            "entity_id": save_system_entity.entity_id,
            "entity_type": "save_system"
        }

    async def _handle_serialization_task(self, task: Task) -> Dict[str, Any]:
        """Handle serialization task"""
        logger.info("Creating serialization handler")

        # Create serializer entity
        serializer_entity = await self.engine_api.add_entity(
            entity_type="serializer",
            name=f"Serializer_{task.task_id}",
            attributes={
                "format": "json",
                "version": "1.0",
                "supports_versioning": True,
                "supports_migration": True,
                "validation_enabled": True
            },
            components=["data", "serialization"]
        )

        self.serializers.append(serializer_entity.entity_id)

        return {
            "success": True,
            "message": "Serializer created",
            "entity_id": serializer_entity.entity_id,
            "entity_type": "serializer"
        }

    async def _handle_schema_task(self, task: Task) -> Dict[str, Any]:
        """Handle data schema task"""
        logger.info("Creating data schema")

        # Create schema entity
        schema_entity = await self.engine_api.add_entity(
            entity_type="data_schema",
            name=f"Schema_{task.task_id}",
            attributes={
                "schema_name": "NewSchema",
                "version": "1.0",
                "fields": {
                    "id": {"type": "string", "required": True},
                    "name": {"type": "string", "required": True},
                    "data": {"type": "object", "required": False}
                },
                "validation_rules": [],
                "indexed_fields": ["id"]
            },
            components=["data", "schema"]
        )

        self.data_schemas.append(schema_entity.entity_id)

        return {
            "success": True,
            "message": "Data schema created",
            "entity_id": schema_entity.entity_id,
            "entity_type": "data_schema"
        }

    async def _handle_general_data(self, task: Task) -> Dict[str, Any]:
        """Handle general data task"""
        logger.info("Handling general data task")

        # Create data store
        store_entity = await self.engine_api.add_entity(
            entity_type="data_store",
            name=f"DataStore_{task.task_id}",
            attributes={
                "store_type": "in_memory",
                "capacity": 1000,
                "eviction_policy": "lru",
                "persistent": False
            },
            components=["data", "storage"]
        )

        self.data_stores.append(store_entity.entity_id)

        return {
            "success": True,
            "message": "Data store created",
            "entity_id": store_entity.entity_id,
            "entity_type": "data_store"
        }

    def get_data_stats(self) -> Dict[str, Any]:
        """Get data statistics"""
        return {
            "data_schemas": len(self.data_schemas),
            "serializers": len(self.serializers),
            "data_stores": len(self.data_stores),
            "bot_status": self.get_status()
        }
