"""
Configuration for Error Boundaries Multi-Agent Bot Framework

Centralized configuration for all framework components.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class LLMConfig:
    """Configuration for LLM integration"""
    provider: str = "openai"  # openai, anthropic, etc.
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2000
    api_key: Optional[str] = None


@dataclass
class BotConfig:
    """Configuration for individual bots"""
    task_timeout: float = 60.0  # seconds
    boundary_check_interval: float = 5.0  # seconds
    max_concurrent_tasks: int = 5


@dataclass
class TaskQueueConfig:
    """Configuration for task queue"""
    max_queue_size: int = 1000
    task_timeout: float = 120.0  # seconds


@dataclass
class MessageBusConfig:
    """Configuration for message bus"""
    max_message_history: int = 1000
    message_timeout: float = 10.0  # seconds


@dataclass
class EngineAPIConfig:
    """Configuration for engine API"""
    max_entities: int = 10000
    max_boundaries: int = 100
    validation_enabled: bool = True


@dataclass
class FrameworkConfig:
    """Main framework configuration"""
    # Component configs
    llm: LLMConfig = LLMConfig()
    bot: BotConfig = BotConfig()
    task_queue: TaskQueueConfig = TaskQueueConfig()
    message_bus: MessageBusConfig = MessageBusConfig()
    engine_api: EngineAPIConfig = EngineAPIConfig()

    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None

    # Features
    enable_llm: bool = False  # Set to True when API key is configured
    enable_boundary_monitoring: bool = True
    enable_message_history: bool = True


# Default configuration instance
default_config = FrameworkConfig()


def load_config_from_env():
    """
    Load configuration from environment variables.

    Example environment variables:
    - ERROR_BOUNDARIES_LLM_API_KEY
    - ERROR_BOUNDARIES_LLM_PROVIDER
    - ERROR_BOUNDARIES_LLM_MODEL
    - ERROR_BOUNDARIES_LOG_LEVEL
    """
    import os

    config = FrameworkConfig()

    # LLM configuration
    if api_key := os.getenv("ERROR_BOUNDARIES_LLM_API_KEY"):
        config.llm.api_key = api_key
        config.enable_llm = True

    if provider := os.getenv("ERROR_BOUNDARIES_LLM_PROVIDER"):
        config.llm.provider = provider

    if model := os.getenv("ERROR_BOUNDARIES_LLM_MODEL"):
        config.llm.model = model

    # Logging configuration
    if log_level := os.getenv("ERROR_BOUNDARIES_LOG_LEVEL"):
        config.log_level = log_level

    if log_file := os.getenv("ERROR_BOUNDARIES_LOG_FILE"):
        config.log_file = log_file

    return config


def configure_logging(config: FrameworkConfig):
    """
    Configure logging based on framework config.

    Args:
        config: Framework configuration
    """
    import logging

    level = getattr(logging, config.log_level.upper(), logging.INFO)

    handlers = []

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    handlers.append(console_handler)

    # File handler if configured
    if config.log_file:
        file_handler = logging.FileHandler(config.log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    # Configure root logger
    logging.basicConfig(
        level=level,
        handlers=handlers
    )


# Example usage:
"""
# Use default config
from bots.config import default_config

# Or load from environment
from bots.config import load_config_from_env, configure_logging

config = load_config_from_env()
configure_logging(config)

# Or create custom config
from bots.config import FrameworkConfig, LLMConfig

custom_config = FrameworkConfig(
    llm=LLMConfig(
        provider="openai",
        model="gpt-4",
        api_key="your-key-here"
    ),
    log_level="DEBUG"
)
"""
