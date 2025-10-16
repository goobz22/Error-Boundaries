"""
Main Knowledge Base interface for the Error Boundaries game engine.
Integrates ChromaDB for vector storage and NetworkX for concept graphs.
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import chromadb
from chromadb.config import Settings

from .embeddings import generate_embedding, generate_embeddings
from .graph_db import GraphDB


class KnowledgeBase:
    """
    Main interface for the Knowledge Base system.
    Manages concepts, relationships, and semantic search using ChromaDB and NetworkX.
    """

    def __init__(self, data_dir: str = None, first_principles_dir: str = None):
        """
        Initialize the Knowledge Base.

        Args:
            data_dir: Directory for ChromaDB storage
            first_principles_dir: Directory containing first principles JSON files
        """
        if data_dir is None:
            data_dir = r"C:\Users\Matt-PC\Documents\Error Boundaries\data\knowledge.chromadb"

        if first_principles_dir is None:
            first_principles_dir = r"C:\Users\Matt-PC\Documents\Error Boundaries\bots\knowledge\first_principles"

        self.data_dir = Path(data_dir)
        self.first_principles_dir = Path(first_principles_dir)

        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.first_principles_dir.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB with persistent storage
        self.chroma_client = chromadb.PersistentClient(
            path=str(self.data_dir),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collections
        self.concepts_collection = self.chroma_client.get_or_create_collection(
            name="concepts",
            metadata={"description": "Game engine concepts and their embeddings"}
        )

        self.changes_collection = self.chroma_client.get_or_create_collection(
            name="changes",
            metadata={"description": "Log of changes and decisions made by bots"}
        )

        # Initialize graph database
        graph_path = self.data_dir / "concept_graph.pkl"
        self.graph_db = GraphDB(graph_path=str(graph_path))

        print(f"Knowledge Base initialized:")
        print(f"  - ChromaDB: {self.data_dir}")
        print(f"  - Concepts: {self.concepts_collection.count()}")
        print(f"  - Changes: {self.changes_collection.count()}")
        print(f"  - Graph: {self.graph_db}")

    def seed_knowledge(self, force_reload: bool = False):
        """
        Seed the knowledge base with first principles from JSON files.

        Args:
            force_reload: If True, clear existing data and reload
        """
        if force_reload:
            print("Force reload: clearing existing knowledge...")
            self._clear_all()

        # Check if already seeded
        if self.concepts_collection.count() > 0 and not force_reload:
            print("Knowledge base already seeded. Use force_reload=True to reload.")
            return

        print("Seeding knowledge base from first principles...")

        # Load all JSON files in first_principles directory
        json_files = list(self.first_principles_dir.glob("*.json"))

        if not json_files:
            print(f"Warning: No JSON files found in {self.first_principles_dir}")
            return

        total_concepts = 0

        for json_file in json_files:
            print(f"Loading concepts from {json_file.name}...")
            concepts_loaded = self._load_concepts_from_file(json_file)
            total_concepts += concepts_loaded
            print(f"  Loaded {concepts_loaded} concepts")

        # Save graph after seeding
        self.graph_db.save_graph()

        print(f"\nSeeding complete!")
        print(f"  Total concepts: {total_concepts}")
        print(f"  Graph: {self.graph_db}")

    def _load_concepts_from_file(self, file_path: Path) -> int:
        """
        Load concepts from a JSON file and add them to the knowledge base.

        Args:
            file_path: Path to JSON file

        Returns:
            Number of concepts loaded
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            concepts = data.get('concepts', [])

            if not concepts:
                print(f"Warning: No concepts found in {file_path}")
                return 0

            # Prepare data for ChromaDB
            ids = []
            documents = []
            embeddings = []
            metadatas = []

            for concept in concepts:
                concept_id = concept.get('id')
                if not concept_id:
                    print(f"Warning: Concept missing 'id' field, skipping")
                    continue

                # Create document text for embedding
                doc_text = self._create_document_text(concept)

                # Generate embedding
                embedding = generate_embedding(doc_text)

                # Prepare metadata (ChromaDB requires simple types)
                metadata = {
                    'type': concept.get('type', 'unknown'),
                    'category': concept.get('category', 'unknown'),
                    'source_file': file_path.stem,
                }

                ids.append(concept_id)
                documents.append(doc_text)
                embeddings.append(embedding)
                metadatas.append(metadata)

                # Add to graph database
                self._add_concept_to_graph(concept)

            # Add to ChromaDB
            if ids:
                self.concepts_collection.add(
                    ids=ids,
                    documents=documents,
                    embeddings=embeddings,
                    metadatas=metadatas
                )

            return len(ids)

        except Exception as e:
            print(f"Error loading concepts from {file_path}: {e}")
            return 0

    def _create_document_text(self, concept: Dict[str, Any]) -> str:
        """
        Create a text document from a concept for embedding.

        Args:
            concept: Concept dictionary

        Returns:
            Text representation
        """
        parts = []

        # Add ID and type
        if 'id' in concept:
            parts.append(f"Concept: {concept['id']}")

        if 'type' in concept:
            parts.append(f"Type: {concept['type']}")

        if 'category' in concept:
            parts.append(f"Category: {concept['category']}")

        # Add description
        if 'description' in concept:
            parts.append(f"Description: {concept['description']}")

        # Add related concepts
        if 'related_to' in concept and concept['related_to']:
            parts.append(f"Related to: {', '.join(concept['related_to'])}")

        # Add required components
        if 'required_components' in concept and concept['required_components']:
            parts.append(f"Required components: {', '.join(concept['required_components'])}")

        return " | ".join(parts)

    def _add_concept_to_graph(self, concept: Dict[str, Any]):
        """
        Add a concept to the graph database.

        Args:
            concept: Concept dictionary
        """
        concept_id = concept.get('id')
        if not concept_id:
            return

        # Add node
        attributes = {
            'type': concept.get('type', 'unknown'),
            'category': concept.get('category', 'unknown'),
            'description': concept.get('description', ''),
            'required_components': concept.get('required_components', []),
        }

        self.graph_db.add_concept(concept_id, attributes)

        # Add relationships
        related_to = concept.get('related_to', [])
        for related_id in related_to:
            self.graph_db.add_relationship(concept_id, related_id, 'related_to')

        # Add component relationships
        required_components = concept.get('required_components', [])
        for component in required_components:
            self.graph_db.add_relationship(concept_id, component, 'requires_component')

    def query(self, query_text: str, n_results: int = 5,
             filter_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query the knowledge base for relevant concepts.

        Args:
            query_text: Query string
            n_results: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            List of relevant concepts with scores
        """
        # Generate query embedding
        query_embedding = generate_embedding(query_text)

        # Query ChromaDB
        results = self.concepts_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )

        # Format results
        formatted_results = []

        if results['ids'] and len(results['ids']) > 0:
            for i, concept_id in enumerate(results['ids'][0]):
                result = {
                    'concept_id': concept_id,
                    'document': results['documents'][0][i],
                    'distance': results['distances'][0][i],
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'graph_data': self.graph_db.get_concept(concept_id)
                }
                formatted_results.append(result)

        return formatted_results

    async def query_async(self, query_text: str, n_results: int = 5,
                         filter_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Async version of query method.

        Args:
            query_text: Query string
            n_results: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            List of relevant concepts with scores
        """
        # Run synchronous query in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.query,
            query_text,
            n_results,
            filter_metadata
        )

    def get_related_concepts(self, concept_id: str, max_depth: int = 1,
                            relationship_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get concepts related to the given concept using the graph.

        Args:
            concept_id: Concept ID
            max_depth: Maximum depth to traverse
            relationship_type: Filter by relationship type

        Returns:
            List of related concepts
        """
        return self.graph_db.get_related_concepts(
            concept_id,
            relationship_type=relationship_type,
            max_depth=max_depth
        )

    async def get_related_concepts_async(self, concept_id: str, max_depth: int = 1,
                                        relationship_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Async version of get_related_concepts.

        Args:
            concept_id: Concept ID
            max_depth: Maximum depth to traverse
            relationship_type: Filter by relationship type

        Returns:
            List of related concepts
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.get_related_concepts,
            concept_id,
            max_depth,
            relationship_type
        )

    def log_change(self, bot_name: str, action: str, details: Dict[str, Any],
                  related_concepts: Optional[List[str]] = None) -> str:
        """
        Log a change or decision made by a bot.

        Args:
            bot_name: Name of the bot making the change
            action: Action performed
            details: Dictionary with change details
            related_concepts: List of related concept IDs

        Returns:
            Change log ID
        """
        timestamp = datetime.now().isoformat()
        change_id = f"{bot_name}_{timestamp}_{action}".replace(":", "-").replace(" ", "_")

        # Create document text
        doc_parts = [
            f"Bot: {bot_name}",
            f"Action: {action}",
            f"Timestamp: {timestamp}",
            f"Details: {json.dumps(details)}"
        ]

        if related_concepts:
            doc_parts.append(f"Related concepts: {', '.join(related_concepts)}")

        doc_text = " | ".join(doc_parts)

        # Generate embedding
        embedding = generate_embedding(doc_text)

        # Add to changes collection
        self.changes_collection.add(
            ids=[change_id],
            documents=[doc_text],
            embeddings=[embedding],
            metadatas=[{
                'bot_name': bot_name,
                'action': action,
                'timestamp': timestamp
            }]
        )

        return change_id

    async def log_change_async(self, bot_name: str, action: str, details: Dict[str, Any],
                              related_concepts: Optional[List[str]] = None) -> str:
        """
        Async version of log_change.

        Args:
            bot_name: Name of the bot
            action: Action performed
            details: Change details
            related_concepts: Related concept IDs

        Returns:
            Change log ID
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.log_change,
            bot_name,
            action,
            details,
            related_concepts
        )

    def get_changes_by_bot(self, bot_name: str, n_results: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent changes by a specific bot.

        Args:
            bot_name: Bot name
            n_results: Number of results

        Returns:
            List of changes
        """
        try:
            results = self.changes_collection.get(
                where={"bot_name": bot_name},
                limit=n_results
            )

            formatted_results = []
            if results['ids']:
                for i, change_id in enumerate(results['ids']):
                    result = {
                        'change_id': change_id,
                        'document': results['documents'][i],
                        'metadata': results['metadatas'][i] if results['metadatas'] else {}
                    }
                    formatted_results.append(result)

            return formatted_results
        except Exception as e:
            print(f"Error getting changes by bot: {e}")
            return []

    def get_concept_by_id(self, concept_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a concept by its ID.

        Args:
            concept_id: Concept ID

        Returns:
            Concept data or None
        """
        # Get from graph
        graph_data = self.graph_db.get_concept(concept_id)

        # Get from ChromaDB
        try:
            results = self.concepts_collection.get(ids=[concept_id])

            if results['ids'] and len(results['ids']) > 0:
                return {
                    'concept_id': concept_id,
                    'document': results['documents'][0],
                    'metadata': results['metadatas'][0] if results['metadatas'] else {},
                    'graph_data': graph_data
                }
        except Exception as e:
            print(f"Error getting concept by ID: {e}")

        return None

    def get_all_concepts(self) -> List[Dict[str, Any]]:
        """
        Get all concepts from the knowledge base.

        Returns:
            List of all concepts
        """
        return self.graph_db.get_all_concepts()

    def get_concepts_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        Get all concepts in a category.

        Args:
            category: Category name

        Returns:
            List of concepts
        """
        return self.graph_db.get_concepts_by_category(category)

    def get_concepts_by_type(self, concept_type: str) -> List[Dict[str, Any]]:
        """
        Get all concepts of a specific type.

        Args:
            concept_type: Type name

        Returns:
            List of concepts
        """
        return self.graph_db.get_concepts_by_type(concept_type)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get knowledge base statistics.

        Returns:
            Statistics dictionary
        """
        return {
            'concepts_count': self.concepts_collection.count(),
            'changes_count': self.changes_collection.count(),
            'graph_stats': self.graph_db.get_graph_stats()
        }

    def _clear_all(self):
        """Clear all data from the knowledge base."""
        # Clear ChromaDB collections
        self.chroma_client.delete_collection("concepts")
        self.chroma_client.delete_collection("changes")

        # Recreate collections
        self.concepts_collection = self.chroma_client.get_or_create_collection(
            name="concepts",
            metadata={"description": "Game engine concepts and their embeddings"}
        )

        self.changes_collection = self.chroma_client.get_or_create_collection(
            name="changes",
            metadata={"description": "Log of changes and decisions made by bots"}
        )

        # Clear graph
        self.graph_db.clear()

    def save(self):
        """Save the knowledge base state to disk."""
        self.graph_db.save_graph()
        print("Knowledge base saved")

    def __repr__(self):
        stats = self.get_stats()
        return f"KnowledgeBase(concepts={stats['concepts_count']}, changes={stats['changes_count']}, graph={self.graph_db})"
