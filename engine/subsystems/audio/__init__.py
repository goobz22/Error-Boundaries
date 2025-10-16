"""
Audio subsystem for the Error Boundaries engine.
Handles sound effects, music playback, and audio management.
"""

from .audio_manager import AudioManager
from .music_player import (
    MusicPlayer,
    MusicTrack,
    PlayMode,
    load_playlist_from_directory
)
from .sound_pool import (
    SoundPool,
    SoundInstance,
    SoundVariations,
    SpatialSound
)

__all__ = [
    # Audio manager
    'AudioManager',

    # Music player
    'MusicPlayer',
    'MusicTrack',
    'PlayMode',
    'load_playlist_from_directory',

    # Sound pool
    'SoundPool',
    'SoundInstance',
    'SoundVariations',
    'SpatialSound',
]
