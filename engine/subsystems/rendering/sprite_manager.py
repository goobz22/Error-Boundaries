"""
Sprite manager for the Error Boundaries game engine.

This module handles loading, caching, and managing sprite assets.
Supports both individual sprites and sprite sheets.
"""

import pygame
from typing import Dict, Optional, Tuple
from pathlib import Path


class SpriteManager:
    """Manages sprite loading and caching."""

    def __init__(self):
        """Initialize the sprite manager."""
        self.sprites: Dict[str, pygame.Surface] = {}
        self.sprite_sheets: Dict[str, Dict[str, pygame.Surface]] = {}
        self.base_path: Path = Path(__file__).parent.parent.parent.parent / "assets" / "sprites"

    def load_sprite(self, sprite_name: str, force_reload: bool = False) -> Optional[pygame.Surface]:
        """
        Load a sprite from disk and cache it.

        Args:
            sprite_name: Name or path of the sprite file
            force_reload: If True, reload even if cached

        Returns:
            The loaded sprite surface or None if failed
        """
        # Check cache first
        if not force_reload and sprite_name in self.sprites:
            return self.sprites[sprite_name]

        # Try multiple paths
        paths_to_try = [
            Path(sprite_name),  # Absolute path
            self.base_path / sprite_name,  # Relative to sprites folder
            self.base_path / f"{sprite_name}.png",  # With .png extension
        ]

        for path in paths_to_try:
            if path.exists() and path.is_file():
                try:
                    # Load the image
                    sprite = pygame.image.load(str(path))

                    # Convert to appropriate format for better performance
                    if sprite.get_alpha() is not None or sprite.get_colorkey() is not None:
                        sprite = sprite.convert_alpha()
                    else:
                        sprite = sprite.convert()

                    # Cache it
                    self.sprites[sprite_name] = sprite
                    return sprite

                except Exception as e:
                    print(f"Error loading sprite {path}: {e}")
                    continue

        # Sprite not found
        print(f"Warning: Sprite '{sprite_name}' not found in any search path")
        return None

    def get_sprite(self, sprite_name: str) -> Optional[pygame.Surface]:
        """
        Get a cached sprite or load it if not cached.

        Args:
            sprite_name: Name or path of the sprite

        Returns:
            The sprite surface or None if not found
        """
        if sprite_name in self.sprites:
            return self.sprites[sprite_name]

        return self.load_sprite(sprite_name)

    def preload_sprites(self, sprite_names: list[str]) -> None:
        """
        Preload a list of sprites into cache.

        Args:
            sprite_names: List of sprite names to preload
        """
        for sprite_name in sprite_names:
            self.load_sprite(sprite_name)

    def load_sprite_sheet(
        self,
        sheet_name: str,
        sheet_path: str,
        sprite_width: int,
        sprite_height: int,
        sprite_names: Optional[list[str]] = None,
        spacing: int = 0,
        margin: int = 0
    ) -> bool:
        """
        Load a sprite sheet and extract individual sprites.

        Args:
            sheet_name: Name to identify this sprite sheet
            sheet_path: Path to the sprite sheet image
            sprite_width: Width of each sprite in pixels
            sprite_height: Height of each sprite in pixels
            sprite_names: Optional list of names for each sprite (row-major order)
            spacing: Spacing between sprites
            margin: Margin around the sheet edges

        Returns:
            True if successful, False otherwise
        """
        # Try to find the sheet
        paths_to_try = [
            Path(sheet_path),
            self.base_path / sheet_path,
            self.base_path / f"{sheet_path}.png",
        ]

        sheet_surface = None
        for path in paths_to_try:
            if path.exists() and path.is_file():
                try:
                    sheet_surface = pygame.image.load(str(path))
                    if sheet_surface.get_alpha() is not None:
                        sheet_surface = sheet_surface.convert_alpha()
                    else:
                        sheet_surface = sheet_surface.convert()
                    break
                except Exception as e:
                    print(f"Error loading sprite sheet {path}: {e}")
                    continue

        if not sheet_surface:
            print(f"Error: Could not load sprite sheet '{sheet_path}'")
            return False

        # Calculate number of sprites
        sheet_width = sheet_surface.get_width()
        sheet_height = sheet_surface.get_height()

        cols = (sheet_width - 2 * margin + spacing) // (sprite_width + spacing)
        rows = (sheet_height - 2 * margin + spacing) // (sprite_height + spacing)

        # Extract sprites
        sprites = {}
        sprite_index = 0

        for row in range(rows):
            for col in range(cols):
                # Calculate position
                x = margin + col * (sprite_width + spacing)
                y = margin + row * (sprite_height + spacing)

                # Extract sprite
                rect = pygame.Rect(x, y, sprite_width, sprite_height)
                sprite = sheet_surface.subsurface(rect).copy()

                # Name the sprite
                if sprite_names and sprite_index < len(sprite_names):
                    name = sprite_names[sprite_index]
                else:
                    name = f"{sheet_name}_{sprite_index}"

                sprites[name] = sprite

                # Also cache in main sprites dict for easy access
                self.sprites[name] = sprite

                sprite_index += 1

        # Store the sheet
        self.sprite_sheets[sheet_name] = sprites
        print(f"Loaded sprite sheet '{sheet_name}' with {len(sprites)} sprites")
        return True

    def get_sheet_sprite(self, sheet_name: str, sprite_name: str) -> Optional[pygame.Surface]:
        """
        Get a sprite from a loaded sprite sheet.

        Args:
            sheet_name: Name of the sprite sheet
            sprite_name: Name of the sprite within the sheet

        Returns:
            The sprite surface or None if not found
        """
        if sheet_name in self.sprite_sheets:
            return self.sprite_sheets[sheet_name].get(sprite_name)
        return None

    def create_sprite_from_surface(self, name: str, surface: pygame.Surface) -> None:
        """
        Add a programmatically created sprite to the cache.

        Args:
            name: Name for the sprite
            surface: Pygame surface
        """
        self.sprites[name] = surface

    def unload_sprite(self, sprite_name: str) -> None:
        """
        Remove a sprite from cache to free memory.

        Args:
            sprite_name: Name of the sprite to unload
        """
        if sprite_name in self.sprites:
            del self.sprites[sprite_name]

    def unload_sprite_sheet(self, sheet_name: str) -> None:
        """
        Remove a sprite sheet and all its sprites from cache.

        Args:
            sheet_name: Name of the sprite sheet to unload
        """
        if sheet_name in self.sprite_sheets:
            # Remove individual sprites from main cache
            for sprite_name in self.sprite_sheets[sheet_name].keys():
                if sprite_name in self.sprites:
                    del self.sprites[sprite_name]

            # Remove the sheet
            del self.sprite_sheets[sheet_name]

    def clear(self) -> None:
        """Clear all cached sprites and sprite sheets."""
        self.sprites.clear()
        self.sprite_sheets.clear()

    def get_cache_stats(self) -> Dict[str, int]:
        """
        Get statistics about cached sprites.

        Returns:
            Dictionary with cache statistics
        """
        return {
            "total_sprites": len(self.sprites),
            "sprite_sheets": len(self.sprite_sheets),
            "memory_estimate_mb": self._estimate_memory_usage() / (1024 * 1024)
        }

    def _estimate_memory_usage(self) -> int:
        """
        Estimate total memory usage of cached sprites in bytes.

        Returns:
            Estimated memory usage in bytes
        """
        total_bytes = 0
        for sprite in self.sprites.values():
            # Rough estimate: width * height * bytes_per_pixel
            bytes_per_pixel = sprite.get_bitsize() // 8
            total_bytes += sprite.get_width() * sprite.get_height() * bytes_per_pixel
        return total_bytes
