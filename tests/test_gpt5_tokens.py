#!/usr/bin/env python3
"""Test GPT-5 with more tokens."""
import sys
from config import Config
from openai import OpenAI

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Testing GPT-5 with More Tokens")
print("=" * 60)

client = OpenAI(api_key=Config.OPENAI_API_KEY)

print("\nSending request with 1000 max_completion_tokens...")
response = client.chat.completions.create(
    model="gpt-5",
    messages=[{"role": "user", "content": "Say 'Hello from GPT-5!' and explain what you are in one sentence."}],
    max_completion_tokens=1000
)

print("\n[Response Details]")
print(f"Message content: {response.choices[0].message.content}")
print(f"Message content length: {len(response.choices[0].message.content)}")
print(f"Finish reason: {response.choices[0].finish_reason}")

print("\n[Token Usage]")
if response.usage:
    print(f"Prompt tokens: {response.usage.prompt_tokens}")
    print(f"Completion tokens: {response.usage.completion_tokens}")
    if hasattr(response.usage, 'completion_tokens_details'):
        details = response.usage.completion_tokens_details
        if hasattr(details, 'reasoning_tokens'):
            print(f"Reasoning tokens: {details.reasoning_tokens}")
