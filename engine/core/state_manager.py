"""
State Manager for Error Boundaries Game Engine.

This module provides complete game state management with:
- Save/load to SQLite database
- State versioning for rollback
- Snapshot system for undo/redo
- Serialization with compression
- Metadata tracking
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
import sqlite3
import json
import zlib
from pathlib import Path
from enum import Enum


class StateVersion:
    """Represents a version of the game state."""

    def __init__(
        self,
        version_id: int,
        timestamp: datetime,
        state_data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Initialize a state version.

        Args:
            version_id: Unique version identifier.
            timestamp: When this version was created.
            state_data: The actual state data.
            metadata: Optional metadata about this version.
        """
        self.version_id = version_id
        self.timestamp = timestamp
        self.state_data = state_data
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            'version_id': self.version_id,
            'timestamp': self.timestamp.isoformat(),
            'state_data': self.state_data,
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> StateVersion:
        """Deserialize from dictionary."""
        return cls(
            version_id=data['version_id'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            state_data=data['state_data'],
            metadata=data.get('metadata', {})
        )


@dataclass
class SaveMetadata:
    """Metadata about a save file."""
    save_id: str
    save_name: str
    created_at: datetime
    updated_at: datetime
    play_time: float = 0.0
    level_name: str = ""
    player_level: int = 1
    checkpoint: str = ""
    custom_data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            'save_id': self.save_id,
            'save_name': self.save_name,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'play_time': self.play_time,
            'level_name': self.level_name,
            'player_level': self.player_level,
            'checkpoint': self.checkpoint,
            'custom_data': self.custom_data
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SaveMetadata:
        """Deserialize from dictionary."""
        return cls(
            save_id=data['save_id'],
            save_name=data['save_name'],
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at']),
            play_time=data.get('play_time', 0.0),
            level_name=data.get('level_name', ''),
            player_level=data.get('player_level', 1),
            checkpoint=data.get('checkpoint', ''),
            custom_data=data.get('custom_data', {})
        )


class StateManager:
    """
    Manages game state with save/load, versioning, and rollback capabilities.

    Features:
    - SQLite-based persistent storage
    - Compression for efficient storage
    - Version history with rollback
    - Snapshot system for quick save/restore
    - Metadata tracking
    """

    def __init__(self, database_path: str = "game_state.db", max_versions: int = 50) -> None:
        """
        Initialize the state manager.

        Args:
            database_path: Path to the SQLite database file.
            max_versions: Maximum number of versions to keep per save.
        """
        self.database_path = database_path
        self.max_versions = max_versions
        self.current_state: Dict[str, Any] = {}
        self.snapshots: List[Dict[str, Any]] = []
        self.max_snapshots: int = 10
        self._init_database()

    def _init_database(self) -> None:
        """Initialize the SQLite database schema."""
        with sqlite3.connect(self.database_path) as conn:
            cursor = conn.cursor()

            # Create saves table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS saves (
                    save_id TEXT PRIMARY KEY,
                    save_name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    play_time REAL DEFAULT 0,
                    level_name TEXT DEFAULT '',
                    player_level INTEGER DEFAULT 1,
                    checkpoint TEXT DEFAULT '',
                    custom_data TEXT DEFAULT '{}'
                )
            """)

            # Create state_versions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS state_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    save_id TEXT NOT NULL,
                    version_id INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    state_data BLOB NOT NULL,
                    metadata TEXT DEFAULT '{}',
                    FOREIGN KEY (save_id) REFERENCES saves(save_id) ON DELETE CASCADE,
                    UNIQUE(save_id, version_id)
                )
            """)

            # Create index for faster queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_save_versions
                ON state_versions(save_id, version_id DESC)
            """)

            conn.commit()

    def save_state(
        self,
        save_id: str,
        state_data: Dict[str, Any],
        metadata: Optional[SaveMetadata] = None,
        create_version: bool = True
    ) -> bool:
        """
        Save the current game state.

        Args:
            save_id: Unique identifier for this save.
            state_data: Game state to save.
            metadata: Optional save metadata.
            create_version: If True, creates a new version in history.

        Returns:
            True if save was successful.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()

                # Check if save exists
                cursor.execute("SELECT save_id FROM saves WHERE save_id = ?", (save_id,))
                exists = cursor.fetchone() is not None

                now = datetime.now()

                if metadata is None:
                    if exists:
                        # Load existing metadata
                        metadata = self._load_metadata(save_id)
                        metadata.updated_at = now
                    else:
                        # Create new metadata
                        metadata = SaveMetadata(
                            save_id=save_id,
                            save_name=f"Save {save_id}",
                            created_at=now,
                            updated_at=now
                        )
                else:
                    metadata.updated_at = now

                # Insert or update save metadata
                if exists:
                    cursor.execute("""
                        UPDATE saves SET
                            save_name = ?,
                            updated_at = ?,
                            play_time = ?,
                            level_name = ?,
                            player_level = ?,
                            checkpoint = ?,
                            custom_data = ?
                        WHERE save_id = ?
                    """, (
                        metadata.save_name,
                        metadata.updated_at.isoformat(),
                        metadata.play_time,
                        metadata.level_name,
                        metadata.player_level,
                        metadata.checkpoint,
                        json.dumps(metadata.custom_data),
                        save_id
                    ))
                else:
                    cursor.execute("""
                        INSERT INTO saves (
                            save_id, save_name, created_at, updated_at,
                            play_time, level_name, player_level, checkpoint, custom_data
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        save_id,
                        metadata.save_name,
                        metadata.created_at.isoformat(),
                        metadata.updated_at.isoformat(),
                        metadata.play_time,
                        metadata.level_name,
                        metadata.player_level,
                        metadata.checkpoint,
                        json.dumps(metadata.custom_data)
                    ))

                # Create version if requested
                if create_version:
                    # Get next version ID
                    cursor.execute("""
                        SELECT COALESCE(MAX(version_id), 0) + 1
                        FROM state_versions
                        WHERE save_id = ?
                    """, (save_id,))
                    version_id = cursor.fetchone()[0]

                    # Compress state data
                    state_json = json.dumps(state_data)
                    compressed_data = zlib.compress(state_json.encode('utf-8'))

                    # Insert version
                    cursor.execute("""
                        INSERT INTO state_versions (
                            save_id, version_id, timestamp, state_data, metadata
                        ) VALUES (?, ?, ?, ?, ?)
                    """, (
                        save_id,
                        version_id,
                        now.isoformat(),
                        compressed_data,
                        json.dumps({})
                    ))

                    # Clean up old versions
                    self._cleanup_old_versions(cursor, save_id)

                conn.commit()
                self.current_state = state_data.copy()
                return True

        except Exception as e:
            print(f"Error saving state: {e}")
            return False

    def load_state(
        self,
        save_id: str,
        version_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Load a game state.

        Args:
            save_id: Save identifier.
            version_id: Optional specific version. If None, loads latest.

        Returns:
            State data or None if not found.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()

                if version_id is None:
                    # Load latest version
                    cursor.execute("""
                        SELECT state_data
                        FROM state_versions
                        WHERE save_id = ?
                        ORDER BY version_id DESC
                        LIMIT 1
                    """, (save_id,))
                else:
                    # Load specific version
                    cursor.execute("""
                        SELECT state_data
                        FROM state_versions
                        WHERE save_id = ? AND version_id = ?
                    """, (save_id, version_id))

                row = cursor.fetchone()
                if row is None:
                    return None

                # Decompress and parse state data
                compressed_data = row[0]
                state_json = zlib.decompress(compressed_data).decode('utf-8')
                state_data = json.loads(state_json)

                self.current_state = state_data.copy()
                return state_data

        except Exception as e:
            print(f"Error loading state: {e}")
            return None

    def delete_save(self, save_id: str) -> bool:
        """
        Delete a save and all its versions.

        Args:
            save_id: Save identifier.

        Returns:
            True if deletion was successful.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM saves WHERE save_id = ?", (save_id,))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error deleting save: {e}")
            return False

    def list_saves(self) -> List[SaveMetadata]:
        """
        Get a list of all saves.

        Returns:
            List of save metadata.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT save_id, save_name, created_at, updated_at,
                           play_time, level_name, player_level, checkpoint, custom_data
                    FROM saves
                    ORDER BY updated_at DESC
                """)

                saves = []
                for row in cursor.fetchall():
                    metadata = SaveMetadata(
                        save_id=row[0],
                        save_name=row[1],
                        created_at=datetime.fromisoformat(row[2]),
                        updated_at=datetime.fromisoformat(row[3]),
                        play_time=row[4],
                        level_name=row[5],
                        player_level=row[6],
                        checkpoint=row[7],
                        custom_data=json.loads(row[8]) if row[8] else {}
                    )
                    saves.append(metadata)

                return saves

        except Exception as e:
            print(f"Error listing saves: {e}")
            return []

    def _load_metadata(self, save_id: str) -> Optional[SaveMetadata]:
        """Load metadata for a save."""
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT save_id, save_name, created_at, updated_at,
                           play_time, level_name, player_level, checkpoint, custom_data
                    FROM saves
                    WHERE save_id = ?
                """, (save_id,))

                row = cursor.fetchone()
                if row is None:
                    return None

                return SaveMetadata(
                    save_id=row[0],
                    save_name=row[1],
                    created_at=datetime.fromisoformat(row[2]),
                    updated_at=datetime.fromisoformat(row[3]),
                    play_time=row[4],
                    level_name=row[5],
                    player_level=row[6],
                    checkpoint=row[7],
                    custom_data=json.loads(row[8]) if row[8] else {}
                )

        except Exception as e:
            print(f"Error loading metadata: {e}")
            return None

    def get_version_history(self, save_id: str) -> List[StateVersion]:
        """
        Get version history for a save.

        Args:
            save_id: Save identifier.

        Returns:
            List of state versions.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT version_id, timestamp, state_data, metadata
                    FROM state_versions
                    WHERE save_id = ?
                    ORDER BY version_id DESC
                """, (save_id,))

                versions = []
                for row in cursor.fetchall():
                    # Decompress state data
                    compressed_data = row[2]
                    state_json = zlib.decompress(compressed_data).decode('utf-8')
                    state_data = json.loads(state_json)

                    version = StateVersion(
                        version_id=row[0],
                        timestamp=datetime.fromisoformat(row[1]),
                        state_data=state_data,
                        metadata=json.loads(row[3]) if row[3] else {}
                    )
                    versions.append(version)

                return versions

        except Exception as e:
            print(f"Error getting version history: {e}")
            return []

    def rollback(self, save_id: str, version_id: int) -> Optional[Dict[str, Any]]:
        """
        Rollback to a specific version.

        Args:
            save_id: Save identifier.
            version_id: Version to rollback to.

        Returns:
            State data or None if rollback failed.
        """
        state_data = self.load_state(save_id, version_id)
        if state_data is not None:
            # Create a new version with the rolled-back state
            self.save_state(save_id, state_data, create_version=True)
        return state_data

    def _cleanup_old_versions(self, cursor: sqlite3.Cursor, save_id: str) -> None:
        """
        Remove old versions exceeding max_versions limit.

        Args:
            cursor: Database cursor.
            save_id: Save identifier.
        """
        cursor.execute("""
            DELETE FROM state_versions
            WHERE save_id = ? AND version_id NOT IN (
                SELECT version_id
                FROM state_versions
                WHERE save_id = ?
                ORDER BY version_id DESC
                LIMIT ?
            )
        """, (save_id, save_id, self.max_versions))

    def create_snapshot(self) -> int:
        """
        Create a snapshot of the current state for quick restore.

        Returns:
            Snapshot index.
        """
        snapshot = self.current_state.copy()
        self.snapshots.append(snapshot)

        # Limit number of snapshots
        if len(self.snapshots) > self.max_snapshots:
            self.snapshots.pop(0)

        return len(self.snapshots) - 1

    def restore_snapshot(self, snapshot_index: int = -1) -> Optional[Dict[str, Any]]:
        """
        Restore from a snapshot.

        Args:
            snapshot_index: Index of snapshot to restore. -1 for most recent.

        Returns:
            Restored state or None if snapshot doesn't exist.
        """
        if not self.snapshots:
            return None

        try:
            snapshot = self.snapshots[snapshot_index]
            self.current_state = snapshot.copy()
            return self.current_state
        except IndexError:
            return None

    def clear_snapshots(self) -> None:
        """Clear all snapshots."""
        self.snapshots.clear()

    def get_current_state(self) -> Dict[str, Any]:
        """
        Get the current state.

        Returns:
            Current state data.
        """
        return self.current_state.copy()

    def set_current_state(self, state_data: Dict[str, Any]) -> None:
        """
        Set the current state.

        Args:
            state_data: State data to set.
        """
        self.current_state = state_data.copy()

    def export_save(self, save_id: str, export_path: str) -> bool:
        """
        Export a save to a JSON file.

        Args:
            save_id: Save identifier.
            export_path: Path to export file.

        Returns:
            True if export was successful.
        """
        try:
            metadata = self._load_metadata(save_id)
            state_data = self.load_state(save_id)

            if metadata is None or state_data is None:
                return False

            export_data = {
                'metadata': metadata.to_dict(),
                'state': state_data,
                'exported_at': datetime.now().isoformat()
            }

            with open(export_path, 'w') as f:
                json.dump(export_data, f, indent=2)

            return True

        except Exception as e:
            print(f"Error exporting save: {e}")
            return False

    def import_save(self, import_path: str, new_save_id: Optional[str] = None) -> Optional[str]:
        """
        Import a save from a JSON file.

        Args:
            import_path: Path to import file.
            new_save_id: Optional new save ID. If None, uses original.

        Returns:
            Save ID of imported save or None if import failed.
        """
        try:
            with open(import_path, 'r') as f:
                import_data = json.load(f)

            metadata = SaveMetadata.from_dict(import_data['metadata'])
            state_data = import_data['state']

            if new_save_id is not None:
                metadata.save_id = new_save_id

            # Reset timestamps
            now = datetime.now()
            metadata.created_at = now
            metadata.updated_at = now

            self.save_state(metadata.save_id, state_data, metadata)
            return metadata.save_id

        except Exception as e:
            print(f"Error importing save: {e}")
            return None

    def get_database_size(self) -> int:
        """
        Get the size of the database file in bytes.

        Returns:
            Database size in bytes.
        """
        try:
            path = Path(self.database_path)
            return path.stat().st_size if path.exists() else 0
        except Exception:
            return 0

    def vacuum_database(self) -> bool:
        """
        Optimize the database by reclaiming unused space.

        Returns:
            True if vacuum was successful.
        """
        try:
            with sqlite3.connect(self.database_path) as conn:
                conn.execute("VACUUM")
            return True
        except Exception as e:
            print(f"Error vacuuming database: {e}")
            return False
