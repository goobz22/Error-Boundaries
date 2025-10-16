#!/usr/bin/env python3
"""Detailed test of LLM generation capabilities."""
import sys
from bots.core.llm_manager import get_llm_manager

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Error Boundaries - Detailed LLM Test")
print("=" * 60)

# Get LLM manager
llm = get_llm_manager()
info = llm.get_info()

print(f"\nUsing: {info['provider']} ({info['model']})")
print("=" * 60)

# Test 1: Simple greeting
print("\n[Test 1] Simple greeting")
messages = [{"role": "user", "content": "Say hello!"}]
response = llm.generate(messages, max_tokens=20)
print(f"Response: {response}")

# Test 2: Game design question
print("\n[Test 2] Game design question")
messages = [
    {"role": "user", "content": "In one sentence, what makes a good RPG quest?"}
]
response = llm.generate(messages, max_tokens=100)
print(f"Response: {response}")

# Test 3: Code-related
print("\n[Test 3] Code understanding")
messages = [
    {"role": "user", "content": "What is an Entity Component System? Answer in one sentence."}
]
response = llm.generate(messages, max_tokens=100)
print(f"Response: {response}")

print("\n" + "=" * 60)
print("All generation tests completed successfully!")
print("=" * 60)
