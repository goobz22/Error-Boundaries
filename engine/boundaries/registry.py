"""
BoundaryRegistry for managing all error boundaries.

The registry maintains a dependency graph of boundaries and handles
cascading validation across dependent subsystems.
"""

from typing import Dict, List, Optional, Set, Any, Tuple
import networkx as nx
from collections import defaultdict

from .boundary import ErrorBoundary
from .contract import Contract
from .validator import ValidationResult, ValidationSeverity


class BoundaryRegistry:
    """
    Central registry for managing all error boundaries.

    The registry:
    - Maintains all error boundaries
    - Tracks dependency relationships using a directed graph
    - Validates changes with cascading effects
    - Detects circular dependencies
    - Provides system-wide health monitoring

    Attributes:
        boundaries: Dictionary mapping boundary names to ErrorBoundary instances
        dependency_graph: NetworkX DiGraph representing boundary dependencies
    """

    def __init__(self):
        """Initialize the boundary registry."""
        self._boundaries: Dict[str, ErrorBoundary] = {}
        self._dependency_graph: nx.DiGraph = nx.DiGraph()
        self._capability_providers: Dict[str, Set[str]] = defaultdict(set)

    def register_boundary(self, boundary: ErrorBoundary) -> None:
        """
        Register a new error boundary.

        Args:
            boundary: The error boundary to register

        Raises:
            ValueError: If boundary with same name already exists
        """
        if boundary.name in self._boundaries:
            raise ValueError(f"Boundary '{boundary.name}' already registered")

        # Register the boundary
        self._boundaries[boundary.name] = boundary

        # Add to dependency graph
        self._dependency_graph.add_node(boundary.name, boundary=boundary)

        # Track what capabilities this boundary provides
        for capability in boundary.contract.provides:
            self._capability_providers[capability].add(boundary.name)

        # Create dependency edges based on requirements
        self._update_dependencies(boundary)

    def unregister_boundary(self, name: str) -> None:
        """
        Unregister an error boundary.

        Args:
            name: Name of boundary to unregister

        Raises:
            KeyError: If boundary doesn't exist
        """
        if name not in self._boundaries:
            raise KeyError(f"Boundary '{name}' not found")

        boundary = self._boundaries[name]

        # Remove from capability providers
        for capability in boundary.contract.provides:
            self._capability_providers[capability].discard(name)
            if not self._capability_providers[capability]:
                del self._capability_providers[capability]

        # Remove from graph
        self._dependency_graph.remove_node(name)

        # Remove from boundaries
        del self._boundaries[name]

    def get_boundary(self, name: str) -> Optional[ErrorBoundary]:
        """
        Get a boundary by name.

        Args:
            name: Name of the boundary

        Returns:
            ErrorBoundary instance or None if not found
        """
        return self._boundaries.get(name)

    def get_all_boundaries(self) -> List[ErrorBoundary]:
        """
        Get all registered boundaries.

        Returns:
            List of all ErrorBoundary instances
        """
        return list(self._boundaries.values())

    def get_boundary_names(self) -> List[str]:
        """
        Get names of all registered boundaries.

        Returns:
            List of boundary names
        """
        return list(self._boundaries.keys())

    def validate_change(
        self,
        boundary_name: str,
        change: Dict[str, Any],
        cascade: bool = True
    ) -> ValidationResult:
        """
        Validate a change to a boundary, optionally cascading to dependencies.

        Args:
            boundary_name: Name of the boundary to validate change for
            change: The proposed change
            cascade: Whether to cascade validation to dependent boundaries

        Returns:
            ValidationResult aggregating results from boundary and dependencies

        Raises:
            KeyError: If boundary doesn't exist
        """
        if boundary_name not in self._boundaries:
            raise KeyError(f"Boundary '{boundary_name}' not found")

        boundary = self._boundaries[boundary_name]

        # Validate at the primary boundary
        result = boundary.validate_change(change)

        # If cascading is enabled, validate dependent boundaries
        if cascade:
            dependent_boundaries = self.get_dependent_boundaries(boundary_name)

            for dep_name in dependent_boundaries:
                dep_boundary = self._boundaries[dep_name]

                # Validate how this change affects the dependent boundary
                # The dependent boundary needs to validate its state still holds
                dep_result = dep_boundary.validator.validate(dep_boundary.get_state())

                if not dep_result.valid:
                    dep_result.add_message(
                        f"Change in '{boundary_name}' causes violation in '{dep_name}'",
                        ValidationSeverity.ERROR
                    )
                    dep_boundary.record_failure(dep_result)

                # Merge dependent validation result
                result.merge(dep_result)

        return result

    def get_dependent_boundaries(self, boundary_name: str) -> List[str]:
        """
        Get boundaries that depend on the specified boundary.

        Args:
            boundary_name: Name of the boundary

        Returns:
            List of dependent boundary names
        """
        if boundary_name not in self._dependency_graph:
            return []

        # Find all nodes that have an edge TO this boundary
        # (they depend on it)
        return list(self._dependency_graph.predecessors(boundary_name))

    def get_dependencies(self, boundary_name: str) -> List[str]:
        """
        Get boundaries that the specified boundary depends on.

        Args:
            boundary_name: Name of the boundary

        Returns:
            List of dependency boundary names
        """
        if boundary_name not in self._dependency_graph:
            return []

        # Find all nodes that this boundary has edges TO
        # (this boundary depends on them)
        return list(self._dependency_graph.successors(boundary_name))

    def get_boundary_health(self, boundary_name: str) -> float:
        """
        Get health of a specific boundary.

        Args:
            boundary_name: Name of the boundary

        Returns:
            Health value (0.0-1.0)

        Raises:
            KeyError: If boundary doesn't exist
        """
        if boundary_name not in self._boundaries:
            raise KeyError(f"Boundary '{boundary_name}' not found")

        return self._boundaries[boundary_name].health

    def get_system_health(self) -> float:
        """
        Get overall system health (average of all boundaries).

        Returns:
            Average health across all boundaries
        """
        if not self._boundaries:
            return 1.0

        total_health = sum(b.health for b in self._boundaries.values())
        return total_health / len(self._boundaries)

    def get_unhealthy_boundaries(self, threshold: float = 0.5) -> List[Tuple[str, float]]:
        """
        Get boundaries with health below threshold.

        Args:
            threshold: Health threshold (default 0.5)

        Returns:
            List of (boundary_name, health) tuples for unhealthy boundaries
        """
        return [
            (name, boundary.health)
            for name, boundary in self._boundaries.items()
            if boundary.health < threshold
        ]

    def get_critical_boundaries(self) -> List[str]:
        """
        Get boundaries in critical state (health < 0.1).

        Returns:
            List of boundary names in critical state
        """
        return [
            name
            for name, boundary in self._boundaries.items()
            if boundary.is_critical
        ]

    def check_circular_dependencies(self) -> List[List[str]]:
        """
        Check for circular dependencies in the boundary graph.

        Returns:
            List of cycles, where each cycle is a list of boundary names
        """
        try:
            cycles = list(nx.simple_cycles(self._dependency_graph))
            return cycles
        except nx.NetworkXNoCycle:
            return []

    def get_topological_order(self) -> List[str]:
        """
        Get boundaries in topological order (dependencies first).

        Returns:
            List of boundary names in topological order

        Raises:
            ValueError: If circular dependencies exist
        """
        try:
            return list(nx.topological_sort(self._dependency_graph))
        except nx.NetworkXError as e:
            raise ValueError(f"Cannot compute topological order: {e}")

    def get_dependency_chain(self, boundary_name: str) -> List[str]:
        """
        Get full dependency chain for a boundary (all transitive dependencies).

        Args:
            boundary_name: Name of the boundary

        Returns:
            List of all dependencies (direct and indirect)
        """
        if boundary_name not in self._dependency_graph:
            return []

        # Use BFS to find all reachable dependencies
        dependencies = set()
        to_visit = [boundary_name]
        visited = set()

        while to_visit:
            current = to_visit.pop(0)
            if current in visited:
                continue
            visited.add(current)

            for dep in self._dependency_graph.successors(current):
                dependencies.add(dep)
                to_visit.append(dep)

        return list(dependencies)

    def get_impact_chain(self, boundary_name: str) -> List[str]:
        """
        Get full impact chain for a boundary (all boundaries affected by it).

        Args:
            boundary_name: Name of the boundary

        Returns:
            List of all boundaries impacted (direct and indirect)
        """
        if boundary_name not in self._dependency_graph:
            return []

        # Use BFS to find all boundaries that depend on this one
        impacted = set()
        to_visit = [boundary_name]
        visited = set()

        while to_visit:
            current = to_visit.pop(0)
            if current in visited:
                continue
            visited.add(current)

            for dependent in self._dependency_graph.predecessors(current):
                impacted.add(dependent)
                to_visit.append(dependent)

        return list(impacted)

    def validate_contract_satisfaction(self) -> Dict[str, List[str]]:
        """
        Validate that all boundary contracts are satisfied.

        Returns:
            Dictionary mapping boundary names to lists of unsatisfied requirements
        """
        unsatisfied = {}

        # Get all available capabilities in the system
        available_capabilities = set()
        for boundary in self._boundaries.values():
            available_capabilities.update(boundary.contract.provides)

        # Check each boundary's requirements
        for name, boundary in self._boundaries.items():
            missing = boundary.contract.get_missing_requirements(available_capabilities)
            if missing:
                unsatisfied[name] = list(missing)

        return unsatisfied

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive registry statistics.

        Returns:
            Dictionary containing registry statistics
        """
        return {
            "total_boundaries": len(self._boundaries),
            "system_health": self.get_system_health(),
            "unhealthy_boundaries": len(self.get_unhealthy_boundaries()),
            "critical_boundaries": len(self.get_critical_boundaries()),
            "total_capabilities": len(self._capability_providers),
            "dependency_edges": self._dependency_graph.number_of_edges(),
            "circular_dependencies": len(self.check_circular_dependencies()),
            "unsatisfied_contracts": len(self.validate_contract_satisfaction()),
        }

    def get_boundary_statistics(self) -> List[Dict[str, Any]]:
        """
        Get statistics for all boundaries.

        Returns:
            List of dictionaries containing per-boundary statistics
        """
        return [
            {
                **boundary.get_statistics(),
                "dependencies": len(self.get_dependencies(name)),
                "dependents": len(self.get_dependent_boundaries(name)),
            }
            for name, boundary in self._boundaries.items()
        ]

    def _update_dependencies(self, boundary: ErrorBoundary) -> None:
        """
        Update dependency edges for a boundary based on its requirements.

        Args:
            boundary: The boundary to update dependencies for
        """
        # For each requirement, find which boundary provides it
        for requirement in boundary.contract.requires:
            if requirement in self._capability_providers:
                # Add edge from this boundary to each provider
                for provider_name in self._capability_providers[requirement]:
                    if provider_name != boundary.name:
                        # Edge direction: dependent -> dependency
                        self._dependency_graph.add_edge(boundary.name, provider_name)

    def visualize_dependencies(self) -> str:
        """
        Generate a text representation of the dependency graph.

        Returns:
            String representation of dependencies
        """
        lines = ["Boundary Dependency Graph:", "=" * 50]

        for boundary_name in sorted(self._boundaries.keys()):
            boundary = self._boundaries[boundary_name]
            dependencies = self.get_dependencies(boundary_name)
            dependents = self.get_dependent_boundaries(boundary_name)

            lines.append(f"\n{boundary_name} (health: {boundary.health:.2f})")

            if dependencies:
                lines.append(f"  Depends on: {', '.join(dependencies)}")
            else:
                lines.append("  Depends on: none")

            if dependents:
                lines.append(f"  Required by: {', '.join(dependents)}")
            else:
                lines.append("  Required by: none")

            lines.append(f"  Provides: {', '.join(boundary.contract.provides)}")
            lines.append(f"  Requires: {', '.join(boundary.contract.requires)}")

        return "\n".join(lines)

    def __repr__(self) -> str:
        """String representation of the registry."""
        return (
            f"BoundaryRegistry("
            f"boundaries={len(self._boundaries)}, "
            f"health={self.get_system_health():.2f})"
        )
