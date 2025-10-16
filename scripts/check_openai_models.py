#!/usr/bin/env python3
"""Check available OpenAI models."""
import sys
from config import Config
from openai import OpenAI

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Checking Available OpenAI Models")
print("=" * 60)

try:
    client = OpenAI(api_key=Config.OPENAI_API_KEY)

    print("\nFetching model list...")
    models = client.models.list()

    # Filter to just the main chat models
    chat_models = []
    reasoning_models = []
    other_models = []

    for model in models.data:
        model_id = model.id
        if 'gpt-4' in model_id or 'gpt-3.5' in model_id:
            chat_models.append(model_id)
        elif 'o1' in model_id or 'o3' in model_id:
            reasoning_models.append(model_id)
        else:
            other_models.append(model_id)

    print("\n[Chat Models]")
    for model in sorted(chat_models):
        print(f"  - {model}")

    print("\n[Reasoning Models]")
    for model in sorted(reasoning_models):
        print(f"  - {model}")

    if other_models:
        print("\n[Other Models]")
        for model in sorted(other_models)[:10]:  # Show first 10
            print(f"  - {model}")
        if len(other_models) > 10:
            print(f"  ... and {len(other_models) - 10} more")

    print("\n" + "=" * 60)
    print("Recommended models for Error Boundaries:")
    print("  - gpt-4-turbo (best for complex reasoning)")
    print("  - gpt-4o (optimized, faster)")
    print("  - gpt-3.5-turbo (fast, economical)")
    print("  - o1-preview (advanced reasoning)")
    print("=" * 60)

except Exception as e:
    print(f"[FAIL] Could not fetch models: {e}")
    sys.exit(1)
