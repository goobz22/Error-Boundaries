"""
Utility Storage System using ChromaDB

This module provides persistent storage for reusable utility code using ChromaDB.
Utilities are stored as documents with their code, metadata, and categorization.
"""

import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import chromadb

logger = logging.getLogger(__name__)


class UtilityStorage:
    """
    ChromaDB-based storage for utility code and metadata.

    Each utility is stored as a document with:
    - id: Unique utility identifier (e.g., "pathfinding_bfs", "geometry_line_of_sight")
    - metadata: Utility metadata (name, category, tags, parameters, returns, etc.)
    - code: Python source code for the utility
    """

    def __init__(self, persist_directory: str = "./data/utilities_db"):
        """
        Initialize the utility storage system.

        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB persistent client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        # Get or create the utilities collection
        self.collection = self.client.get_or_create_collection(
            name="utilities",
            metadata={"description": "Reusable utility code storage"}
        )

        logger.info(f"UtilityStorage initialized with {self.collection.count()} utilities")

    def save_utility(
        self,
        utility_id: str,
        code: str,
        name: str,
        category: str = "general",
        tags: Optional[List[str]] = None,
        description: str = "",
        parameters: str = "",
        returns: str = "",
        use_cases: str = "",
        version: str = "1.0.0",
        author: str = "AI"
    ) -> bool:
        """
        Save or update a utility in the database.

        Args:
            utility_id: Unique identifier for the utility
            code: Python source code for the utility
            name: Display name
            category: Category (e.g., "algorithms", "geometry", "grid", "math")
            tags: List of searchable tags
            description: Brief description
            parameters: Parameter description
            returns: Return value description
            use_cases: Example use cases
            version: Version string
            author: Author/creator

        Returns:
            True if successful, False otherwise
        """
        try:
            # Prepare metadata
            utility_metadata = {
                "utility_id": utility_id,
                "name": name,
                "category": category,
                "tags": ",".join(tags) if tags else "",  # ChromaDB doesn't support lists
                "description": description,
                "parameters": parameters,
                "returns": returns,
                "use_cases": use_cases,
                "version": version,
                "author": author,
                "type": "utility"
            }

            # Prepare document (the code is the main content)
            document = code

            # Check if utility already exists
            existing = self.collection.get(ids=[utility_id])

            if existing and existing['ids']:
                # Update existing utility
                self.collection.update(
                    ids=[utility_id],
                    documents=[document],
                    metadatas=[utility_metadata]
                )
                logger.info(f"Updated utility: {utility_id}")
            else:
                # Add new utility
                self.collection.add(
                    ids=[utility_id],
                    documents=[document],
                    metadatas=[utility_metadata]
                )
                logger.info(f"Added new utility: {utility_id}")

            return True

        except Exception as e:
            logger.error(f"Error saving utility {utility_id}: {e}", exc_info=True)
            return False

    def load_utility(self, utility_id: str) -> Optional[Dict[str, Any]]:
        """
        Load a utility from the database.

        Args:
            utility_id: Unique identifier for the utility

        Returns:
            Dictionary with 'code' and 'metadata' keys, or None if not found
        """
        try:
            result = self.collection.get(
                ids=[utility_id],
                include=["documents", "metadatas"]
            )

            if not result or not result['ids']:
                logger.warning(f"Utility not found: {utility_id}")
                return None

            # Extract data
            code = result['documents'][0]
            metadata = result['metadatas'][0]

            # Parse tags back to list
            if 'tags' in metadata and metadata['tags']:
                metadata['tags'] = metadata['tags'].split(',')
            else:
                metadata['tags'] = []

            return {
                'code': code,
                'metadata': metadata
            }

        except Exception as e:
            logger.error(f"Error loading utility {utility_id}: {e}", exc_info=True)
            return None

    def delete_utility(self, utility_id: str) -> bool:
        """
        Delete a utility from the database.

        Args:
            utility_id: Unique identifier for the utility

        Returns:
            True if successful, False otherwise
        """
        try:
            self.collection.delete(ids=[utility_id])
            logger.info(f"Deleted utility: {utility_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting utility {utility_id}: {e}", exc_info=True)
            return False

    def list_utilities(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all available utilities, optionally filtered by category.

        Args:
            category: Optional category filter

        Returns:
            List of dictionaries with utility metadata
        """
        try:
            if category:
                # Filter by category
                result = self.collection.get(
                    where={"category": category},
                    include=["metadatas"]
                )
            else:
                # Get all utilities
                result = self.collection.get(include=["metadatas"])

            utilities = []
            for utility_id, metadata in zip(result['ids'], result['metadatas']):
                # Parse tags
                if 'tags' in metadata and metadata['tags']:
                    metadata['tags'] = metadata['tags'].split(',')
                else:
                    metadata['tags'] = []

                # Clean metadata (remove internal fields)
                clean_metadata = {
                    k: v for k, v in metadata.items()
                    if k not in ['type']
                }
                utilities.append({
                    'id': utility_id,
                    **clean_metadata
                })

            return utilities

        except Exception as e:
            logger.error(f"Error listing utilities: {e}", exc_info=True)
            return []

    def search_utilities(
        self,
        query: str,
        category: Optional[str] = None,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for utilities using semantic search.

        Args:
            query: Search query (e.g., "pathfinding for grid games")
            category: Optional category filter
            n_results: Number of results to return

        Returns:
            List of matching utilities with relevance scores
        """
        try:
            where_filter = {"category": category} if category else None

            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, self.collection.count()),
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )

            utilities = []
            for utility_id, code, metadata, distance in zip(
                results['ids'][0],
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            ):
                # Parse tags
                if 'tags' in metadata and metadata['tags']:
                    metadata['tags'] = metadata['tags'].split(',')
                else:
                    metadata['tags'] = []

                utilities.append({
                    'id': utility_id,
                    'metadata': metadata,
                    'relevance_score': 1.0 - distance,  # Convert distance to similarity
                })

            return utilities

        except Exception as e:
            logger.error(f"Error searching utilities: {e}", exc_info=True)
            return []

    def get_utility_count(self, category: Optional[str] = None) -> int:
        """
        Get the total number of stored utilities.

        Args:
            category: Optional category filter

        Returns:
            Count of utilities
        """
        if category:
            result = self.collection.get(
                where={"category": category},
                include=[]
            )
            return len(result['ids'])
        return self.collection.count()

    def get_categories(self) -> List[str]:
        """
        Get all unique categories.

        Returns:
            List of category names
        """
        try:
            result = self.collection.get(include=["metadatas"])
            categories = set()
            for metadata in result['metadatas']:
                if 'category' in metadata:
                    categories.add(metadata['category'])
            return sorted(list(categories))

        except Exception as e:
            logger.error(f"Error getting categories: {e}", exc_info=True)
            return []

    def export_utility(self, utility_id: str, output_path: str) -> bool:
        """
        Export a utility to a Python file.

        Args:
            utility_id: Utility to export
            output_path: Path to write the Python file

        Returns:
            True if successful, False otherwise
        """
        try:
            utility_data = self.load_utility(utility_id)
            if not utility_data:
                return False

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(utility_data['code'])

            logger.info(f"Exported utility {utility_id} to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error exporting utility {utility_id}: {e}", exc_info=True)
            return False

    def import_utility(
        self,
        utility_id: str,
        file_path: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Import a utility from a Python file.

        Args:
            utility_id: ID to assign to the utility
            file_path: Path to the Python file
            metadata: Utility metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            return self.save_utility(utility_id, code, **metadata)

        except Exception as e:
            logger.error(f"Error importing utility from {file_path}: {e}", exc_info=True)
            return False
