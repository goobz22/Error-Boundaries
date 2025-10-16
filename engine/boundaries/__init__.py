"""
Error Boundary System for the Error Boundaries game engine.

This package provides a comprehensive error boundary system for managing
contracts, validation, and error propagation across game subsystems.
"""

from .contract import Contract
from .validator import (
    Validator,
    ValidationResult,
    RenderingValidator,
    MechanicsValidator,
    StoryValidator,
    DataValidator,
)
from .boundary import ErrorBoundary
from .registry import BoundaryRegistry
from .monitor import BoundaryMonitor

__all__ = [
    "Contract",
    "Validator",
    "ValidationResult",
    "RenderingValidator",
    "MechanicsValidator",
    "StoryValidator",
    "DataValidator",
    "ErrorBoundary",
    "BoundaryRegistry",
    "BoundaryMonitor",
]
