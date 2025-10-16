"""
LLM Manager - Handles LLM initialization with fallback support.

Tries OpenAI first, falls back to Anthropic if OpenAI fails.
"""

import logging
from typing import Optional, Any
from config import Config

logger = logging.getLogger(__name__)


class LLMManager:
    """
    Manages LLM initialization with automatic fallback.

    Primary: OpenAI (gpt-5-thinking)
    Fallback: Anthropic (claude-sonnet-4-5-20250929)
    """

    def __init__(self):
        self.client = None
        self.provider = None
        self.model = None
        self._initialize()

    def _initialize(self):
        """Initialize LLM with fallback logic."""
        print("[LLM] Initializing LLM client...")

        # Try OpenAI first
        if self._try_openai():
            print(f"[LLM] [OK] Using OpenAI: {self.model}")
            return

        # Fallback to Anthropic
        if self._try_anthropic():
            print(f"[LLM] [OK] Using Anthropic: {self.model}")
            return

        # Both failed
        logger.error("Failed to initialize any LLM provider!")
        print("[LLM] [FAIL] No LLM provider available")
        raise RuntimeError("No LLM provider available. Check API keys and credits.")

    def _try_openai(self) -> bool:
        """
        Try to initialize OpenAI client.

        Returns:
            True if successful, False otherwise
        """
        if not Config.OPENAI_API_KEY or Config.OPENAI_API_KEY == "your_openai_api_key_here":
            print("[LLM] OpenAI: API key not configured")
            return False

        try:
            from openai import OpenAI

            print(f"[LLM] Trying OpenAI ({Config.BOT_MODEL})...")
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)

            # Test the connection with a minimal request
            # GPT-5, o1, and o3 models use max_completion_tokens and don't support custom temperature
            if any(model in Config.BOT_MODEL for model in ["gpt-5", "o1", "o3"]):
                response = self.client.chat.completions.create(
                    model=Config.BOT_MODEL,
                    messages=[{"role": "user", "content": "test"}],
                    max_completion_tokens=5
                    # No temperature parameter - these models use fixed temperature
                )
            else:
                response = self.client.chat.completions.create(
                    model=Config.BOT_MODEL,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5
                )

            # Success!
            self.provider = "openai"
            self.model = Config.BOT_MODEL
            return True

        except Exception as e:
            print(f"[LLM] OpenAI failed: {str(e)[:100]}")
            logger.warning(f"OpenAI initialization failed: {e}")
            return False

    def _try_anthropic(self) -> bool:
        """
        Try to initialize Anthropic client.

        Returns:
            True if successful, False otherwise
        """
        if not Config.ANTHROPIC_API_KEY or Config.ANTHROPIC_API_KEY == "your_anthropic_api_key_here":
            print("[LLM] Anthropic: API key not configured")
            return False

        try:
            from anthropic import Anthropic

            print(f"[LLM] Trying Anthropic ({Config.FALLBACK_MODEL})...")
            self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)

            # Test the connection with a minimal request
            response = self.client.messages.create(
                model=Config.FALLBACK_MODEL,
                max_tokens=5,
                messages=[{"role": "user", "content": "test"}]
            )

            # Success!
            self.provider = "anthropic"
            self.model = Config.FALLBACK_MODEL
            return True

        except Exception as e:
            print(f"[LLM] Anthropic failed: {str(e)[:100]}")
            logger.warning(f"Anthropic initialization failed: {e}")
            return False

    def generate(self, messages: list, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        """
        Generate a response from the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Generated text response
        """
        if not self.client:
            raise RuntimeError("LLM client not initialized")

        try:
            if self.provider == "openai":
                return self._generate_openai(messages, max_tokens, temperature)
            elif self.provider == "anthropic":
                return self._generate_anthropic(messages, max_tokens, temperature)
            else:
                raise RuntimeError(f"Unknown provider: {self.provider}")
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise

    def _generate_openai(self, messages: list, max_tokens: int, temperature: float) -> str:
        """Generate response using OpenAI."""
        # GPT-5, o1, and o3 models use max_completion_tokens and fixed temperature
        if any(model in self.model for model in ["gpt-5", "o1", "o3"]):
            # These models don't support custom temperature, use default (1)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_completion_tokens=max_tokens
            )
        else:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
        return response.choices[0].message.content

    def generate_stream(self, messages: list, max_tokens: int = 1000, temperature: float = 0.7):
        """
        Generate a streaming response from the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Yields:
            Text chunks as they're generated
        """
        if not self.client:
            raise RuntimeError("LLM client not initialized")

        try:
            if self.provider == "openai":
                yield from self._generate_openai_stream(messages, max_tokens, temperature)
            elif self.provider == "anthropic":
                yield from self._generate_anthropic_stream(messages, max_tokens, temperature)
            else:
                raise RuntimeError(f"Unknown provider: {self.provider}")
        except Exception as e:
            logger.error(f"LLM streaming generation failed: {e}")
            raise

    def _generate_openai_stream(self, messages: list, max_tokens: int, temperature: float):
        """Generate streaming response using OpenAI."""
        # GPT-5, o1, and o3 models use max_completion_tokens
        if any(model in self.model for model in ["gpt-5", "o1", "o3"]):
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_completion_tokens=max_tokens,
                stream=True
            )
        else:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True
            )

        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content

    def _generate_anthropic_stream(self, messages: list, max_tokens: int, temperature: float):
        """Generate streaming response using Anthropic."""
        with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages
        ) as stream:
            for text in stream.text_stream:
                yield text

    def _generate_anthropic(self, messages: list, max_tokens: int, temperature: float) -> str:
        """Generate response using Anthropic."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages
        )
        return response.content[0].text

    def get_info(self) -> dict:
        """Get information about the current LLM."""
        return {
            "provider": self.provider,
            "model": self.model,
            "initialized": self.client is not None
        }


# Global LLM manager instance
_llm_manager: Optional[LLMManager] = None


def get_llm_manager() -> LLMManager:
    """
    Get the global LLM manager instance.

    Returns:
        LLMManager instance
    """
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMManager()
    return _llm_manager


def reset_llm_manager():
    """Reset the global LLM manager (for testing)."""
    global _llm_manager
    _llm_manager = None
