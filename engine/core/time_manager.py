"""
Time Manager for Error Boundaries Game Engine.

This module provides complete time management with:
- Delta time calculation
- Pause/resume functionality
- Time scaling (slow-mo, fast-forward)
- Frame rate tracking
- Fixed timestep support
- Timer and alarm system
"""

from __future__ import annotations
from typing import Dict, List, Callable, Optional, Any
from dataclasses import dataclass
from enum import Enum
import time


class TimerState(Enum):
    """Timer states."""
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class Timer:
    """
    A countdown timer with callback support.
    """
    name: str
    duration: float
    callback: Optional[Callable[[], None]]
    repeat: bool
    elapsed: float = 0.0
    state: TimerState = TimerState.RUNNING
    repeat_count: int = 0
    max_repeats: int = -1  # -1 = infinite

    def update(self, delta_time: float) -> bool:
        """
        Update the timer.

        Args:
            delta_time: Time elapsed since last update.

        Returns:
            True if timer completed this update.
        """
        if self.state != TimerState.RUNNING:
            return False

        self.elapsed += delta_time

        if self.elapsed >= self.duration:
            # Timer completed
            if self.callback:
                try:
                    self.callback()
                except Exception as e:
                    print(f"Error in timer callback '{self.name}': {e}")

            if self.repeat and (self.max_repeats < 0 or self.repeat_count < self.max_repeats):
                # Reset for repeat
                self.elapsed -= self.duration
                self.repeat_count += 1
                return True
            else:
                # Timer finished
                self.state = TimerState.COMPLETED
                return True

        return False

    def reset(self) -> None:
        """Reset the timer to initial state."""
        self.elapsed = 0.0
        self.state = TimerState.RUNNING
        self.repeat_count = 0

    def pause(self) -> None:
        """Pause the timer."""
        self.state = TimerState.PAUSED

    def resume(self) -> None:
        """Resume the timer."""
        if self.state == TimerState.PAUSED:
            self.state = TimerState.RUNNING

    def cancel(self) -> None:
        """Cancel the timer."""
        self.state = TimerState.CANCELLED

    def get_progress(self) -> float:
        """
        Get timer progress.

        Returns:
            Progress from 0.0 to 1.0.
        """
        return min(1.0, self.elapsed / self.duration) if self.duration > 0 else 1.0

    def get_remaining(self) -> float:
        """
        Get remaining time.

        Returns:
            Time remaining in seconds.
        """
        return max(0.0, self.duration - self.elapsed)


