"""
Validator system for the Error Boundary System.

Validators check that changes and state conform to contract invariants
and domain-specific rules.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set
from enum import Enum


class ValidationSeverity(Enum):
    """Severity levels for validation results."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationResult:
    """
    Result of a validation operation.

    Attributes:
        valid: Whether the validation passed
        severity: Severity level of any issues found
        messages: List of validation messages
        violated_invariants: Set of invariant keys that were violated
        context: Additional context about the validation
    """

    valid: bool
    severity: ValidationSeverity = ValidationSeverity.INFO
    messages: List[str] = field(default_factory=list)
    violated_invariants: Set[str] = field(default_factory=set)
    context: Dict[str, Any] = field(default_factory=dict)

    def add_message(self, message: str, severity: Optional[ValidationSeverity] = None) -> None:
        """
        Add a validation message.

        Args:
            message: The validation message
            severity: Optional severity level (will update overall severity if higher)
        """
        self.messages.append(message)
        if severity and self._is_more_severe(severity, self.severity):
            self.severity = severity

    def add_violation(self, invariant_key: str, message: str) -> None:
        """
        Record an invariant violation.

        Args:
            invariant_key: Key of the violated invariant
            message: Description of the violation
        """
        self.violated_invariants.add(invariant_key)
        self.add_message(f"Invariant '{invariant_key}' violated: {message}", ValidationSeverity.ERROR)
        self.valid = False

    @staticmethod
    def _is_more_severe(s1: ValidationSeverity, s2: ValidationSeverity) -> bool:
        """Check if s1 is more severe than s2."""
        severity_order = [
            ValidationSeverity.INFO,
            ValidationSeverity.WARNING,
            ValidationSeverity.ERROR,
            ValidationSeverity.CRITICAL,
        ]
        return severity_order.index(s1) > severity_order.index(s2)

    def merge(self, other: "ValidationResult") -> None:
        """
        Merge another validation result into this one.

        Args:
            other: Another validation result to merge
        """
        self.valid = self.valid and other.valid
        self.messages.extend(other.messages)
        self.violated_invariants.update(other.violated_invariants)
        self.context.update(other.context)
        if self._is_more_severe(other.severity, self.severity):
            self.severity = other.severity

    def __repr__(self) -> str:
        """String representation of the validation result."""
        status = "VALID" if self.valid else "INVALID"
        return f"ValidationResult({status}, {self.severity.value}, {len(self.messages)} messages)"


