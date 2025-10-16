"""
Engine API for Error Boundaries Multi-Agent Framework

High-level API for bots to interact with the game engine.
This provides a clean interface for bots to manipulate game state.
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import logging
import uuid

logger = logging.getLogger(__name__)


@dataclass
class Entity:
    """Represents a game entity"""
    entity_id: str
    entity_type: str
    name: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    components: List[str] = field(default_factory=list)
    boundary_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)


@dataclass
class Boundary:
    """Represents a game boundary"""
    boundary_id: str
    name: str
    boundary_type: str
    health: float = 100.0  # 0-100
    corruption_level: float = 0.0  # 0-100
    entities: Set[str] = field(default_factory=set)
    rules: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Result of validating a change"""
    valid: bool
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    affected_boundaries: List[str] = field(default_factory=list)


class EngineAPI:
    """
    High-level API for bots to interact with the Error Boundaries game engine.

    This API provides:
    - Entity management (CRUD operations)
    - Boundary monitoring and health checks
    - Change validation
    - Query capabilities
    - Safe state modification
    """

    def __init__(
        self,
        engine_state: Optional[Dict[str, Any]] = None,
        task_queue: Optional[Any] = None,
        knowledge_base: Optional[Any] = None,
        message_bus: Optional[Any] = None
    ):
        """
        Initialize the Engine API.

        Args:
            engine_state: Optional reference to engine state (for integration)
            task_queue: Optional task queue reference
            knowledge_base: Optional knowledge base reference
            message_bus: Optional message bus reference
        """
        self.engine_state = engine_state or {}

        # Supporting systems (for MCP integration)
        self.task_queue = task_queue
        self.knowledge_base = knowledge_base
        self.message_bus = message_bus

        # Connection to actual game engine (set later)
        self.game_engine = None
        self.world = None
        self.entity_factory = None

        # In-memory storage (would connect to actual engine in production)
        self.entities: Dict[str, Entity] = {}
        self.boundaries: Dict[str, Boundary] = {}

        # Change tracking
        self.change_history: List[Dict[str, Any]] = []
        self.pending_changes: List[Dict[str, Any]] = []

        # Validation rules
        self.validation_rules: List[Dict[str, Any]] = []

        logger.info("EngineAPI initialized")

    def connect_to_engine(self, game_engine):
        """
        Connect the API to the actual game engine.

        Args:
            game_engine: GameEngine instance
        """
        self.game_engine = game_engine
        self.world = game_engine.world
        self.entity_factory = game_engine.entity_factory
        logger.info("EngineAPI connected to game engine")

    async def spawn_game_entity(
        self,
        template_name: Optional[str] = None,
        position: tuple = (0, 0),
        **components
    ) -> Optional[str]:
        """
        Spawn an actual game entity in the world (not just API storage).

        Args:
            template_name: Entity template name (if using factory)
            position: (x, y) position tuple or list [x, y]
            **components: Component values to add (e.g., renderable={...}, velocity={...}, health={...})

        Returns:
            Entity ID if successful, None otherwise
        """
        if not self.world:
            logger.error("Cannot spawn entity: Not connected to game engine")
            return None

        try:
            # Import components
            from engine.ecs import Transform, Velocity, Renderable, Health

            # Handle position as tuple or list
            if isinstance(position, list):
                position = tuple(position)

            # Create entity in actual game world
            entity = self.world.create_entity()
            entity_id = entity.id  # Extract the string ID from the Entity object

            # Add Transform component (required for all visible entities)
            self.world.add_component(entity_id, Transform(x=position[0], y=position[1]))

            logger.info(f"Creating entity {entity_id} at {position} with components: {list(components.keys())}")

            # Add other components based on what was provided
            if "renderable" in components:
                renderable_spec = components["renderable"]

                # Handle color as list or tuple
                color = renderable_spec.get("color", (255, 255, 255, 255))
                if isinstance(color, list):
                    color = tuple(color)

                # Get shape information (prioritize shape over sprite)
                shape = renderable_spec.get("shape", "rectangle")
                size = renderable_spec.get("size", [32, 32])
                if isinstance(size, list):
                    size = tuple(size)

                # Get shape_parts for composite shapes
                shape_parts = renderable_spec.get("shape_parts", [])

                # Get sprite path (empty if using primitive shapes)
                sprite_path = renderable_spec.get("sprite", "")

                self.world.add_component(entity_id, Renderable(
                    sprite_path=sprite_path,
                    color=color,
                    shape=shape,
                    size=size,
                    shape_parts=shape_parts
                ))

                if shape == "composite":
                    logger.info(f"  Added Renderable: shape=composite with {len(shape_parts)} parts, size={size}, color={color}")
                else:
                    logger.info(f"  Added Renderable: shape={shape}, size={size}, color={color}")

            if "velocity" in components:
                velocity_spec = components["velocity"]
                max_speed = velocity_spec.get("max_speed", 100.0)
                vx = velocity_spec.get("vx", 0.0)
                vy = velocity_spec.get("vy", 0.0)
                self.world.add_component(entity_id, Velocity(vx=vx, vy=vy, max_speed=max_speed))
                logger.info(f"  Added Velocity: max_speed={max_speed}")

            if "health" in components:
                health_spec = components["health"]
                hp = health_spec.get("hp", 100)
                max_hp = health_spec.get("max_hp", hp)
                self.world.add_component(entity_id, Health(current=hp, maximum=max_hp))
                logger.info(f"  Added Health: {hp}/{max_hp}")

            # Support additional component types that might be added in the future
            # This allows the system to be extended without modifying this method
            for component_name, component_spec in components.items():
                if component_name not in ["renderable", "velocity", "health"]:
                    logger.info(f"  Component '{component_name}' specified but not yet supported: {component_spec}")

            logger.info(f"Successfully spawned game entity: {entity_id}")
            return entity_id

        except Exception as e:
            logger.error(f"Failed to spawn game entity: {e}", exc_info=True)
            return None

    # Entity Management

    async def add_entity(
        self,
        entity_type: str,
        name: str,
        attributes: Dict[str, Any],
        components: Optional[List[str]] = None,
        boundary_id: Optional[str] = None
    ) -> Entity:
        """
        Add a new entity to the game.

        Args:
            entity_type: Type of entity (e.g., 'npc', 'item', 'location')
            name: Entity name
            attributes: Entity attributes dictionary
            components: List of component types
            boundary_id: Boundary this entity belongs to

        Returns:
            Created Entity object
        """
        entity = Entity(
            entity_id=str(uuid.uuid4()),
            entity_type=entity_type,
            name=name,
            attributes=attributes,
            components=components or [],
            boundary_id=boundary_id
        )

        self.entities[entity.entity_id] = entity

        # Add to boundary if specified
        if boundary_id and boundary_id in self.boundaries:
            self.boundaries[boundary_id].entities.add(entity.entity_id)

        # Track change
        self._track_change("add_entity", entity.entity_id, entity.__dict__)

        logger.info(f"Added entity: {entity.entity_id} ({entity_type}: {name})")
        return entity

    async def modify_entity(
        self,
        entity_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Entity]:
        """
        Modify an existing entity.

        Args:
            entity_id: ID of entity to modify
            updates: Dictionary of updates to apply

        Returns:
            Updated Entity or None if not found
        """
        if entity_id not in self.entities:
            logger.warning(f"Entity {entity_id} not found for modification")
            return None

        entity = self.entities[entity_id]

        # Apply updates
        for key, value in updates.items():
            if key == "attributes":
                entity.attributes.update(value)
            elif key == "components":
                entity.components = value
            elif key == "name":
                entity.name = value
            # Add more fields as needed

        entity.modified_at = datetime.now()

        # Track change
        self._track_change("modify_entity", entity_id, updates)

        logger.info(f"Modified entity: {entity_id}")
        return entity

    async def remove_entity(self, entity_id: str) -> bool:
        """
        Remove an entity from the game.

        Args:
            entity_id: ID of entity to remove

        Returns:
            True if removed, False if not found
        """
        if entity_id not in self.entities:
            logger.warning(f"Entity {entity_id} not found for removal")
            return False

        entity = self.entities[entity_id]

        # Remove from boundary
        if entity.boundary_id and entity.boundary_id in self.boundaries:
            self.boundaries[entity.boundary_id].entities.discard(entity_id)

        # Remove entity
        del self.entities[entity_id]

        # Track change
        self._track_change("remove_entity", entity_id, None)

        logger.info(f"Removed entity: {entity_id}")
        return True

    async def get_entity(self, entity_id: str) -> Optional[Entity]:
        """
        Get an entity by ID.

        Args:
            entity_id: Entity ID

        Returns:
            Entity or None if not found
        """
        return self.entities.get(entity_id)

    # Query Operations

    async def query_entities(
        self,
        entity_type: Optional[str] = None,
        boundary_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Entity]:
        """
        Query entities with optional filters.

        Args:
            entity_type: Filter by entity type
            boundary_id: Filter by boundary
            filters: Additional attribute filters

        Returns:
            List of matching entities
        """
        results = list(self.entities.values())

        # Filter by type
        if entity_type:
            results = [e for e in results if e.entity_type == entity_type]

        # Filter by boundary
        if boundary_id:
            results = [e for e in results if e.boundary_id == boundary_id]

        # Apply attribute filters
        if filters:
            filtered = []
            for entity in results:
                match = True
                for key, value in filters.items():
                    if key not in entity.attributes or entity.attributes[key] != value:
                        match = False
                        break
                if match:
                    filtered.append(entity)
            results = filtered

        logger.debug(f"Query returned {len(results)} entities")
        return results

    async def query_boundaries(
        self,
        boundary_type: Optional[str] = None,
        min_health: Optional[float] = None,
        max_corruption: Optional[float] = None
    ) -> List[Boundary]:
        """
        Query boundaries with optional filters.

        Args:
            boundary_type: Filter by boundary type
            min_health: Minimum health threshold
            max_corruption: Maximum corruption threshold

        Returns:
            List of matching boundaries
        """
        results = list(self.boundaries.values())

        if boundary_type:
            results = [b for b in results if b.boundary_type == boundary_type]

        if min_health is not None:
            results = [b for b in results if b.health >= min_health]

        if max_corruption is not None:
            results = [b for b in results if b.corruption_level <= max_corruption]

        return results

    # Validation

    async def validate_change(
        self,
        change_type: str,
        change_data: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate a proposed change before applying it.

        Args:
            change_type: Type of change (e.g., 'add_entity', 'modify_entity')
            change_data: Data for the change

        Returns:
            ValidationResult with status and any warnings/errors
        """
        result = ValidationResult(valid=True)

        # Validate based on change type
        if change_type == "add_entity":
            self._validate_add_entity(change_data, result)
        elif change_type == "modify_entity":
            self._validate_modify_entity(change_data, result)
        elif change_type == "remove_entity":
            self._validate_remove_entity(change_data, result)

        # Apply custom validation rules
        for rule in self.validation_rules:
            self._apply_validation_rule(rule, change_type, change_data, result)

        logger.debug(f"Validation result for {change_type}: valid={result.valid}, "
                    f"warnings={len(result.warnings)}, errors={len(result.errors)}")

        return result

    def _validate_add_entity(self, data: Dict[str, Any], result: ValidationResult) -> None:
        """Validate entity addition"""
        # Check required fields
        if "entity_type" not in data:
            result.valid = False
            result.errors.append("entity_type is required")

        if "name" not in data:
            result.valid = False
            result.errors.append("name is required")

        # Check boundary exists if specified
        if "boundary_id" in data and data["boundary_id"]:
            if data["boundary_id"] not in self.boundaries:
                result.valid = False
                result.errors.append(f"Boundary {data['boundary_id']} does not exist")
                result.affected_boundaries.append(data["boundary_id"])

    def _validate_modify_entity(self, data: Dict[str, Any], result: ValidationResult) -> None:
        """Validate entity modification"""
        if "entity_id" not in data:
            result.valid = False
            result.errors.append("entity_id is required")
            return

        entity_id = data["entity_id"]
        if entity_id not in self.entities:
            result.valid = False
            result.errors.append(f"Entity {entity_id} does not exist")

    def _validate_remove_entity(self, data: Dict[str, Any], result: ValidationResult) -> None:
        """Validate entity removal"""
        if "entity_id" not in data:
            result.valid = False
            result.errors.append("entity_id is required")
            return

        entity_id = data["entity_id"]
        if entity_id not in self.entities:
            result.warnings.append(f"Entity {entity_id} does not exist (already removed?)")

    def _apply_validation_rule(
        self,
        rule: Dict[str, Any],
        change_type: str,
        change_data: Dict[str, Any],
        result: ValidationResult
    ) -> None:
        """Apply a custom validation rule"""
        # Custom rules would be implemented here
        pass

    # Boundary Management

    async def get_boundary_health(self, boundary_id: str) -> Dict[str, Any]:
        """
        Get health status of a boundary.

        Args:
            boundary_id: Boundary ID

        Returns:
            Health status dictionary
        """
        if boundary_id not in self.boundaries:
            return {
                "status": "not_found",
                "severity": "error",
                "description": f"Boundary {boundary_id} not found"
            }

        boundary = self.boundaries[boundary_id]

        # Determine status based on health and corruption
        if boundary.health >= 80 and boundary.corruption_level <= 20:
            status = "healthy"
            severity = "low"
            description = "Boundary is healthy"
        elif boundary.health >= 50 and boundary.corruption_level <= 50:
            status = "warning"
            severity = "medium"
            description = "Boundary showing signs of stress"
        else:
            status = "critical"
            severity = "high"
            description = "Boundary is corrupted or failing"

        return {
            "status": status,
            "severity": severity,
            "description": description,
            "health": boundary.health,
            "corruption_level": boundary.corruption_level,
            "entity_count": len(boundary.entities)
        }

    async def create_boundary(
        self,
        name: str,
        boundary_type: str,
        rules: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Boundary:
        """
        Create a new boundary.

        Args:
            name: Boundary name
            boundary_type: Type of boundary
            rules: Boundary rules
            metadata: Additional metadata

        Returns:
            Created Boundary
        """
        boundary = Boundary(
            boundary_id=str(uuid.uuid4()),
            name=name,
            boundary_type=boundary_type,
            rules=rules or [],
            metadata=metadata or {}
        )

        self.boundaries[boundary.boundary_id] = boundary

        logger.info(f"Created boundary: {boundary.boundary_id} ({name})")
        return boundary

    async def update_boundary_health(
        self,
        boundary_id: str,
        health_delta: float,
        corruption_delta: float
    ) -> Optional[Boundary]:
        """
        Update boundary health and corruption levels.

        Args:
            boundary_id: Boundary ID
            health_delta: Change in health (-100 to +100)
            corruption_delta: Change in corruption (-100 to +100)

        Returns:
            Updated Boundary or None if not found
        """
        if boundary_id not in self.boundaries:
            return None

        boundary = self.boundaries[boundary_id]

        # Update health (clamped to 0-100)
        boundary.health = max(0, min(100, boundary.health + health_delta))

        # Update corruption (clamped to 0-100)
        boundary.corruption_level = max(0, min(100, boundary.corruption_level + corruption_delta))

        logger.info(f"Updated boundary {boundary_id}: health={boundary.health:.1f}, "
                   f"corruption={boundary.corruption_level:.1f}")

        return boundary

    # Change Tracking

    def _track_change(self, change_type: str, target_id: str, data: Any) -> None:
        """Track a change in the change history"""
        change = {
            "change_id": str(uuid.uuid4()),
            "change_type": change_type,
            "target_id": target_id,
            "data": data,
            "timestamp": datetime.now()
        }

        self.change_history.append(change)

        # Limit history size
        if len(self.change_history) > 1000:
            self.change_history = self.change_history[-1000:]

    async def get_change_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get recent change history.

        Args:
            limit: Maximum number of changes to return

        Returns:
            List of recent changes
        """
        return self.change_history[-limit:]

    # Statistics

    async def get_stats(self) -> Dict[str, Any]:
        """
        Get engine statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "entity_count": len(self.entities),
            "boundary_count": len(self.boundaries),
            "entities_by_type": self._count_entities_by_type(),
            "boundaries_by_type": self._count_boundaries_by_type(),
            "average_boundary_health": self._calculate_average_health(),
            "total_changes": len(self.change_history)
        }

    def _count_entities_by_type(self) -> Dict[str, int]:
        """Count entities by type"""
        counts = {}
        for entity in self.entities.values():
            counts[entity.entity_type] = counts.get(entity.entity_type, 0) + 1
        return counts

    def _count_boundaries_by_type(self) -> Dict[str, int]:
        """Count boundaries by type"""
        counts = {}
        for boundary in self.boundaries.values():
            counts[boundary.boundary_type] = counts.get(boundary.boundary_type, 0) + 1
        return counts

    def _calculate_average_health(self) -> float:
        """Calculate average boundary health"""
        if not self.boundaries:
            return 100.0

        total_health = sum(b.health for b in self.boundaries.values())
        return total_health / len(self.boundaries)
