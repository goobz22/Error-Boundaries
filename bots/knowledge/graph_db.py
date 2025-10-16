"""
Graph database utilities for the Knowledge Base system.
Manages concept relationships using NetworkX.
"""

import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple
import networkx as nx
import json


class GraphDB:
    """
    Wrapper around NetworkX for managing concept relationships.
    Provides methods for adding concepts, relationships, and querying the graph.
    """

    def __init__(self, graph_path: Optional[str] = None):
        """
        Initialize the graph database.

        Args:
            graph_path: Path to save/load the graph from
        """
        self.graph_path = graph_path
        self.graph = nx.DiGraph()
        self._load_graph()

    def _load_graph(self):
        """Load the graph from disk if it exists."""
        if self.graph_path and Path(self.graph_path).exists():
            try:
                # Try pickle first (faster)
                with open(self.graph_path, 'rb') as f:
                    self.graph = pickle.load(f)
                print(f"Loaded graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
            except Exception as e:
                print(f"Failed to load graph from {self.graph_path}: {e}")
                self.graph = nx.DiGraph()

    def save_graph(self):
        """Save the graph to disk."""
        if self.graph_path:
            try:
                # Save as pickle
                Path(self.graph_path).parent.mkdir(parents=True, exist_ok=True)
                with open(self.graph_path, 'wb') as f:
                    pickle.dump(self.graph, f)

                # Also save as GraphML for external tools
                graphml_path = str(self.graph_path).replace('.pkl', '.graphml')
                nx.write_graphml(self.graph, graphml_path)
                print(f"Saved graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
            except Exception as e:
                print(f"Failed to save graph to {self.graph_path}: {e}")

    def add_concept(self, concept_id: str, attributes: Dict[str, Any]):
        """
        Add a concept node to the graph.

        Args:
            concept_id: Unique identifier for the concept
            attributes: Dictionary of concept attributes
        """
        self.graph.add_node(concept_id, **attributes)

    def add_relationship(self, from_concept: str, to_concept: str,
                        relationship_type: str = "related_to", **attributes):
        """
        Add a relationship edge between concepts.

        Args:
            from_concept: Source concept ID
            to_concept: Target concept ID
            relationship_type: Type of relationship
            **attributes: Additional edge attributes
        """
        self.graph.add_edge(from_concept, to_concept,
                          relationship_type=relationship_type, **attributes)

    def get_concept(self, concept_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a concept and its attributes.

        Args:
            concept_id: Concept identifier

        Returns:
            Dictionary of concept attributes or None
        """
        if concept_id in self.graph:
            return dict(self.graph.nodes[concept_id])
        return None

    def get_related_concepts(self, concept_id: str,
                            relationship_type: Optional[str] = None,
                            max_depth: int = 1) -> List[Dict[str, Any]]:
        """
        Get concepts related to the given concept.

        Args:
            concept_id: Source concept ID
            relationship_type: Filter by relationship type (optional)
            max_depth: Maximum depth to traverse (1 = direct neighbors only)

        Returns:
            List of related concepts with their attributes
        """
        if concept_id not in self.graph:
            return []

        related = []
        visited = set()

        def traverse(node_id: str, depth: int):
            if depth > max_depth or node_id in visited:
                return
            visited.add(node_id)

            # Get outgoing edges
            for _, target, edge_data in self.graph.out_edges(node_id, data=True):
                if target != concept_id:  # Don't include the source concept
                    if relationship_type is None or edge_data.get('relationship_type') == relationship_type:
                        concept_data = dict(self.graph.nodes[target])
                        concept_data['concept_id'] = target
                        concept_data['relationship_type'] = edge_data.get('relationship_type', 'related_to')
                        concept_data['depth'] = depth
                        related.append(concept_data)

                    if depth < max_depth:
                        traverse(target, depth + 1)

            # Get incoming edges
            for source, _, edge_data in self.graph.in_edges(node_id, data=True):
                if source != concept_id:  # Don't include the source concept
                    if relationship_type is None or edge_data.get('relationship_type') == relationship_type:
                        concept_data = dict(self.graph.nodes[source])
                        concept_data['concept_id'] = source
                        concept_data['relationship_type'] = edge_data.get('relationship_type', 'related_to')
                        concept_data['depth'] = depth
                        related.append(concept_data)

                    if depth < max_depth:
                        traverse(source, depth + 1)

        traverse(concept_id, 1)

        # Remove duplicates while preserving order
        seen = set()
        unique_related = []
        for item in related:
            item_id = item['concept_id']
            if item_id not in seen:
                seen.add(item_id)
                unique_related.append(item)

        return unique_related

    def find_shortest_path(self, from_concept: str, to_concept: str) -> Optional[List[str]]:
        """
        Find the shortest path between two concepts.

        Args:
            from_concept: Source concept ID
            to_concept: Target concept ID

        Returns:
            List of concept IDs forming the path, or None if no path exists
        """
        try:
            # Convert to undirected for pathfinding
            undirected = self.graph.to_undirected()
            return nx.shortest_path(undirected, from_concept, to_concept)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def get_concept_neighbors(self, concept_id: str, direction: str = "both") -> List[str]:
        """
        Get direct neighbors of a concept.

        Args:
            concept_id: Concept ID
            direction: "in", "out", or "both"

        Returns:
            List of neighbor concept IDs
        """
        if concept_id not in self.graph:
            return []

        neighbors = set()

        if direction in ["out", "both"]:
            neighbors.update(self.graph.successors(concept_id))

        if direction in ["in", "both"]:
            neighbors.update(self.graph.predecessors(concept_id))

        return list(neighbors)

    def get_concept_count(self) -> int:
        """Get the total number of concepts in the graph."""
        return self.graph.number_of_nodes()

    def get_relationship_count(self) -> int:
        """Get the total number of relationships in the graph."""
        return self.graph.number_of_edges()

    def search_concepts_by_attribute(self, attribute: str, value: Any) -> List[Dict[str, Any]]:
        """
        Search for concepts with a specific attribute value.

        Args:
            attribute: Attribute name
            value: Attribute value to match

        Returns:
            List of matching concepts
        """
        results = []
        for node_id, node_data in self.graph.nodes(data=True):
            if attribute in node_data and node_data[attribute] == value:
                concept_data = dict(node_data)
                concept_data['concept_id'] = node_id
                results.append(concept_data)
        return results

    def get_concepts_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        Get all concepts in a specific category.

        Args:
            category: Category name

        Returns:
            List of concepts in the category
        """
        return self.search_concepts_by_attribute('category', category)

    def get_concepts_by_type(self, concept_type: str) -> List[Dict[str, Any]]:
        """
        Get all concepts of a specific type.

        Args:
            concept_type: Type name

        Returns:
            List of concepts of the type
        """
        return self.search_concepts_by_attribute('type', concept_type)

    def get_all_concepts(self) -> List[Dict[str, Any]]:
        """
        Get all concepts in the graph.

        Returns:
            List of all concepts with their attributes
        """
        results = []
        for node_id, node_data in self.graph.nodes(data=True):
            concept_data = dict(node_data)
            concept_data['concept_id'] = node_id
            results.append(concept_data)
        return results

    def export_to_json(self, output_path: str):
        """
        Export the graph to JSON format.

        Args:
            output_path: Path to save JSON file
        """
        data = {
            "nodes": [
                {"id": node_id, **node_data}
                for node_id, node_data in self.graph.nodes(data=True)
            ],
            "edges": [
                {"source": u, "target": v, **edge_data}
                for u, v, edge_data in self.graph.edges(data=True)
            ]
        }

        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)

    def get_graph_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the graph.

        Returns:
            Dictionary with graph statistics
        """
        return {
            "node_count": self.graph.number_of_nodes(),
            "edge_count": self.graph.number_of_edges(),
            "density": nx.density(self.graph),
            "is_connected": nx.is_weakly_connected(self.graph),
            "avg_degree": sum(dict(self.graph.degree()).values()) / max(self.graph.number_of_nodes(), 1)
        }

    def clear(self):
        """Clear all nodes and edges from the graph."""
        self.graph.clear()
        if self.graph_path:
            self.save_graph()

    def __repr__(self):
        return f"GraphDB(nodes={self.graph.number_of_nodes()}, edges={self.graph.number_of_edges()})"
