"""
Bug Fixing System - Core gameplay mechanic for Error Boundaries.

This system monitors error boundaries and spawns ErrorEntity instances
when boundaries degrade. Players must then fix the code bugs to heal
the boundaries and restore system health.
"""

from typing import Optional, Dict, Any
import time
import random

from ..ecs.system import System
from ..ecs.world import World
from ..ecs.component import (
    ErrorEntity, Transform, Renderable, Health, Tags
)
from ..boundaries.registry import BoundaryRegistry
from ..boundaries.boundary import ErrorBoundary, ErrorRecord
from ..core.event_bus import (
    get_event_bus, ErrorFixedEvent, LevelLoadedEvent,
    Event
)
from .error_examples import (
    get_random_error, get_errors_for_boundary,
    ErrorExample, calculate_xp_reward, calculate_skill_reward
)


class BugFixingSystem(System):
    """
    System that monitors error boundaries and spawns error entities.

    This is the core of the bug fixing gameplay mechanic:
    1. Monitors boundary health
    2. When health < threshold, spawns ErrorEntity in game world
    3. ErrorEntity contains code snippet that needs fixing
    4. Player interacts with ErrorEntity to open code editor
    5. Fixing the bug heals the boundary

    Attributes:
        boundary_registry: Registry of all error boundaries
        spawn_threshold: Health level below which errors spawn
        spawn_cooldown: Minimum time between spawns (seconds)
        max_active_errors: Maximum number of error entities at once
        difficulty_scale: Difficulty scaling based on player level
    """

    def __init__(self,
                 boundary_registry: BoundaryRegistry,
                 spawn_threshold: float = 0.5,
                 spawn_cooldown: float = 5.0,
                 max_active_errors: int = 3,
                 priority: int = 100):
        """
        Initialize the bug fixing system.

        Args:
            boundary_registry: The boundary registry to monitor
            spawn_threshold: Health threshold for spawning errors
            spawn_cooldown: Cooldown between spawns in seconds
            max_active_errors: Max simultaneous error entities
            priority: System priority
        """
        super().__init__(priority)
        self.boundary_registry = boundary_registry
        self.spawn_threshold = spawn_threshold
        self.spawn_cooldown = spawn_cooldown
        self.max_active_errors = max_active_errors

        # Tracking
        self._last_spawn_time: Dict[str, float] = {}
        self._spawned_errors: Dict[str, str] = {}  # boundary_name -> entity_id
        self._active_error_count = 0
        self._total_errors_spawned = 0
        self._total_errors_fixed = 0

        # Event bus for notifications
        self.event_bus = get_event_bus()

        # Difficulty scaling
        self.difficulty_scale = 1.0
        self.player_level = 1

    def initialize(self, world: World) -> None:
        """Initialize the system."""
        super().initialize(world)

        # Subscribe to relevant events
        self.event_bus.subscribe(ErrorFixedEvent, self._on_error_fixed)
        self.event_bus.subscribe(LevelLoadedEvent, self._on_player_level_up)

        print(f"[BugFixingSystem] Initialized - monitoring {len(self.boundary_registry.get_boundary_names())} boundaries")

    def update(self, world: World, dt: float) -> None:
        """
        Update the bug fixing system.

        Args:
            world: ECS world
            dt: Delta time in seconds
        """
        if not self.enabled:
            return

        # Count active error entities
        self._active_error_count = sum(1 for _ in world.query_single(ErrorEntity))

        # Check if we can spawn more errors
        if self._active_error_count >= self.max_active_errors:
            return

        # Monitor boundaries and spawn errors
        current_time = time.time()

        for boundary_name in self.boundary_registry.get_boundary_names():
            boundary = self.boundary_registry.get_boundary(boundary_name)

            if not boundary or not self._should_spawn_error(boundary, current_time):
                continue

            # Try to spawn error for this boundary
            if self._spawn_error_entity(world, boundary, current_time):
                self._active_error_count += 1

                # Don't spawn too many at once
                if self._active_error_count >= self.max_active_errors:
                    break

    def _should_spawn_error(self, boundary: ErrorBoundary, current_time: float) -> bool:
        """
        Check if an error should be spawned for this boundary.

        Args:
            boundary: The boundary to check
            current_time: Current timestamp

        Returns:
            True if error should spawn
        """
        # Check if boundary health is low enough
        if boundary.health >= self.spawn_threshold:
            return False

        # Check if already has spawned error
        if boundary.name in self._spawned_errors:
            error_entity_id = self._spawned_errors[boundary.name]
            # Check if entity still exists
            if self.world.entity_exists(error_entity_id):
                return False
            else:
                # Entity was fixed/removed, clear tracking
                del self._spawned_errors[boundary.name]

        # Check cooldown
        last_spawn = self._last_spawn_time.get(boundary.name, 0)
        if current_time - last_spawn < self.spawn_cooldown:
            return False

        return True

    def _spawn_error_entity(self, world: World, boundary: ErrorBoundary,
                           current_time: float) -> bool:
        """
        Spawn an error entity for the given boundary.

        Args:
            world: ECS world
            boundary: The boundary with errors
            current_time: Current timestamp

        Returns:
            True if entity was spawned successfully
        """
        # Get relevant error for this boundary
        error_example = self._select_error_example(boundary)
        if not error_example:
            return False

        # Calculate spawn position (near player or random)
        spawn_x, spawn_y = self._calculate_spawn_position(world)

        # Create error entity
        entity = world.create_entity()

        # Add Transform component
        world.add_component(entity.id, Transform(
            x=spawn_x,
            y=spawn_y,
            rotation=0.0,
            scale_x=1.5,
            scale_y=1.5
        ))

        # Add Renderable component
        world.add_component(entity.id, Renderable(
            sprite_path="assets/sprites/error_portal.png",
            layer=10,  # High layer so it's visible
            color=(255, 50, 80, 255),  # Red tint
            visible=True
        ))

        # Add ErrorEntity component with error data
        world.add_component(entity.id, ErrorEntity(
            boundary_name=boundary.name,
            error_type=error_example.error_type,
            error_message=error_example.error_message,
            code_snippet=error_example.broken_code,
            difficulty=error_example.difficulty,
            xp_reward=error_example.xp_reward,
            skill_reward=error_example.skill_reward,
            skill_reward_amount=error_example.skill_reward_amount
        ))

        # Add Tags for easy querying
        world.add_component(entity.id, Tags(tags={"error", "interactive", error_example.error_type}))

        # Track spawned error
        self._spawned_errors[boundary.name] = entity.id
        self._last_spawn_time[boundary.name] = current_time
        self._total_errors_spawned += 1

        # Publish event
        from ..core.event_bus import CorruptionSpreadEvent
        corruption_event = CorruptionSpreadEvent()
        corruption_event.entity_id = 0  # System event
        corruption_event.error_type = error_example.error_type
        corruption_event.source_id = 0
        corruption_event.target_id = 0
        corruption_event.corruption_amount = error_example.difficulty / 10.0
        self.event_bus.publish(corruption_event)

        print(f"[BugFixingSystem] Spawned {error_example.error_type} for boundary '{boundary.name}' at ({spawn_x:.0f}, {spawn_y:.0f})")

        return True

    def _select_error_example(self, boundary: ErrorBoundary) -> Optional[ErrorExample]:
        """
        Select appropriate error example for the boundary.

        Args:
            boundary: The boundary with errors

        Returns:
            ErrorExample or None if no suitable error found
        """
        # Get errors specific to this boundary
        boundary_errors = get_errors_for_boundary(boundary.name)

        if not boundary_errors:
            # No specific errors, get random error
            difficulty_range = self._calculate_difficulty_range()
            return get_random_error(difficulty_range=difficulty_range)

        # Filter by difficulty
        difficulty_range = self._calculate_difficulty_range()
        min_diff, max_diff = difficulty_range

        suitable_errors = [
            err for err in boundary_errors
            if min_diff <= err.difficulty <= max_diff
        ]

        if not suitable_errors:
            # Fall back to any error for this boundary
            suitable_errors = boundary_errors

        return random.choice(suitable_errors)

    def _calculate_difficulty_range(self) -> tuple[int, int]:
        """
        Calculate appropriate difficulty range based on player progression.

        Returns:
            Tuple of (min_difficulty, max_difficulty)
        """
        # Scale difficulty with player level
        base_difficulty = min(10, 1 + (self.player_level - 1) // 2)

        min_difficulty = max(1, base_difficulty - 1)
        max_difficulty = min(10, base_difficulty + 2)

        return min_difficulty, max_difficulty

    def _calculate_spawn_position(self, world: World) -> tuple[float, float]:
        """
        Calculate spawn position for error entity.

        Args:
            world: ECS world

        Returns:
            Tuple of (x, y) coordinates
        """
        # Try to spawn near player
        from ..ecs.component import PlayerTag

        for entity_id, (transform, _) in world.query(Transform, PlayerTag):
            # Spawn at random offset from player
            offset_x = random.uniform(-200, 200)
            offset_y = random.uniform(-200, 200)
            return transform.x + offset_x, transform.y + offset_y

        # No player found, use random position
        return random.uniform(-500, 500), random.uniform(-500, 500)

    def _get_relevant_code(self, boundary: ErrorBoundary) -> str:
        """
        Extract relevant code snippet from error logs.

        Args:
            boundary: The boundary with errors

        Returns:
            Code snippet string
        """
        recent_errors = boundary.get_recent_errors(1)

        if not recent_errors:
            return "# No error information available\npass"

        error_record = recent_errors[0]

        # Extract code context from error
        if "validation_context" in error_record.context:
            context = error_record.context["validation_context"]
            if "code" in context:
                return context["code"]

        # Fallback
        return f"# Error: {error_record.message}\n# Type: {error_record.error_type}"

    def _calculate_difficulty(self, boundary: ErrorBoundary) -> int:
        """
        Calculate difficulty level for the error.

        Args:
            boundary: The boundary with errors

        Returns:
            Difficulty level (1-10)
        """
        # Base difficulty on boundary health and success rate
        health_factor = 1.0 - boundary.health  # Lower health = higher difficulty
        success_factor = 1.0 - boundary.success_rate  # Lower success = harder

        # Combine factors
        difficulty_score = (health_factor * 0.6) + (success_factor * 0.4)

        # Scale to 1-10 range
        difficulty = int(1 + (difficulty_score * 9))

        # Adjust for player level
        difficulty = min(10, difficulty + (self.player_level // 3))

        return max(1, min(10, difficulty))

    def fix_error(self, world: World, entity_id: str, player_code: str) -> tuple[bool, str, Dict[str, Any]]:
        """
        Attempt to fix an error with player's code.

        Args:
            world: ECS world
            entity_id: ID of error entity
            player_code: Code submitted by player

        Returns:
            Tuple of (success, feedback_message, rewards)
        """
        # Get error entity
        error_component = world.get_component(entity_id, ErrorEntity)
        if not error_component:
            return False, "Error entity not found!", {}

        # Get the correct error example
        from .error_examples import get_error_by_type

        # Find the matching error example
        error_examples = get_errors_for_boundary(error_component.boundary_name)
        correct_example = None

        for example in error_examples:
            if (example.error_type == error_component.error_type and
                example.error_message == error_component.error_message):
                correct_example = example
                break

        if not correct_example:
            # Fallback validation - just check if code changed
            if player_code.strip() != error_component.code_snippet.strip():
                is_valid = True
                feedback = "Code accepted! The boundary is healing."
            else:
                return False, "You need to modify the code!", {}
        else:
            # Use proper validation
            is_valid, feedback = correct_example.validate_fix(player_code)

        if not is_valid:
            return False, feedback, {}

        # Fix is correct! Apply healing and rewards
        boundary = self.boundary_registry.get_boundary(error_component.boundary_name)
        if boundary:
            # Heal the boundary
            heal_amount = 0.3
            new_health = min(1.0, boundary.health + heal_amount)
            boundary.reset_health(new_health)

            # Publish boundary health changed event (using HealEvent as closest match)
            from ..core.event_bus import HealEvent
            heal_event = HealEvent()
            heal_event.target_id = 0  # Boundary system
            heal_event.source_id = 0  # Player
            heal_event.heal_amount = heal_amount

        # Calculate rewards
        rewards = {
            "xp": error_component.xp_reward,
            "skill": error_component.skill_reward,
            "skill_points": error_component.skill_reward_amount,
            "boundary_healed": error_component.boundary_name,
            "heal_amount": heal_amount
        }

        # Remove error entity from world
        world.destroy_entity(entity_id)

        # Update tracking
        if error_component.boundary_name in self._spawned_errors:
            del self._spawned_errors[error_component.boundary_name]
        self._total_errors_fixed += 1

        # Publish error fixed event
        fixed_event = ErrorFixedEvent()
        fixed_event.entity_id = 0
        fixed_event.error_type = error_component.error_type
        fixed_event.debugger_id = 0  # Player
        fixed_event.difficulty = error_component.difficulty
        self.event_bus.publish(fixed_event)

        print(f"[BugFixingSystem] Fixed {error_component.error_type} for '{error_component.boundary_name}' - Awarded {rewards['xp']} XP")

        return True, feedback, rewards

    def _on_error_fixed(self, event) -> None:
        """
        Handle error fixed event.

        Args:
            event: The error fixed event
        """
        # Update statistics, could trigger achievements, etc.
        pass

    def _on_player_level_up(self, event: Event) -> None:
        """
        Handle player level up event.

        Args:
            event: The level up event
        """
        # Track player level for difficulty scaling
        self.player_level += 1
        print(f"[BugFixingSystem] Player progressed to level {self.player_level} - adjusting difficulty")

    def get_active_errors(self, world: World) -> list[tuple[str, ErrorEntity]]:
        """
        Get all active error entities.

        Args:
            world: ECS world

        Returns:
            List of (entity_id, ErrorEntity) tuples
        """
        return [(eid, error) for eid, error in world.query_single(ErrorEntity)]

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get system statistics.

        Returns:
            Dictionary with statistics
        """
        return {
            "active_errors": self._active_error_count,
            "total_spawned": self._total_errors_spawned,
            "total_fixed": self._total_errors_fixed,
            "fix_rate": (self._total_errors_fixed / self._total_errors_spawned * 100)
                       if self._total_errors_spawned > 0 else 0,
            "spawn_threshold": self.spawn_threshold,
            "max_active": self.max_active_errors,
            "player_level": self.player_level,
            "boundaries_with_errors": len(self._spawned_errors)
        }

    def shutdown(self) -> None:
        """Clean up when system is removed."""
        # Note: Event unsubscription would require storing listener references
        # For now, just report stats
        print(f"[BugFixingSystem] Shutdown - Fixed {self._total_errors_fixed}/{self._total_errors_spawned} errors")
