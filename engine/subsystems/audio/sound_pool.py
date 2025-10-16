"""
Sound effect pooling for efficient audio management.
Reuses sound instances to avoid loading same sounds multiple times.
"""

from typing import Dict, Optional, List, Set
import pygame
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class SoundInstance:
    """Represents a playing sound instance."""
    sound_name: str
    channel: pygame.mixer.Channel
    volume: float
    loops: int
    priority: int


class SoundPool:
    """
    Manages sound effect pooling and playback.
    Provides efficient sound management with instance limits and priorities.
    """

    def __init__(self, audio_manager, max_instances_per_sound: int = 4):
        """
        Initialize sound pool.

        Args:
            audio_manager: AudioManager instance
            max_instances_per_sound: Maximum simultaneous instances of same sound
        """
        self.audio_manager = audio_manager
        self.max_instances_per_sound = max_instances_per_sound

        # Track active instances
        self._active_instances: Dict[str, List[SoundInstance]] = defaultdict(list)

        # Sound categories for grouped control
        self._sound_categories: Dict[str, str] = {}  # sound_name -> category
        self._category_volumes: Dict[str, float] = defaultdict(lambda: 1.0)

        # Sound limits
        self._sound_limits: Dict[str, int] = {}  # Override max instances per sound

        # Preloaded sounds
        self._preloaded: Set[str] = set()

    def preload_sound(self, name: str, path: str, volume: float = 1.0,
                     category: str = "default") -> bool:
        """
        Preload a sound effect into memory.

        Args:
            name: Sound identifier
            path: Path to sound file
            volume: Default volume (0.0 to 1.0)
            category: Sound category for grouped control

        Returns:
            True if loaded successfully
        """
        success = self.audio_manager.load_sound(name, path, volume)
        if success:
            self._preloaded.add(name)
            self._sound_categories[name] = category
        return success

    def preload_sounds(self, sounds: Dict[str, str], category: str = "default") -> int:
        """
        Preload multiple sounds.

        Args:
            sounds: Dictionary of {name: path}
            category: Category for all sounds

        Returns:
            Number of sounds loaded successfully
        """
        count = 0
        for name, path in sounds.items():
            if self.preload_sound(name, path, category=category):
                count += 1
        return count

    def play(self, name: str, volume: Optional[float] = None,
            loops: int = 0, fade_ms: int = 0, priority: int = 0) -> bool:
        """
        Play a sound from the pool.

        Args:
            name: Sound identifier
            volume: Playback volume (None = use default)
            loops: Number of loops (-1 = infinite)
            fade_ms: Fade in duration
            priority: Sound priority

        Returns:
            True if sound started playing
        """
        # Check if we've hit the instance limit
        limit = self._sound_limits.get(name, self.max_instances_per_sound)
        if len(self._active_instances[name]) >= limit:
            # Stop lowest priority instance if new one has higher priority
            if self._active_instances[name]:
                lowest = min(self._active_instances[name], key=lambda x: x.priority)
                if priority > lowest.priority:
                    self._stop_instance(lowest)
                else:
                    return False  # Can't play, limit reached

        # Apply category volume
        category = self._sound_categories.get(name, "default")
        category_vol = self._category_volumes[category]
        final_volume = volume if volume is not None else 1.0
        final_volume *= category_vol

        # Play sound
        channel = self.audio_manager.play_sound(
            name, loops=loops, volume=final_volume,
            fade_ms=fade_ms, priority=priority
        )

        if channel is None:
            return False

        # Track instance
        instance = SoundInstance(
            sound_name=name,
            channel=channel,
            volume=final_volume,
            loops=loops,
            priority=priority
        )
        self._active_instances[name].append(instance)

        return True

    def stop(self, name: str) -> None:
        """
        Stop all instances of a sound.

        Args:
            name: Sound identifier
        """
        if name in self._active_instances:
            for instance in list(self._active_instances[name]):
                self._stop_instance(instance)

    def stop_category(self, category: str) -> None:
        """
        Stop all sounds in a category.

        Args:
            category: Category name
        """
        for sound_name, sound_category in self._sound_categories.items():
            if sound_category == category:
                self.stop(sound_name)

    def stop_all(self) -> None:
        """Stop all sounds in the pool."""
        for name in list(self._active_instances.keys()):
            self.stop(name)

    def set_category_volume(self, category: str, volume: float) -> None:
        """
        Set volume for entire category.

        Args:
            category: Category name
            volume: Volume level (0.0 to 1.0)
        """
        self._category_volumes[category] = max(0.0, min(1.0, volume))

        # Update active instances
        for sound_name, sound_category in self._sound_categories.items():
            if sound_category == category and sound_name in self._active_instances:
                for instance in self._active_instances[sound_name]:
                    if instance.channel.get_busy():
                        new_vol = instance.volume * self._category_volumes[category]
                        instance.channel.set_volume(new_vol)

    def set_sound_limit(self, name: str, limit: int) -> None:
        """
        Set maximum instances for specific sound.

        Args:
            name: Sound identifier
            limit: Maximum instances
        """
        self._sound_limits[name] = max(1, limit)

    def update(self) -> None:
        """Update pool state. Call once per frame to clean up finished sounds."""
        # Remove finished instances
        for name in list(self._active_instances.keys()):
            instances = self._active_instances[name]
            active = [inst for inst in instances if inst.channel.get_busy()]

            if active:
                self._active_instances[name] = active
            else:
                del self._active_instances[name]

    def get_instance_count(self, name: str) -> int:
        """Get number of active instances of a sound."""
        return len(self._active_instances.get(name, []))

    def get_total_instance_count(self) -> int:
        """Get total number of active sound instances."""
        return sum(len(instances) for instances in self._active_instances.values())

    def is_playing(self, name: str) -> bool:
        """Check if sound is currently playing."""
        return self.get_instance_count(name) > 0

    def fade_out(self, name: str, fade_ms: int = 1000) -> None:
        """
        Fade out all instances of a sound.

        Args:
            name: Sound identifier
            fade_ms: Fade duration in milliseconds
        """
        if name in self._active_instances:
            for instance in self._active_instances[name]:
                if instance.channel.get_busy():
                    instance.channel.fadeout(fade_ms)

    def fade_out_category(self, category: str, fade_ms: int = 1000) -> None:
        """
        Fade out all sounds in category.

        Args:
            category: Category name
            fade_ms: Fade duration in milliseconds
        """
        for sound_name, sound_category in self._sound_categories.items():
            if sound_category == category:
                self.fade_out(sound_name, fade_ms)

    def clear(self) -> None:
        """Clear all sounds from pool."""
        self.stop_all()
        self._active_instances.clear()
        self._preloaded.clear()
        self._sound_categories.clear()

    def _stop_instance(self, instance: SoundInstance) -> None:
        """Stop a specific sound instance."""
        instance.channel.stop()
        if instance.sound_name in self._active_instances:
            instances = self._active_instances[instance.sound_name]
            if instance in instances:
                instances.remove(instance)


