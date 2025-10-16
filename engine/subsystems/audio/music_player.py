"""
Music player with playlist support for the Error Boundaries engine.
"""

from typing import List, Optional, Dict, Callable
from pathlib import Path
import random
from enum import Enum, auto


class PlayMode(Enum):
    """Music playback modes."""
    SEQUENTIAL = auto()  # Play in order
    LOOP_ONE = auto()    # Loop current track
    LOOP_ALL = auto()    # Loop entire playlist
    SHUFFLE = auto()     # Random order


class MusicTrack:
    """Represents a music track."""

    def __init__(self, name: str, path: str, duration: float = 0.0,
                 metadata: Optional[Dict] = None):
        """
        Initialize music track.

        Args:
            name: Track name
            path: Path to music file
            duration: Track duration in seconds
            metadata: Optional metadata (artist, album, etc.)
        """
        self.name = name
        self.path = path
        self.duration = duration
        self.metadata = metadata or {}


class MusicPlayer:
    """
    Advanced music player with playlist support.
    Manages music playback, playlists, and transitions.
    """

    def __init__(self, audio_manager):
        """
        Initialize music player.

        Args:
            audio_manager: AudioManager instance
        """
        self.audio_manager = audio_manager

        # Playlist management
        self.tracks: List[MusicTrack] = []
        self.current_index: int = -1
        self.play_mode = PlayMode.SEQUENTIAL

        # Shuffle state
        self._shuffle_order: List[int] = []
        self._shuffle_position: int = 0

        # Crossfade support
        self.crossfade_duration: int = 0  # milliseconds

        # Callbacks
        self._on_track_start: Optional[Callable[[MusicTrack], None]] = None
        self._on_track_end: Optional[Callable[[MusicTrack], None]] = None
        self._on_playlist_end: Optional[Callable] = None

        # State
        self._is_playing = False

    def add_track(self, track: MusicTrack) -> None:
        """Add track to playlist."""
        self.tracks.append(track)
        self._update_shuffle_order()

    def add_tracks(self, tracks: List[MusicTrack]) -> None:
        """Add multiple tracks to playlist."""
        self.tracks.extend(tracks)
        self._update_shuffle_order()

    def remove_track(self, index: int) -> None:
        """Remove track from playlist."""
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)
            self._update_shuffle_order()

            # Adjust current index if needed
            if index < self.current_index:
                self.current_index -= 1
            elif index == self.current_index:
                self.current_index = -1

    def clear_playlist(self) -> None:
        """Clear all tracks from playlist."""
        self.tracks.clear()
        self.current_index = -1
        self._shuffle_order.clear()
        self._shuffle_position = 0

    def play(self, index: Optional[int] = None) -> bool:
        """
        Start playing music.

        Args:
            index: Track index to play (None = continue current/start from beginning)

        Returns:
            True if started successfully
        """
        if not self.tracks:
            return False

        # Determine which track to play
        if index is not None:
            self.current_index = index
        elif self.current_index < 0:
            self.current_index = 0

        if not (0 <= self.current_index < len(self.tracks)):
            return False

        # Get track
        track = self._get_current_track()
        if track is None:
            return False

        # Play track
        fade_ms = self.crossfade_duration if self._is_playing else 0
        success = self.audio_manager.play_music(
            track.path,
            loops=0 if self.play_mode != PlayMode.LOOP_ONE else -1,
            fade_ms=fade_ms
        )

        if success:
            self._is_playing = True
            if self._on_track_start:
                self._on_track_start(track)

        return success

    def pause(self) -> None:
        """Pause playback."""
        self.audio_manager.pause_music()
        self._is_playing = False

    def unpause(self) -> None:
        """Resume playback."""
        self.audio_manager.unpause_music()
        self._is_playing = True

    def stop(self) -> None:
        """Stop playback."""
        self.audio_manager.stop_music(self.crossfade_duration)
        self._is_playing = False

    def next_track(self) -> bool:
        """
        Skip to next track.

        Returns:
            True if next track started
        """
        next_index = self._get_next_index()
        if next_index >= 0:
            return self.play(next_index)
        return False

    def previous_track(self) -> bool:
        """
        Go to previous track.

        Returns:
            True if previous track started
        """
        prev_index = self._get_previous_index()
        if prev_index >= 0:
            return self.play(prev_index)
        return False

    def update(self) -> None:
        """Update player state. Call once per frame."""
        if not self._is_playing:
            return

        # Check if current track finished
        if not self.audio_manager.is_music_playing():
            current_track = self._get_current_track()

            if current_track and self._on_track_end:
                self._on_track_end(current_track)

            # Auto-advance to next track
            if self.play_mode == PlayMode.LOOP_ONE:
                # Loop current track (already handled by loops=-1)
                pass
            else:
                next_index = self._get_next_index()
                if next_index >= 0:
                    self.play(next_index)
                else:
                    # Playlist ended
                    self._is_playing = False
                    if self._on_playlist_end:
                        self._on_playlist_end()

    def set_play_mode(self, mode: PlayMode) -> None:
        """Set playback mode."""
        self.play_mode = mode
        if mode == PlayMode.SHUFFLE:
            self._update_shuffle_order()

    def set_crossfade_duration(self, duration_ms: int) -> None:
        """Set crossfade duration in milliseconds."""
        self.crossfade_duration = max(0, duration_ms)

    def is_playing(self) -> bool:
        """Check if music is playing."""
        return self._is_playing

    def get_current_track(self) -> Optional[MusicTrack]:
        """Get currently playing track."""
        return self._get_current_track()

    def get_track_count(self) -> int:
        """Get number of tracks in playlist."""
        return len(self.tracks)

    def get_current_index(self) -> int:
        """Get current track index."""
        return self.current_index

    # Callbacks
    def on_track_start(self, callback: Callable[[MusicTrack], None]) -> None:
        """Set callback for when track starts."""
        self._on_track_start = callback

    def on_track_end(self, callback: Callable[[MusicTrack], None]) -> None:
        """Set callback for when track ends."""
        self._on_track_end = callback

    def on_playlist_end(self, callback: Callable) -> None:
        """Set callback for when playlist ends."""
        self._on_playlist_end = callback

    # Private methods
    def _get_current_track(self) -> Optional[MusicTrack]:
        """Get current track object."""
        if 0 <= self.current_index < len(self.tracks):
            return self.tracks[self.current_index]
        return None

    def _get_next_index(self) -> int:
        """Get next track index based on play mode."""
        if not self.tracks:
            return -1

        if self.play_mode == PlayMode.LOOP_ONE:
            return self.current_index

        elif self.play_mode == PlayMode.SEQUENTIAL:
            next_idx = self.current_index + 1
            return next_idx if next_idx < len(self.tracks) else -1

        elif self.play_mode == PlayMode.LOOP_ALL:
            return (self.current_index + 1) % len(self.tracks)

        elif self.play_mode == PlayMode.SHUFFLE:
            self._shuffle_position += 1
            if self._shuffle_position >= len(self._shuffle_order):
                # Reshuffle and loop
                self._update_shuffle_order()
                self._shuffle_position = 0
            return self._shuffle_order[self._shuffle_position]

        return -1

    def _get_previous_index(self) -> int:
        """Get previous track index."""
        if not self.tracks:
            return -1

        if self.play_mode == PlayMode.SHUFFLE:
            self._shuffle_position -= 1
            if self._shuffle_position < 0:
                self._shuffle_position = len(self._shuffle_order) - 1
            return self._shuffle_order[self._shuffle_position]
        else:
            prev_idx = self.current_index - 1
            if prev_idx < 0:
                if self.play_mode == PlayMode.LOOP_ALL:
                    return len(self.tracks) - 1
                else:
                    return -1
            return prev_idx

    def _update_shuffle_order(self) -> None:
        """Update shuffle order."""
        if not self.tracks:
            self._shuffle_order = []
            return

        # Create shuffled index list
        self._shuffle_order = list(range(len(self.tracks)))
        random.shuffle(self._shuffle_order)
        self._shuffle_position = 0

        # Ensure current track is first if playing
        if self.current_index >= 0 and self.current_index in self._shuffle_order:
            idx = self._shuffle_order.index(self.current_index)
            self._shuffle_order[0], self._shuffle_order[idx] = \
                self._shuffle_order[idx], self._shuffle_order[0]


def load_playlist_from_directory(directory: str, audio_manager) -> MusicPlayer:
    """
    Create music player with all tracks from directory.

    Args:
        directory: Path to directory containing music files
        audio_manager: AudioManager instance

    Returns:
        MusicPlayer with loaded tracks
    """
    player = MusicPlayer(audio_manager)
    path = Path(directory)

    # Supported formats
    extensions = {'.mp3', '.ogg', '.wav', '.flac', '.mid', '.midi'}

    if path.is_dir():
        for file_path in sorted(path.iterdir()):
            if file_path.suffix.lower() in extensions:
                track = MusicTrack(
                    name=file_path.stem,
                    path=str(file_path)
                )
                player.add_track(track)

    return player
