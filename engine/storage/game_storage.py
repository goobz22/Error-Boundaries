"""
Game Storage System using ChromaDB

This module provides persistent storage for game code and metadata using ChromaDB.
Games are stored as documents with their code, metadata, and assets embedded.
"""

import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class GameStorage:
    """
    ChromaDB-based storage for game code and metadata.

    Each game is stored as a document with:
    - id: Unique game identifier (e.g., "pacman", "snake", "tetris")
    - metadata: Game metadata (name, description, version, etc.)
    - code: Python source code for the game
    - assets: JSON-serialized asset data (sprites, sounds, etc.)
    """

    def __init__(self, persist_directory: str = "./data/games_db"):
        """
        Initialize the game storage system.

        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB persistent client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        # Get or create the games collection
        self.collection = self.client.get_or_create_collection(
            name="games",
            metadata={"description": "Game code and metadata storage"}
        )

        logger.info(f"GameStorage initialized with {self.collection.count()} games")

    def save_game(
        self,
        game_id: str,
        code: str,
        metadata: Optional[Dict[str, Any]] = None,
        assets: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Save or update a game in the database.

        Args:
            game_id: Unique identifier for the game
            code: Python source code for the game
            metadata: Game metadata (name, description, version, etc.)
            assets: Asset data (sprites, sounds, etc.)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Prepare metadata
            game_metadata = metadata or {}
            game_metadata.update({
                "game_id": game_id,
                "type": "game",
            })

            # Prepare document (the code is the main content)
            document = code

            # Store assets as JSON in metadata
            if assets:
                game_metadata["assets"] = json.dumps(assets)

            # Check if game already exists
            existing = self.collection.get(ids=[game_id])

            if existing and existing['ids']:
                # Update existing game
                self.collection.update(
                    ids=[game_id],
                    documents=[document],
                    metadatas=[game_metadata]
                )
                logger.info(f"Updated game: {game_id}")
            else:
                # Add new game
                self.collection.add(
                    ids=[game_id],
                    documents=[document],
                    metadatas=[game_metadata]
                )
                logger.info(f"Added new game: {game_id}")

            return True

        except Exception as e:
            logger.error(f"Error saving game {game_id}: {e}", exc_info=True)
            return False

    def load_game(self, game_id: str) -> Optional[Dict[str, Any]]:
        """
        Load a game from the database.

        Args:
            game_id: Unique identifier for the game

        Returns:
            Dictionary with 'code', 'metadata', and 'assets' keys, or None if not found
        """
        try:
            result = self.collection.get(
                ids=[game_id],
                include=["documents", "metadatas"]
            )

            if not result or not result['ids']:
                logger.warning(f"Game not found: {game_id}")
                return None

            # Extract data
            code = result['documents'][0]
            metadata = result['metadatas'][0]

            # Parse assets from metadata
            assets = None
            if 'assets' in metadata:
                try:
                    assets = json.loads(metadata['assets'])
                    # Remove assets from metadata dict to keep it clean
                    metadata = {k: v for k, v in metadata.items() if k != 'assets'}
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse assets for game {game_id}")

            return {
                'code': code,
                'metadata': metadata,
                'assets': assets
            }

        except Exception as e:
            logger.error(f"Error loading game {game_id}: {e}", exc_info=True)
            return None

    def delete_game(self, game_id: str) -> bool:
        """
        Delete a game from the database.

        Args:
            game_id: Unique identifier for the game

        Returns:
            True if successful, False otherwise
        """
        try:
            self.collection.delete(ids=[game_id])
            logger.info(f"Deleted game: {game_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting game {game_id}: {e}", exc_info=True)
            return False

    def list_games(self) -> List[Dict[str, Any]]:
        """
        List all available games.

        Returns:
            List of dictionaries with game metadata
        """
        try:
            result = self.collection.get(include=["metadatas"])

            games = []
            for game_id, metadata in zip(result['ids'], result['metadatas']):
                # Clean metadata (remove internal fields)
                clean_metadata = {
                    k: v for k, v in metadata.items()
                    if k not in ['assets', 'type']
                }
                games.append({
                    'id': game_id,
                    **clean_metadata
                })

            return games

        except Exception as e:
            logger.error(f"Error listing games: {e}", exc_info=True)
            return []

    def search_games(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for games using semantic search.

        Args:
            query: Search query
            n_results: Number of results to return

        Returns:
            List of matching games with scores
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, self.collection.count()),
                include=["documents", "metadatas", "distances"]
            )

            games = []
            for game_id, code, metadata, distance in zip(
                results['ids'][0],
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            ):
                games.append({
                    'id': game_id,
                    'metadata': metadata,
                    'relevance_score': 1.0 - distance,  # Convert distance to similarity
                })

            return games

        except Exception as e:
            logger.error(f"Error searching games: {e}", exc_info=True)
            return []

    def get_game_count(self) -> int:
        """Get the total number of stored games."""
        return self.collection.count()

    def export_game(self, game_id: str, output_path: str) -> bool:
        """
        Export a game to a Python file.

        Args:
            game_id: Game to export
            output_path: Path to write the Python file

        Returns:
            True if successful, False otherwise
        """
        try:
            game_data = self.load_game(game_id)
            if not game_data:
                return False

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(game_data['code'])

            logger.info(f"Exported game {game_id} to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error exporting game {game_id}: {e}", exc_info=True)
            return False

    def import_game(
        self,
        game_id: str,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Import a game from a Python file.

        Args:
            game_id: ID to assign to the game
            file_path: Path to the Python file
            metadata: Optional metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            return self.save_game(game_id, code, metadata)

        except Exception as e:
            logger.error(f"Error importing game from {file_path}: {e}", exc_info=True)
            return False
