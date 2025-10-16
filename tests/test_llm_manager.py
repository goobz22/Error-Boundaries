#!/usr/bin/env python3
"""Test the LLM Manager with fallback support."""
import sys
from config import Config

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Error Boundaries - LLM Manager Test")
print("=" * 60)

# Show configuration
print("\nConfiguration:")
print(f"  Primary Provider: {Config.BOT_PROVIDER}")
print(f"  Primary Model: {Config.BOT_MODEL}")
print(f"  Fallback Provider: {Config.FALLBACK_PROVIDER}")
print(f"  Fallback Model: {Config.FALLBACK_MODEL}")

# Test LLM Manager initialization
print("\n" + "=" * 60)
print("Testing LLM Manager Initialization...")
print("=" * 60)

try:
    from bots.core.llm_manager import get_llm_manager

    llm = get_llm_manager()
    info = llm.get_info()

    print("\n[OK] LLM Manager initialized successfully!")
    print(f"     Provider: {info['provider']}")
    print(f"     Model: {info['model']}")
    print(f"     Initialized: {info['initialized']}")

except Exception as e:
    print(f"\n[FAIL] LLM Manager initialization failed!")
    print(f"       Error: {e}")
    sys.exit(1)

# Test generation
print("\n" + "=" * 60)
print("Testing LLM Generation...")
print("=" * 60)

try:
    messages = [
        {"role": "user", "content": "Say 'Hello from Error Boundaries!' in exactly those words."}
    ]

    response = llm.generate(messages, max_tokens=50, temperature=0.7)

    print("\n[OK] Generation successful!")
    print(f"     Response: {response}")

except Exception as e:
    print(f"\n[FAIL] Generation failed!")
    print(f"       Error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("All LLM Manager tests passed!")
print(f"Using: {info['provider']} ({info['model']})")
print("=" * 60)
