#!/usr/bin/env python3
"""Test API key configuration"""
import os
import sys
from config import Config

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Error Boundaries - API Configuration Test")
print("=" * 60)

# Check if API key is loaded
if Config.ANTHROPIC_API_KEY and Config.ANTHROPIC_API_KEY != 'your_anthropic_api_key_here':
    print("[OK] Anthropic API Key: LOADED")
    print(f"     Key starts with: {Config.ANTHROPIC_API_KEY[:15]}...")
else:
    print("[FAIL] Anthropic API Key: NOT LOADED")
    print("       Please add your key to .env file")
    sys.exit(1)

# Test the API connection
print("\nTesting API connection...")
try:
    from anthropic import Anthropic
    client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)

    # Simple test message
    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",  # Claude Sonnet 4.5
        max_tokens=10,
        messages=[{"role": "user", "content": "Say 'Hello'"}]
    )

    print("[OK] API Connection: SUCCESS")
    print(f"     Response: {message.content[0].text}")
except Exception as e:
    print(f"[FAIL] API Connection: FAILED")
    print(f"       Error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("Configuration ready for bot orchestration!")
print("=" * 60)