class TimeManager:
    """
    Manages game time, delta time, and provides pause/timescale functionality.

    Features:
    - Accurate delta time calculation
    - Pause/resume with independent time scales
    - Time scaling for slow motion or fast-forward
    - Frame rate tracking with smoothing
    - Fixed timestep support for physics
    - Timer and alarm system
    - Multiple independent time channels
    """

    def __init__(self, target_fps: float = 60.0, fixed_timestep: float = 0.016667) -> None:
        """
        Initialize the time manager.

        Args:
            target_fps: Target frames per second.
            fixed_timestep: Fixed timestep for physics (1/60 = 0.016667).
        """
        # Core timing
        self.target_fps = target_fps
        self.target_frame_time = 1.0 / target_fps
        self.fixed_timestep = fixed_timestep

        # Time tracking
        self._last_time: float = time.perf_counter()
        self._current_time: float = time.perf_counter()
        self.delta_time: float = 0.0
        self.unscaled_delta_time: float = 0.0
        self.game_time: float = 0.0  # Total game time (affected by pause/scale)
        self.real_time: float = 0.0  # Total real time (never paused)
        self.frame_count: int = 0

        # Pause/timescale
        self.paused: bool = False
        self.time_scale: float = 1.0
        self.max_delta_time: float = 0.1  # Cap for large frame drops

        # FPS tracking
        self.current_fps: float = target_fps
        self._fps_samples: List[float] = []
        self._fps_sample_count: int = 60
        self._fps_update_timer: float = 0.0
        self._fps_update_interval: float = 0.5

        # Fixed timestep accumulator
        self.accumulator: float = 0.0
        self.fixed_update_count: int = 0

        # Timers
        self.timers: Dict[str, Timer] = {}

        # Time channels (for independent pause/scale)
        self.channels: Dict[str, TimeChannel] = {
            'default': TimeChannel('default'),
            'ui': TimeChannel('ui'),
            'gameplay': TimeChannel('gameplay'),
        }

    def update(self) -> None:
        """
        Update time manager. Call this once per frame.
        """
        # Calculate delta time
        self._current_time = time.perf_counter()
        self.unscaled_delta_time = self._current_time - self._last_time
        self._last_time = self._current_time

        # Cap delta time to prevent spiral of death
        self.unscaled_delta_time = min(self.unscaled_delta_time, self.max_delta_time)

        # Apply time scale and pause
        if self.paused:
            self.delta_time = 0.0
        else:
            self.delta_time = self.unscaled_delta_time * self.time_scale

        # Update time counters
        self.game_time += self.delta_time
        self.real_time += self.unscaled_delta_time
        self.frame_count += 1

        # Update FPS tracking
        self._update_fps()

        # Update fixed timestep accumulator
        self.accumulator += self.delta_time

        # Update timers
        self._update_timers()

        # Update time channels
        for channel in self.channels.values():
            channel.update(self.unscaled_delta_time)

    def _update_fps(self) -> None:
        """Update FPS calculation with smoothing."""
        if self.unscaled_delta_time > 0:
            instant_fps = 1.0 / self.unscaled_delta_time
            self._fps_samples.append(instant_fps)

            # Limit sample count
            if len(self._fps_samples) > self._fps_sample_count:
                self._fps_samples.pop(0)

            # Update current FPS periodically
            self._fps_update_timer += self.unscaled_delta_time
            if self._fps_update_timer >= self._fps_update_interval:
                self._fps_update_timer = 0.0
                if self._fps_samples:
                    self.current_fps = sum(self._fps_samples) / len(self._fps_samples)

    def _update_timers(self) -> None:
        """Update all active timers."""
        completed_timers = []

        for name, timer in self.timers.items():
            if timer.state == TimerState.RUNNING:
                if timer.update(self.delta_time):
                    if timer.state == TimerState.COMPLETED:
                        completed_timers.append(name)

        # Remove completed non-repeating timers
        for name in completed_timers:
            if name in self.timers and not self.timers[name].repeat:
                del self.timers[name]

    def fixed_update_ready(self) -> bool:
        """
        Check if a fixed update should occur.

        Returns:
            True if enough time has accumulated for a fixed update.
        """
        if self.accumulator >= self.fixed_timestep:
            self.accumulator -= self.fixed_timestep
            self.fixed_update_count += 1
            return True
        return False

    def get_fixed_alpha(self) -> float:
        """
        Get interpolation alpha for rendering between fixed updates.

        Returns:
            Alpha value from 0.0 to 1.0 for interpolation.
        """
        return self.accumulator / self.fixed_timestep

    def pause(self) -> None:
        """Pause game time."""
        self.paused = True

    def resume(self) -> None:
        """Resume game time."""
        self.paused = False

    def toggle_pause(self) -> bool:
        """
        Toggle pause state.

        Returns:
            New pause state.
        """
        self.paused = not self.paused
        return self.paused

    def set_time_scale(self, scale: float) -> None:
        """
        Set time scale.

        Args:
            scale: Time scale multiplier (0.5 = half speed, 2.0 = double speed).
        """
        self.time_scale = max(0.0, scale)

    def reset(self) -> None:
        """Reset all time counters."""
        self.game_time = 0.0
        self.real_time = 0.0
        self.frame_count = 0
        self.accumulator = 0.0
        self.fixed_update_count = 0
        self._last_time = time.perf_counter()
        self._fps_samples.clear()
        self.current_fps = self.target_fps

    def create_timer(
        self,
        name: str,
        duration: float,
        callback: Optional[Callable[[], None]] = None,
        repeat: bool = False,
        max_repeats: int = -1
    ) -> Timer:
        """
        Create a named timer.

        Args:
            name: Unique timer name.
            duration: Timer duration in seconds.
            callback: Optional callback to call when timer completes.
            repeat: If True, timer repeats automatically.
            max_repeats: Maximum number of repeats (-1 = infinite).

        Returns:
            Created timer.
        """
        timer = Timer(
            name=name,
            duration=duration,
            callback=callback,
            repeat=repeat,
            max_repeats=max_repeats
        )
        self.timers[name] = timer
        return timer

    def get_timer(self, name: str) -> Optional[Timer]:
        """
        Get a timer by name.

        Args:
            name: Timer name.

        Returns:
            Timer or None if not found.
        """
        return self.timers.get(name)

    def remove_timer(self, name: str) -> bool:
        """
        Remove a timer.

        Args:
            name: Timer name.

        Returns:
            True if timer was removed.
        """
        if name in self.timers:
            del self.timers[name]
            return True
        return False

    def clear_timers(self) -> None:
        """Remove all timers."""
        self.timers.clear()

    def get_channel(self, name: str) -> Optional[TimeChannel]:
        """
        Get a time channel by name.

        Args:
            name: Channel name.

        Returns:
            TimeChannel or None if not found.
        """
        return self.channels.get(name)

    def create_channel(self, name: str) -> TimeChannel:
        """
        Create a new time channel.

        Args:
            name: Channel name.

        Returns:
            Created channel.
        """
        channel = TimeChannel(name)
        self.channels[name] = channel
        return channel

    def get_fps(self) -> float:
        """
        Get current FPS.

        Returns:
            Current frames per second.
        """
        return self.current_fps

    def get_frame_time_ms(self) -> float:
        """
        Get current frame time in milliseconds.

        Returns:
            Frame time in ms.
        """
        return self.unscaled_delta_time * 1000.0

    def is_paused(self) -> bool:
        """
        Check if time is paused.

        Returns:
            True if paused.
        """
        return self.paused

    def get_stats(self) -> Dict[str, Any]:
        """
        Get time manager statistics.

        Returns:
            Dictionary of statistics.
        """
        return {
            'fps': self.current_fps,
            'frame_time_ms': self.get_frame_time_ms(),
            'delta_time': self.delta_time,
            'unscaled_delta_time': self.unscaled_delta_time,
            'game_time': self.game_time,
            'real_time': self.real_time,
            'frame_count': self.frame_count,
            'paused': self.paused,
            'time_scale': self.time_scale,
            'accumulator': self.accumulator,
            'fixed_update_count': self.fixed_update_count,
            'timer_count': len(self.timers),
            'channel_count': len(self.channels),
        }


