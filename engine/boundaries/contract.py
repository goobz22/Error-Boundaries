"""
Contract definitions for the Error Boundary System.

Contracts define the rules and invariants that must be maintained
within each error boundary of the game engine.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Set


@dataclass
class Contract:
    """
    Represents a contract for an error boundary.

    A contract defines what a boundary provides to other systems,
    what it requires from dependencies, and what invariants must
    always be maintained.

    Attributes:
        name: Unique identifier for this contract
        provides: Set of capabilities/resources this boundary provides
        requires: Set of capabilities/resources this boundary needs
        invariants: Dictionary of invariant rules that must always hold
        metadata: Additional contract metadata

    Example:
        >>> contract = Contract(
        ...     name="rendering",
        ...     provides={"sprites", "animations", "rendering_context"},
        ...     requires={"graphics_device", "asset_loader"},
        ...     invariants={
        ...         "sprite_exists": "All sprite references must exist",
        ...         "valid_coordinates": "Coordinates must be within bounds"
        ...     }
        ... )
    """

    name: str
    provides: Set[str] = field(default_factory=set)
    requires: Set[str] = field(default_factory=set)
    invariants: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate contract fields after initialization."""
        if not self.name:
            raise ValueError("Contract name cannot be empty")

        # Ensure provides and requires are sets
        if not isinstance(self.provides, set):
            self.provides = set(self.provides)
        if not isinstance(self.requires, set):
            self.requires = set(self.requires)

    def validates_against(self, other: "Contract") -> bool:
        """
        Check if this contract's requirements are satisfied by another contract.

        Args:
            other: The contract to validate against

        Returns:
            True if all requirements are met, False otherwise
        """
        return self.requires.issubset(other.provides)

    def has_circular_dependency(self, other: "Contract") -> bool:
        """
        Check if there's a circular dependency with another contract.

        Args:
            other: The contract to check against

        Returns:
            True if circular dependency exists, False otherwise
        """
        return (
            bool(self.requires & other.provides) and
            bool(other.requires & self.provides)
        )

    def get_missing_requirements(self, available: Set[str]) -> Set[str]:
        """
        Get the set of requirements not met by available capabilities.

        Args:
            available: Set of available capabilities

        Returns:
            Set of missing requirements
        """
        return self.requires - available

    def add_invariant(self, key: str, description: str) -> None:
        """
        Add a new invariant to the contract.

        Args:
            key: Unique identifier for the invariant
            description: Human-readable description of the invariant
        """
        self.invariants[key] = description

    def remove_invariant(self, key: str) -> None:
        """
        Remove an invariant from the contract.

        Args:
            key: Identifier of the invariant to remove
        """
        self.invariants.pop(key, None)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert contract to dictionary representation.

        Returns:
            Dictionary containing all contract data
        """
        return {
            "name": self.name,
            "provides": list(self.provides),
            "requires": list(self.requires),
            "invariants": self.invariants.copy(),
            "metadata": self.metadata.copy(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Contract":
        """
        Create a Contract from dictionary representation.

        Args:
            data: Dictionary containing contract data

        Returns:
            New Contract instance
        """
        return cls(
            name=data["name"],
            provides=set(data.get("provides", [])),
            requires=set(data.get("requires", [])),
            invariants=dict(data.get("invariants", {})),
            metadata=dict(data.get("metadata", {})),
        )

    def __repr__(self) -> str:
        """String representation of the contract."""
        return (
            f"Contract(name={self.name!r}, "
            f"provides={len(self.provides)}, "
            f"requires={len(self.requires)}, "
            f"invariants={len(self.invariants)})"
        )
