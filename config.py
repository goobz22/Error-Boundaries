"""
Configuration module for Error Boundaries game.

Loads configuration from environment variables and provides
sensible defaults for all game settings.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Central configuration class for the game.

    All configuration values are loaded from environment variables
    with sensible defaults.
    """

    # ========== Game Settings ==========
    WINDOW_WIDTH: int = 1280
    WINDOW_HEIGHT: int = 720
    WINDOW_TITLE: str = "Error Boundaries - A Self-Improving RPG"
    FULLSCREEN: bool = False
    FPS: int = 60

    # ========== Paths ==========
    ROOT_DIR: Path = Path(__file__).parent
    ASSETS_DIR: Path = ROOT_DIR / "assets"
    SPRITES_DIR: Path = ASSETS_DIR / "sprites"
    AUDIO_DIR: Path = ASSETS_DIR / "audio"
    FONTS_DIR: Path = ASSETS_DIR / "fonts"
    DATA_DIR: Path = ROOT_DIR / "data"
    TEMPLATES_DIR: Path = DATA_DIR / "templates"
    SAVES_DIR: Path = DATA_DIR / "saves"

    # ========== Database Paths ==========
    KNOWLEDGE_DB_PATH: Path = DATA_DIR / "knowledge" / "chroma_db"
    GRAPH_DB_PATH: Path = DATA_DIR / "knowledge" / "graph.db"
    GAME_DB_PATH: Path = DATA_DIR / "game.db"

    # ========== API Keys ==========
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")  # Optional for embeddings

    # ========== Bot Settings ==========
    # Primary provider (try first)
    BOT_PROVIDER: str = "openai"  # "anthropic" or "openai"
    BOT_MODEL: str = "gpt-5"  # OpenAI GPT-5

    # Fallback provider (if primary fails)
    FALLBACK_PROVIDER: str = "anthropic"
    FALLBACK_MODEL: str = "claude-sonnet-4-5-20250929"

    BOT_MAX_RETRIES: int = 3
    BOT_TIMEOUT: float = 30.0
    ENABLE_BOTS: bool = True  # Set to False to disable AI bots (for testing)

    # ========== MCP Server Settings ==========
    MCP_HOST: str = "localhost"
    MCP_PORT: int = 8765
    ENABLE_MCP: bool = True

    # ========== Rendering Settings ==========
    VSYNC: bool = True
    CAMERA_SMOOTH_FACTOR: float = 0.1
    MAX_PARTICLES: int = 1000

    # ========== Physics Settings ==========
    GRAVITY: float = 980.0  # pixels per second squared
    PHYSICS_SUBSTEPS: int = 5
    ENABLE_PHYSICS: bool = True

    # ========== Audio Settings ==========
    MASTER_VOLUME: float = 0.7
    MUSIC_VOLUME: float = 0.5
    SFX_VOLUME: float = 0.8
    ENABLE_AUDIO: bool = True

    # ========== Gameplay Settings ==========
    PLAYER_START_X: float = 400.0
    PLAYER_START_Y: float = 300.0
    PLAYER_SPEED: float = 200.0
    PLAYER_START_LEVEL: int = 1
    PLAYER_START_HP: int = 100

    # ========== Error Boundary Settings ==========
    BOUNDARY_HEALTH_CHECK_INTERVAL: float = 5.0  # seconds
    BOUNDARY_CRITICAL_THRESHOLD: float = 0.1
    BOUNDARY_DEGRADED_THRESHOLD: float = 0.5
    ERROR_SPAWN_CHANCE: float = 0.1  # Chance to spawn error per frame when boundary degraded

    # ========== Hot Reload Settings ==========
    ENABLE_HOT_RELOAD: bool = True
    HOT_RELOAD_WATCH_DIRS: list = ["engine", "game", "bots"]

    # ========== Debug Settings ==========
    DEBUG_MODE: bool = os.getenv("DEBUG", "false").lower() == "true"
    DEBUG_SHOW_FPS: bool = True
    DEBUG_SHOW_ENTITY_COUNT: bool = True
    DEBUG_DRAW_COLLISION: bool = False
    DEBUG_DRAW_AI: bool = False
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # ========== Performance Settings ==========
    MAX_ENTITIES: int = 10000
    ENTITY_POOLING: bool = True
    COMPONENT_POOLING: bool = True

    @classmethod
    def validate(cls) -> bool:
        """
        Validate configuration.

        Returns:
            True if config is valid, False otherwise
        """
        errors = []

        # Check API keys if bots are enabled
        if cls.ENABLE_BOTS:
            if cls.BOT_PROVIDER == "anthropic" and not cls.ANTHROPIC_API_KEY:
                errors.append("ANTHROPIC_API_KEY is required when using Anthropic provider")
            elif cls.BOT_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
                errors.append("OPENAI_API_KEY is required when using OpenAI provider")

        # Check required directories exist
        required_dirs = [cls.ASSETS_DIR, cls.DATA_DIR]
        for directory in required_dirs:
            if not directory.exists():
                errors.append(f"Required directory does not exist: {directory}")

        # Log errors
        if errors:
            print("Configuration validation errors:")
            for error in errors:
                print(f"  - {error}")
            return False

        return True

    @classmethod
    def create_directories(cls) -> None:
        """Create all necessary directories if they don't exist."""
        directories = [
            cls.ASSETS_DIR,
            cls.SPRITES_DIR,
            cls.AUDIO_DIR,
            cls.FONTS_DIR,
            cls.DATA_DIR,
            cls.TEMPLATES_DIR,
            cls.SAVES_DIR,
            cls.KNOWLEDGE_DB_PATH.parent,
            cls.GRAPH_DB_PATH.parent,
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_config_dict(cls) -> dict:
        """
        Get all configuration as a dictionary.

        Returns:
            Dictionary of configuration values
        """
        return {
            key: getattr(cls, key)
            for key in dir(cls)
            if not key.startswith("_") and not callable(getattr(cls, key))
        }

    @classmethod
    def print_config(cls) -> None:
        """Print all configuration values (excluding sensitive data)."""
        print("=" * 60)
        print("Error Boundaries Configuration")
        print("=" * 60)

        config = cls.get_config_dict()

        # Sensitive keys to hide
        sensitive_keys = {"ANTHROPIC_API_KEY", "OPENAI_API_KEY"}

        for key, value in sorted(config.items()):
            if key in sensitive_keys:
                if value:
                    print(f"{key}: {'*' * 8} (set)")
                else:
                    print(f"{key}: (not set)")
            else:
                print(f"{key}: {value}")

        print("=" * 60)


# Convenience function to get config
def get_config() -> Config:
    """Get the configuration instance."""
    return Config


if __name__ == "__main__":
    # Test configuration
    Config.create_directories()
    Config.print_config()

    if Config.validate():
        print("\nConfiguration is valid!")
    else:
        print("\nConfiguration has errors!")
