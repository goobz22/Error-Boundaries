"""
Audio management system for the Error Boundaries engine.
Handles sound effects and music playback using pygame.mixer.
"""

import pygame
from typing import Dict, Optional, List, Tuple
from pathlib import Path
import threading


class AudioManager:
    """
    Central audio management system.
    Handles sound effects, music playback, and volume control.
    """

    def __init__(self, frequency: int = 44100, size: int = -16, channels: int = 2,
                 buffer: int = 512, max_channels: int = 32):
        """
        Initialize audio manager.

        Args:
            frequency: Audio sample rate (Hz)
            size: Sample size in bits (-16 = signed 16-bit)
            channels: Number of audio channels (2 = stereo)
            buffer: Audio buffer size (lower = less latency, higher = less CPU)
            max_channels: Maximum number of simultaneous sounds
        """
        # Initialize pygame mixer
        try:
            pygame.mixer.init(frequency, size, channels, buffer)
            pygame.mixer.set_num_channels(max_channels)
            self.initialized = True
        except pygame.error as e:
            print(f"Failed to initialize audio: {e}")
            self.initialized = False
            return

        # Sound effect storage
        self._sounds: Dict[str, pygame.mixer.Sound] = {}
        self._sound_volumes: Dict[str, float] = {}

        # Music state
        self._current_music: Optional[str] = None
        self._music_volume = 1.0
        self._music_paused = False
        self._music_queue: List[str] = []

        # Volume controls
        self._master_volume = 1.0
        self._sfx_volume = 1.0

        # Channel groups for priority management
        self._reserved_channels = 4  # Reserved for high-priority sounds
        self._next_channel = self._reserved_channels

    def load_sound(self, name: str, path: str, volume: float = 1.0) -> bool:
        """
        Load a sound effect.

        Args:
            name: Sound identifier
            path: Path to sound file
            volume: Default volume (0.0 to 1.0)

        Returns:
            True if loaded successfully
        """
        if not self.initialized:
            return False

        try:
            sound = pygame.mixer.Sound(path)
            self._sounds[name] = sound
            self._sound_volumes[name] = volume
            return True
        except pygame.error as e:
            print(f"Failed to load sound '{name}' from '{path}': {e}")
            return False

    def unload_sound(self, name: str) -> None:
        """
        Unload a sound effect.

        Args:
            name: Sound identifier
        """
        if name in self._sounds:
            self._sounds[name].stop()
            del self._sounds[name]
            self._sound_volumes.pop(name, None)

    def play_sound(self, name: str, loops: int = 0, volume: Optional[float] = None,
                  fade_ms: int = 0, priority: int = 0) -> Optional[pygame.mixer.Channel]:
        """
        Play a sound effect.

        Args:
            name: Sound identifier
            loops: Number of additional times to loop (-1 = infinite)
            volume: Playback volume (None = use default)
            fade_ms: Fade in duration in milliseconds
            priority: Sound priority (higher = more important)

        Returns:
            Channel playing the sound, or None if failed
        """
        if not self.initialized or name not in self._sounds:
            return None

        sound = self._sounds[name]

        # Calculate final volume
        default_volume = self._sound_volumes.get(name, 1.0)
        final_volume = (volume if volume is not None else default_volume)
        final_volume *= self._sfx_volume * self._master_volume
        sound.set_volume(final_volume)

        # Find available channel
        channel = None
        if priority > 0:
            # High priority: use reserved channel
            channel = pygame.mixer.Channel(priority % self._reserved_channels)
        else:
            # Normal priority: find any free channel
            channel = pygame.mixer.find_channel(False)

        if channel is None:
            return None

        # Play sound
        if fade_ms > 0:
            channel.play(sound, loops, fade_ms=fade_ms)
        else:
            channel.play(sound, loops)

        return channel

    def stop_sound(self, name: str) -> None:
        """
        Stop all instances of a sound.

        Args:
            name: Sound identifier
        """
        if name in self._sounds:
            self._sounds[name].stop()

    def load_music(self, path: str) -> bool:
        """
        Load music file (streaming, doesn't load entire file into memory).

        Args:
            path: Path to music file

        Returns:
            True if loaded successfully
        """
        if not self.initialized:
            return False

        try:
            pygame.mixer.music.load(path)
            self._current_music = path
            return True
        except pygame.error as e:
            print(f"Failed to load music from '{path}': {e}")
            return False

    def play_music(self, path: Optional[str] = None, loops: int = -1,
                  fade_ms: int = 0, start_pos: float = 0.0) -> bool:
        """
        Play music.

        Args:
            path: Path to music file (None = play current)
            loops: Number of times to loop (-1 = infinite)
            fade_ms: Fade in duration in milliseconds
            start_pos: Starting position in seconds

        Returns:
            True if started successfully
        """
        if not self.initialized:
            return False

        # Load music if path provided
        if path is not None:
            if not self.load_music(path):
                return False

        # Set volume
        volume = self._music_volume * self._master_volume
        pygame.mixer.music.set_volume(volume)

        # Play
        try:
            if fade_ms > 0:
                pygame.mixer.music.play(loops, start=start_pos, fade_ms=fade_ms)
            else:
                pygame.mixer.music.play(loops, start=start_pos)
            self._music_paused = False
            return True
        except pygame.error as e:
            print(f"Failed to play music: {e}")
            return False

    def pause_music(self) -> None:
        """Pause music playback."""
        if self.initialized and not self._music_paused:
            pygame.mixer.music.pause()
            self._music_paused = True

    def unpause_music(self) -> None:
        """Resume music playback."""
        if self.initialized and self._music_paused:
            pygame.mixer.music.unpause()
            self._music_paused = False

    def stop_music(self, fade_ms: int = 0) -> None:
        """
        Stop music playback.

        Args:
            fade_ms: Fade out duration in milliseconds
        """
        if not self.initialized:
            return

        if fade_ms > 0:
            pygame.mixer.music.fadeout(fade_ms)
        else:
            pygame.mixer.music.stop()

        self._music_paused = False

    def is_music_playing(self) -> bool:
        """Check if music is currently playing."""
        if not self.initialized:
            return False
        return pygame.mixer.music.get_busy()

    def is_music_paused(self) -> bool:
        """Check if music is paused."""
        return self._music_paused

    def queue_music(self, path: str) -> bool:
        """
        Queue music to play after current track finishes.

        Args:
            path: Path to music file

        Returns:
            True if queued successfully
        """
        if not self.initialized:
            return False

        try:
            pygame.mixer.music.queue(path)
            self._music_queue.append(path)
            return True
        except pygame.error as e:
            print(f"Failed to queue music '{path}': {e}")
            return False

    def set_master_volume(self, volume: float) -> None:
        """
        Set master volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._master_volume = max(0.0, min(1.0, volume))
        self._update_volumes()

    def set_sfx_volume(self, volume: float) -> None:
        """
        Set sound effects volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._sfx_volume = max(0.0, min(1.0, volume))

    def set_music_volume(self, volume: float) -> None:
        """
        Set music volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._music_volume = max(0.0, min(1.0, volume))
        if self.initialized:
            final_volume = self._music_volume * self._master_volume
            pygame.mixer.music.set_volume(final_volume)

    def get_master_volume(self) -> float:
        """Get master volume."""
        return self._master_volume

    def get_sfx_volume(self) -> float:
        """Get sound effects volume."""
        return self._sfx_volume

    def get_music_volume(self) -> float:
        """Get music volume."""
        return self._music_volume

    def _update_volumes(self) -> None:
        """Update all volumes after master volume change."""
        # Update music volume
        if self.initialized:
            final_volume = self._music_volume * self._master_volume
            pygame.mixer.music.set_volume(final_volume)

    def stop_all(self) -> None:
        """Stop all sounds and music."""
        if not self.initialized:
            return

        pygame.mixer.stop()
        pygame.mixer.music.stop()
        self._music_paused = False

    def pause_all(self) -> None:
        """Pause all sounds and music."""
        if not self.initialized:
            return

        pygame.mixer.pause()
        self.pause_music()

    def unpause_all(self) -> None:
        """Resume all sounds and music."""
        if not self.initialized:
            return

        pygame.mixer.unpause()
        self.unpause_music()

    def get_sound_count(self) -> int:
        """Get number of loaded sounds."""
        return len(self._sounds)

    def get_active_channels(self) -> int:
        """Get number of currently playing sounds."""
        if not self.initialized:
            return 0
        return sum(1 for i in range(pygame.mixer.get_num_channels())
                  if pygame.mixer.Channel(i).get_busy())

    def clear_sounds(self) -> None:
        """Unload all sound effects."""
        for name in list(self._sounds.keys()):
            self.unload_sound(name)

    def shutdown(self) -> None:
        """Shutdown audio system."""
        if self.initialized:
            self.stop_all()
            self.clear_sounds()
            pygame.mixer.quit()
            self.initialized = False

    def get_music_position(self) -> float:
        """
        Get current music position in seconds.

        Returns:
            Position in seconds, or 0.0 if not playing
        """
        if not self.initialized:
            return 0.0
        try:
            # get_pos() returns milliseconds
            return pygame.mixer.music.get_pos() / 1000.0
        except pygame.error:
            return 0.0

    def set_music_position(self, position: float) -> None:
        """
        Set music playback position.

        Args:
            position: Position in seconds
        """
        if self.initialized:
            try:
                pygame.mixer.music.set_pos(position)
            except pygame.error:
                pass  # Not all formats support seeking

    def fade_out_all(self, fade_ms: int = 1000) -> None:
        """
        Fade out all sounds and music.

        Args:
            fade_ms: Fade duration in milliseconds
        """
        if not self.initialized:
            return

        pygame.mixer.fadeout(fade_ms)
        self.stop_music(fade_ms)