class Validator(ABC):
    """
    Abstract base class for validators.

    Validators check specific aspects of the game state and changes
    to ensure they conform to contracts and business rules.
    """

    def __init__(self, name: str):
        """
        Initialize the validator.

        Args:
            name: Unique name for this validator
        """
        self.name = name

    @abstractmethod
    def validate(self, state: Dict[str, Any], change: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate the current state and an optional change.

        Args:
            state: Current state to validate
            change: Optional proposed change to validate

        Returns:
            ValidationResult indicating whether validation passed
        """
        pass

    def __repr__(self) -> str:
        """String representation of the validator."""
        return f"{self.__class__.__name__}(name={self.name!r})"


class RenderingValidator(Validator):
    """
    Validator for rendering subsystem.

    Checks:
    - Sprite references exist
    - Coordinates are within valid bounds
    - Z-index values are valid
    - Animation states are valid
    - Texture references are valid
    """

    def __init__(self):
        """Initialize the rendering validator."""
        super().__init__("rendering")
        self.valid_sprites: Set[str] = set()
        self.valid_textures: Set[str] = set()
        self.screen_bounds = {"width": 1920, "height": 1080}

    def register_sprite(self, sprite_id: str) -> None:
        """Register a valid sprite ID."""
        self.valid_sprites.add(sprite_id)

    def register_texture(self, texture_id: str) -> None:
        """Register a valid texture ID."""
        self.valid_textures.add(texture_id)

    def set_screen_bounds(self, width: int, height: int) -> None:
        """Set the valid screen boundaries."""
        self.screen_bounds = {"width": width, "height": height}

    def validate(self, state: Dict[str, Any], change: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate rendering state and changes.

        Args:
            state: Current rendering state
            change: Optional proposed change

        Returns:
            ValidationResult with validation outcome
        """
        result = ValidationResult(valid=True)

        # Validate current state
        if "sprites" in state:
            for sprite_data in state["sprites"]:
                self._validate_sprite(sprite_data, result)

        if "textures" in state:
            for texture_id in state["textures"]:
                if texture_id not in self.valid_textures:
                    result.add_violation(
                        "valid_textures",
                        f"Unknown texture reference: {texture_id}"
                    )

        # Validate proposed change
        if change:
            if "position" in change:
                self._validate_position(change["position"], result)

            if "sprite_id" in change:
                if change["sprite_id"] not in self.valid_sprites:
                    result.add_violation(
                        "sprite_exists",
                        f"Unknown sprite: {change['sprite_id']}"
                    )

            if "z_index" in change:
                self._validate_z_index(change["z_index"], result)

            if "animation_state" in change:
                self._validate_animation_state(change["animation_state"], result)

        return result

    def _validate_sprite(self, sprite_data: Dict[str, Any], result: ValidationResult) -> None:
        """Validate individual sprite data."""
        if "id" in sprite_data and sprite_data["id"] not in self.valid_sprites:
            result.add_violation("sprite_exists", f"Unknown sprite: {sprite_data['id']}")

        if "position" in sprite_data:
            self._validate_position(sprite_data["position"], result)

    def _validate_position(self, position: Dict[str, float], result: ValidationResult) -> None:
        """Validate position coordinates."""
        x = position.get("x", 0)
        y = position.get("y", 0)

        if not (-1000 <= x <= self.screen_bounds["width"] + 1000):
            result.add_violation(
                "valid_coordinates",
                f"X coordinate {x} out of reasonable bounds"
            )

        if not (-1000 <= y <= self.screen_bounds["height"] + 1000):
            result.add_violation(
                "valid_coordinates",
                f"Y coordinate {y} out of reasonable bounds"
            )

    def _validate_z_index(self, z_index: int, result: ValidationResult) -> None:
        """Validate z-index value."""
        if not (-100 <= z_index <= 100):
            result.add_violation("valid_z_index", f"Z-index {z_index} out of valid range [-100, 100]")

    def _validate_animation_state(self, anim_state: str, result: ValidationResult) -> None:
        """Validate animation state."""
        valid_states = {"idle", "walking", "running", "jumping", "attacking", "hurt", "dead"}
        if anim_state not in valid_states:
            result.add_message(
                f"Unknown animation state: {anim_state}",
                ValidationSeverity.WARNING
            )


class MechanicsValidator(Validator):
    """
    Validator for game mechanics subsystem.

    Checks:
    - Health values are within valid range [0, max_health]
    - Damage values are non-negative
    - Speed values are reasonable
    - Resource counts are valid
    - State transitions are legal
    """

    def __init__(self):
        """Initialize the mechanics validator."""
        super().__init__("mechanics")
        self.max_health = 100.0
        self.max_speed = 1000.0

    def validate(self, state: Dict[str, Any], change: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate mechanics state and changes.

        Args:
            state: Current mechanics state
            change: Optional proposed change

        Returns:
            ValidationResult with validation outcome
        """
        result = ValidationResult(valid=True)

        # Validate current state
        if "health" in state:
            self._validate_health(state["health"], state.get("max_health", self.max_health), result)

        if "speed" in state:
            self._validate_speed(state["speed"], result)

        if "resources" in state:
            self._validate_resources(state["resources"], result)

        # Validate proposed change
        if change:
            if "health" in change:
                self._validate_health(
                    change["health"],
                    change.get("max_health", state.get("max_health", self.max_health)),
                    result
                )

            if "damage" in change:
                self._validate_damage(change["damage"], result)

            if "speed" in change:
                self._validate_speed(change["speed"], result)

            if "state_transition" in change:
                self._validate_state_transition(
                    state.get("current_state"),
                    change["state_transition"],
                    result
                )

        return result

    def _validate_health(self, health: float, max_health: float, result: ValidationResult) -> None:
        """Validate health value."""
        if health < 0:
            result.add_violation("health_non_negative", f"Health cannot be negative: {health}")

        if health > max_health:
            result.add_violation("health_within_max", f"Health {health} exceeds maximum {max_health}")

        if max_health <= 0:
            result.add_violation("max_health_positive", f"Max health must be positive: {max_health}")

    def _validate_damage(self, damage: float, result: ValidationResult) -> None:
        """Validate damage value."""
        if damage < 0:
            result.add_violation("damage_non_negative", f"Damage cannot be negative: {damage}")

    def _validate_speed(self, speed: float, result: ValidationResult) -> None:
        """Validate speed value."""
        if speed < 0:
            result.add_violation("speed_non_negative", f"Speed cannot be negative: {speed}")

        if speed > self.max_speed:
            result.add_message(
                f"Speed {speed} exceeds typical maximum {self.max_speed}",
                ValidationSeverity.WARNING
            )

    def _validate_resources(self, resources: Dict[str, int], result: ValidationResult) -> None:
        """Validate resource counts."""
        for resource_name, count in resources.items():
            if count < 0:
                result.add_violation(
                    "resource_non_negative",
                    f"Resource '{resource_name}' count cannot be negative: {count}"
                )

    def _validate_state_transition(
        self,
        current_state: Optional[str],
        new_state: str,
        result: ValidationResult
    ) -> None:
        """Validate state transition legality."""
        valid_transitions = {
            "idle": {"walking", "running", "jumping", "attacking"},
            "walking": {"idle", "running", "jumping", "attacking"},
            "running": {"walking", "idle", "jumping", "attacking"},
            "jumping": {"idle", "walking", "hurt", "dead"},
            "attacking": {"idle", "walking", "hurt"},
            "hurt": {"idle", "dead"},
            "dead": set(),
        }

        if current_state and current_state in valid_transitions:
            if new_state not in valid_transitions[current_state]:
                result.add_violation(
                    "valid_state_transition",
                    f"Invalid transition from '{current_state}' to '{new_state}'"
                )


class StoryValidator(Validator):
    """
    Validator for story/narrative subsystem.

    Checks:
    - Quest states are valid
    - Dialogue choices are available
    - Story flags are consistent
    - Character relationships are valid
    - Timeline consistency
    """

    def __init__(self):
        """Initialize the story validator."""
        super().__init__("story")
        self.valid_quests: Set[str] = set()
        self.valid_characters: Set[str] = set()

    def register_quest(self, quest_id: str) -> None:
        """Register a valid quest ID."""
        self.valid_quests.add(quest_id)

    def register_character(self, character_id: str) -> None:
        """Register a valid character ID."""
        self.valid_characters.add(character_id)

    def validate(self, state: Dict[str, Any], change: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate story state and changes.

        Args:
            state: Current story state
            change: Optional proposed change

        Returns:
            ValidationResult with validation outcome
        """
        result = ValidationResult(valid=True)

        # Validate current state
        if "active_quests" in state:
            for quest_id in state["active_quests"]:
                if quest_id not in self.valid_quests:
                    result.add_violation("valid_quest", f"Unknown quest: {quest_id}")

        if "character_relationships" in state:
            self._validate_relationships(state["character_relationships"], result)

        if "story_flags" in state:
            self._validate_story_flags(state["story_flags"], result)

        # Validate proposed change
        if change:
            if "quest_state" in change:
                self._validate_quest_state(change["quest_state"], result)

            if "dialogue_choice" in change:
                self._validate_dialogue_choice(
                    change["dialogue_choice"],
                    state.get("available_choices", []),
                    result
                )

            if "relationship_change" in change:
                self._validate_relationship_change(change["relationship_change"], result)

        return result

    def _validate_relationships(self, relationships: Dict[str, float], result: ValidationResult) -> None:
        """Validate character relationships."""
        for char_id, value in relationships.items():
            if char_id not in self.valid_characters:
                result.add_message(
                    f"Unknown character in relationship: {char_id}",
                    ValidationSeverity.WARNING
                )

            if not (-100 <= value <= 100):
                result.add_violation(
                    "valid_relationship_value",
                    f"Relationship value {value} out of range [-100, 100]"
                )

    def _validate_story_flags(self, flags: Dict[str, bool], result: ValidationResult) -> None:
        """Validate story flags for consistency."""
        # Check for contradictory flags
        if flags.get("tutorial_completed") and not flags.get("game_started"):
            result.add_violation(
                "story_consistency",
                "Tutorial cannot be completed before game starts"
            )

        if flags.get("final_boss_defeated") and not flags.get("all_dungeons_cleared"):
            result.add_message(
                "Final boss defeated but not all dungeons cleared",
                ValidationSeverity.WARNING
            )

    def _validate_quest_state(self, quest_state: Dict[str, Any], result: ValidationResult) -> None:
        """Validate quest state transition."""
        valid_states = {"not_started", "active", "completed", "failed"}
        state = quest_state.get("state")

        if state not in valid_states:
            result.add_violation("valid_quest_state", f"Invalid quest state: {state}")

        if state == "completed" and quest_state.get("progress", 0) < 100:
            result.add_violation(
                "quest_completion_consistency",
                "Quest marked completed but progress < 100"
            )

    def _validate_dialogue_choice(
        self,
        choice: str,
        available_choices: List[str],
        result: ValidationResult
    ) -> None:
        """Validate dialogue choice availability."""
        if choice not in available_choices:
            result.add_violation(
                "valid_dialogue_choice",
                f"Choice '{choice}' not in available choices"
            )

    def _validate_relationship_change(self, change: Dict[str, Any], result: ValidationResult) -> None:
        """Validate relationship change."""
        character = change.get("character")
        delta = change.get("delta", 0)

        if character not in self.valid_characters:
            result.add_violation("valid_character", f"Unknown character: {character}")

        if abs(delta) > 50:
            result.add_message(
                f"Large relationship change: {delta}",
                ValidationSeverity.WARNING
            )


class DataValidator(Validator):
    """
    Validator for data/persistence subsystem.

    Checks:
    - Save data integrity
    - Configuration validity
    - File format correctness
    - Schema compliance
    - Data type correctness
    """

    def __init__(self):
        """Initialize the data validator."""
        super().__init__("data")
        self.required_save_keys = {"version", "timestamp", "player_data"}
        self.schema_version = "1.0.0"

    def validate(self, state: Dict[str, Any], change: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate data state and changes.

        Args:
            state: Current data state
            change: Optional proposed change

        Returns:
            ValidationResult with validation outcome
        """
        result = ValidationResult(valid=True)

        # Validate current state
        if "save_data" in state:
            self._validate_save_data(state["save_data"], result)

        if "config" in state:
            self._validate_config(state["config"], result)

        # Validate proposed change
        if change:
            if "save_operation" in change:
                self._validate_save_operation(change["save_operation"], result)

            if "data_types" in change:
                self._validate_data_types(change["data_types"], result)

            if "schema_version" in change:
                self._validate_schema_version(change["schema_version"], result)

        return result

    def _validate_save_data(self, save_data: Dict[str, Any], result: ValidationResult) -> None:
        """Validate save data structure."""
        missing_keys = self.required_save_keys - set(save_data.keys())
        if missing_keys:
            result.add_violation(
                "save_data_complete",
                f"Missing required keys in save data: {missing_keys}"
            )

        if "version" in save_data and save_data["version"] != self.schema_version:
            result.add_message(
                f"Save data version mismatch: {save_data['version']} vs {self.schema_version}",
                ValidationSeverity.WARNING
            )

        if "timestamp" in save_data:
            try:
                timestamp = float(save_data["timestamp"])
                if timestamp < 0:
                    result.add_violation("valid_timestamp", "Timestamp cannot be negative")
            except (ValueError, TypeError):
                result.add_violation("valid_timestamp", "Invalid timestamp format")

    def _validate_config(self, config: Dict[str, Any], result: ValidationResult) -> None:
        """Validate configuration data."""
        if "graphics" in config:
            graphics = config["graphics"]
            if "resolution" in graphics:
                width, height = graphics["resolution"].get("width"), graphics["resolution"].get("height")
                if width and height:
                    if width < 640 or height < 480:
                        result.add_violation(
                            "valid_resolution",
                            f"Resolution {width}x{height} below minimum 640x480"
                        )

        if "audio" in config:
            audio = config["audio"]
            for key in ["master_volume", "music_volume", "sfx_volume"]:
                if key in audio:
                    volume = audio[key]
                    if not (0 <= volume <= 1):
                        result.add_violation(
                            "valid_volume",
                            f"{key} must be between 0 and 1: {volume}"
                        )

    def _validate_save_operation(self, operation: Dict[str, Any], result: ValidationResult) -> None:
        """Validate save operation."""
        op_type = operation.get("type")
        valid_operations = {"save", "load", "delete", "list"}

        if op_type not in valid_operations:
            result.add_violation("valid_operation", f"Invalid operation type: {op_type}")

        if op_type in {"save", "load", "delete"} and "slot" not in operation:
            result.add_violation("operation_complete", f"{op_type} operation missing slot")

    def _validate_data_types(self, data_types: Dict[str, type], result: ValidationResult) -> None:
        """Validate data type specifications."""
        valid_types = {int, float, str, bool, list, dict, type(None)}

        for key, expected_type in data_types.items():
            if expected_type not in valid_types:
                result.add_message(
                    f"Unusual data type for '{key}': {expected_type}",
                    ValidationSeverity.WARNING
                )

    def _validate_schema_version(self, version: str, result: ValidationResult) -> None:
        """Validate schema version format."""
        parts = version.split(".")
        if len(parts) != 3:
            result.add_violation("valid_schema_version", f"Invalid version format: {version}")
        else:
            try:
                for part in parts:
                    int(part)
            except ValueError:
                result.add_violation("valid_schema_version", f"Invalid version format: {version}")