class SoundVariations:
    """Manages multiple variations of the same sound for variety."""

    def __init__(self, sound_pool: SoundPool):
        """
        Initialize sound variations manager.

        Args:
            sound_pool: SoundPool instance
        """
        self.sound_pool = sound_pool
        self._variations: Dict[str, List[str]] = defaultdict(list)
        self._variation_indices: Dict[str, int] = defaultdict(int)

    def add_variation(self, base_name: str, variation_name: str) -> None:
        """
        Add a sound variation.

        Args:
            base_name: Base sound name
            variation_name: Variation sound identifier
        """
        self._variations[base_name].append(variation_name)

    def play_random(self, base_name: str, **kwargs) -> bool:
        """
        Play random variation of a sound.

        Args:
            base_name: Base sound name
            **kwargs: Arguments passed to sound_pool.play()

        Returns:
            True if played successfully
        """
        variations = self._variations.get(base_name, [])
        if not variations:
            return self.sound_pool.play(base_name, **kwargs)

        import random
        variation = random.choice(variations)
        return self.sound_pool.play(variation, **kwargs)

    def play_sequential(self, base_name: str, **kwargs) -> bool:
        """
        Play variations in sequence (round-robin).

        Args:
            base_name: Base sound name
            **kwargs: Arguments passed to sound_pool.play()

        Returns:
            True if played successfully
        """
        variations = self._variations.get(base_name, [])
        if not variations:
            return self.sound_pool.play(base_name, **kwargs)

        idx = self._variation_indices[base_name]
        variation = variations[idx]
        self._variation_indices[base_name] = (idx + 1) % len(variations)

        return self.sound_pool.play(variation, **kwargs)


class SpatialSound:
    """Handles positional audio with distance attenuation."""

    def __init__(self, sound_pool: SoundPool, max_distance: float = 1000.0):
        """
        Initialize spatial sound system.

        Args:
            sound_pool: SoundPool instance
            max_distance: Maximum hearing distance
        """
        self.sound_pool = sound_pool
        self.max_distance = max_distance
        self.listener_position = (0.0, 0.0)

    def set_listener_position(self, x: float, y: float) -> None:
        """Set listener (camera/player) position."""
        self.listener_position = (x, y)

    def play_at_position(self, name: str, x: float, y: float, **kwargs) -> bool:
        """
        Play sound at world position.

        Args:
            name: Sound identifier
            x: World x position
            y: World y position
            **kwargs: Additional arguments for play()

        Returns:
            True if played successfully
        """
        # Calculate distance and volume
        dx = x - self.listener_position[0]
        dy = y - self.listener_position[1]
        distance = (dx * dx + dy * dy) ** 0.5

        if distance >= self.max_distance:
            return False  # Too far to hear

        # Distance attenuation (linear falloff)
        volume = kwargs.get('volume', 1.0)
        volume *= max(0.0, 1.0 - (distance / self.max_distance))

        kwargs['volume'] = volume
        return self.sound_pool.play(name, **kwargs)
