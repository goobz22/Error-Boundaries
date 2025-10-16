"""
ErrorBoundary class for the Error Boundary System.

Error boundaries encapsulate subsystems and manage their contracts,
validation, health tracking, and error propagation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from collections import deque

from .contract import Contract
from .validator import Validator, ValidationResult, ValidationSeverity


@dataclass
class ErrorRecord:
    """
    Record of an error that occurred within a boundary.

    Attributes:
        timestamp: When the error occurred
        error_type: Type of error (validation, runtime, etc.)
        severity: Severity level of the error
        message: Error message
        context: Additional context about the error
        validation_result: Optional validation result if from validation
    """
    timestamp: datetime
    error_type: str
    severity: ValidationSeverity
    message: str
    context: Dict[str, Any] = field(default_factory=dict)
    validation_result: Optional[ValidationResult] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert error record to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "error_type": self.error_type,
            "severity": self.severity.value,
            "message": self.message,
            "context": self.context,
        }


class ErrorBoundary:
    """
    Manages a single error boundary for a game subsystem.

    An error boundary encapsulates a subsystem (rendering, mechanics, etc.)
    and provides:
    - Contract enforcement
    - Validation of changes
    - Health tracking
    - Error logging and recovery
    - Guardian bot integration

    Attributes:
        name: Unique identifier for this boundary
        contract: The contract this boundary enforces
        validator: Validator for checking changes
        guardian_bot: Optional AI guardian for this boundary
        health: Current health value (0.0 to 1.0)
        max_error_history: Maximum number of errors to keep in history
    """

    def __init__(
        self,
        name: str,
        contract: Contract,
        validator: Validator,
        guardian_bot: Optional[str] = None,
        initial_health: float = 1.0,
        max_error_history: int = 100,
    ):
        """
        Initialize an error boundary.

        Args:
            name: Unique identifier for this boundary
            contract: The contract this boundary enforces
            validator: Validator for checking changes
            guardian_bot: Optional name of guardian bot
            initial_health: Initial health value (0.0-1.0)
            max_error_history: Maximum number of errors to keep

        Raises:
            ValueError: If health is not in valid range
        """
        if not 0.0 <= initial_health <= 1.0:
            raise ValueError(f"Health must be between 0.0 and 1.0, got {initial_health}")

        self.name = name
        self.contract = contract
        self.validator = validator
        self.guardian_bot = guardian_bot
        self._health = initial_health
        self.max_error_history = max_error_history

        # Error tracking
        self._error_history: deque = deque(maxlen=max_error_history)
        self._success_count = 0
        self._failure_count = 0
        self._total_validations = 0

        # State tracking
        self._current_state: Dict[str, Any] = {}
        self._is_degraded = False
        self._last_validation: Optional[ValidationResult] = None

    @property
    def health(self) -> float:
        """Get current health value (0.0-1.0)."""
        return self._health

    @property
    def is_healthy(self) -> bool:
        """Check if boundary is in healthy state (health >= 0.5)."""
        return self._health >= 0.5

    @property
    def is_degraded(self) -> bool:
        """Check if boundary is degraded."""
        return self._is_degraded or self._health < 0.3

    @property
    def is_critical(self) -> bool:
        """Check if boundary is in critical state (health < 0.1)."""
        return self._health < 0.1

    @property
    def error_history(self) -> List[ErrorRecord]:
        """Get list of recent errors."""
        return list(self._error_history)

    @property
    def success_rate(self) -> float:
        """Calculate success rate of validations."""
        if self._total_validations == 0:
            return 1.0
        return self._success_count / self._total_validations

    def validate_change(self, change: Dict[str, Any]) -> ValidationResult:
        """
        Validate a proposed change against the contract.

        Args:
            change: The proposed change to validate

        Returns:
            ValidationResult indicating whether the change is valid
        """
        self._total_validations += 1

        try:
            # Run validator
            result = self.validator.validate(self._current_state, change)
            self._last_validation = result

            # Update success/failure counts
            if result.valid:
                self.record_success()
            else:
                self.record_failure(result)

            return result

        except Exception as e:
            # Handle validation errors
            error_result = ValidationResult(valid=False, severity=ValidationSeverity.CRITICAL)
            error_result.add_message(f"Validation error: {str(e)}", ValidationSeverity.CRITICAL)

            self.record_failure(error_result)
            self._log_error(
                error_type="validation_exception",
                severity=ValidationSeverity.CRITICAL,
                message=f"Exception during validation: {str(e)}",
                context={"change": change, "exception": type(e).__name__}
            )

            return error_result

    def record_success(self) -> None:
        """Record a successful validation."""
        self._success_count += 1

        # Gradually improve health on success (up to max 1.0)
        health_recovery = 0.01
        self._health = min(1.0, self._health + health_recovery)

        # Clear degraded flag if health is good
        if self._health >= 0.5:
            self._is_degraded = False

    def record_failure(self, validation_result: ValidationResult) -> None:
        """
        Record a failed validation.

        Args:
            validation_result: The validation result containing failure details
        """
        self._failure_count += 1

        # Decrease health based on severity
        severity_damage = {
            ValidationSeverity.INFO: 0.0,
            ValidationSeverity.WARNING: 0.01,
            ValidationSeverity.ERROR: 0.05,
            ValidationSeverity.CRITICAL: 0.15,
        }
        damage = severity_damage.get(validation_result.severity, 0.05)
        self._health = max(0.0, self._health - damage)

        # Mark as degraded if health is low
        if self._health < 0.5:
            self._is_degraded = True

        # Log the error
        self._log_error(
            error_type="validation_failure",
            severity=validation_result.severity,
            message="; ".join(validation_result.messages),
            context={
                "violated_invariants": list(validation_result.violated_invariants),
                "validation_context": validation_result.context,
            },
            validation_result=validation_result,
        )

    def apply_change(self, change: Dict[str, Any]) -> bool:
        """
        Apply a validated change to the boundary state.

        Args:
            change: The change to apply

        Returns:
            True if change was applied successfully, False otherwise
        """
        # Validate first
        result = self.validate_change(change)
        if not result.valid:
            return False

        # Apply the change to current state
        try:
            self._current_state.update(change)
            return True
        except Exception as e:
            self._log_error(
                error_type="state_update_error",
                severity=ValidationSeverity.ERROR,
                message=f"Failed to apply change: {str(e)}",
                context={"change": change, "exception": type(e).__name__}
            )
            return False

    def get_state(self) -> Dict[str, Any]:
        """
        Get current boundary state.

        Returns:
            Copy of current state dictionary
        """
        return self._current_state.copy()

    def set_state(self, state: Dict[str, Any], validate: bool = True) -> bool:
        """
        Set the boundary state.

        Args:
            state: New state to set
            validate: Whether to validate the state first

        Returns:
            True if state was set successfully, False otherwise
        """
        if validate:
            result = self.validator.validate(state)
            if not result.valid:
                self.record_failure(result)
                return False
            self.record_success()

        self._current_state = state.copy()
        return True

    def reset_health(self, health: float = 1.0) -> None:
        """
        Reset boundary health to specified value.

        Args:
            health: New health value (0.0-1.0)

        Raises:
            ValueError: If health is not in valid range
        """
        if not 0.0 <= health <= 1.0:
            raise ValueError(f"Health must be between 0.0 and 1.0, got {health}")

        self._health = health
        self._is_degraded = health < 0.5

    def clear_error_history(self) -> None:
        """Clear all recorded errors."""
        self._error_history.clear()

    def get_recent_errors(self, count: int = 10) -> List[ErrorRecord]:
        """
        Get most recent errors.

        Args:
            count: Number of recent errors to retrieve

        Returns:
            List of recent error records
        """
        return list(self._error_history)[-count:]

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get boundary statistics.

        Returns:
            Dictionary containing boundary statistics
        """
        return {
            "name": self.name,
            "health": self._health,
            "is_healthy": self.is_healthy,
            "is_degraded": self.is_degraded,
            "is_critical": self.is_critical,
            "total_validations": self._total_validations,
            "success_count": self._success_count,
            "failure_count": self._failure_count,
            "success_rate": self.success_rate,
            "error_history_size": len(self._error_history),
            "guardian_bot": self.guardian_bot,
        }

    def _log_error(
        self,
        error_type: str,
        severity: ValidationSeverity,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        validation_result: Optional[ValidationResult] = None,
    ) -> None:
        """
        Log an error to the error history.

        Args:
            error_type: Type of error
            severity: Severity level
            message: Error message
            context: Additional context
            validation_result: Optional validation result
        """
        error_record = ErrorRecord(
            timestamp=datetime.now(),
            error_type=error_type,
            severity=severity,
            message=message,
            context=context or {},
            validation_result=validation_result,
        )
        self._error_history.append(error_record)

    def __repr__(self) -> str:
        """String representation of the boundary."""
        return (
            f"ErrorBoundary(name={self.name!r}, "
            f"health={self._health:.2f}, "
            f"success_rate={self.success_rate:.2%})"
        )