class TimeChannel:
    """
    Independent time channel with its own pause state and time scale.

    Useful for separately controlling UI time, gameplay time, etc.
    """

    def __init__(self, name: str) -> None:
        """
        Initialize a time channel.

        Args:
            name: Channel name.
        """
        self.name = name
        self.time: float = 0.0
        self.delta_time: float = 0.0
        self.time_scale: float = 1.0
        self.paused: bool = False

    def update(self, unscaled_delta: float) -> None:
        """
        Update the time channel.

        Args:
            unscaled_delta: Unscaled delta time from main time manager.
        """
        if self.paused:
            self.delta_time = 0.0
        else:
            self.delta_time = unscaled_delta * self.time_scale

        self.time += self.delta_time

    def pause(self) -> None:
        """Pause this channel."""
        self.paused = True

    def resume(self) -> None:
        """Resume this channel."""
        self.paused = False

    def set_time_scale(self, scale: float) -> None:
        """
        Set time scale for this channel.

        Args:
            scale: Time scale multiplier.
        """
        self.time_scale = max(0.0, scale)

    def reset(self) -> None:
        """Reset channel time."""
        self.time = 0.0
        self.delta_time = 0.0


# ============================================================================
# GLOBAL TIME MANAGER INSTANCE
# ============================================================================

_global_time_manager: Optional[TimeManager] = None


def get_time_manager() -> TimeManager:
    """
    Get the global time manager instance.

    Returns:
        Global TimeManager instance.
    """
    global _global_time_manager
    if _global_time_manager is None:
        _global_time_manager = TimeManager()
    return _global_time_manager


def set_time_manager(time_manager: TimeManager) -> None:
    """
    Set the global time manager instance.

    Args:
        time_manager: TimeManager to use as global instance.
    """
    global _global_time_manager
    _global_time_manager = time_manager


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def get_delta_time() -> float:
    """Get current delta time."""
    return get_time_manager().delta_time


def get_game_time() -> float:
    """Get total game time."""
    return get_time_manager().game_time


def get_fps() -> float:
    """Get current FPS."""
    return get_time_manager().get_fps()


def pause_game() -> None:
    """Pause the game."""
    get_time_manager().pause()


def resume_game() -> None:
    """Resume the game."""
    get_time_manager().resume()


def set_time_scale(scale: float) -> None:
    """Set global time scale."""
    get_time_manager().set_time_scale(scale)
