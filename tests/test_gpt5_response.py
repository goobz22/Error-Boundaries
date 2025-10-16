#!/usr/bin/env python3
"""Debug GPT-5 response structure."""
import sys
from config import Config
from openai import OpenAI

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Debugging GPT-5 Response Structure")
print("=" * 60)

client = OpenAI(api_key=Config.OPENAI_API_KEY)

print("\nSending request to GPT-5...")
response = client.chat.completions.create(
    model="gpt-5",
    messages=[{"role": "user", "content": "Say 'Hello World!'"}],
    max_completion_tokens=20
)

print("\n[Full Response Object]")
print(response)

print("\n[Response Type]")
print(f"Type: {type(response)}")

print("\n[Response Attributes]")
for attr in dir(response):
    if not attr.startswith('_'):
        print(f"  {attr}: {getattr(response, attr, 'N/A')}")

print("\n[Choices]")
if response.choices:
    print(f"Number of choices: {len(response.choices)}")
    for i, choice in enumerate(response.choices):
        print(f"\nChoice {i}:")
        print(f"  Type: {type(choice)}")
        print(f"  Message: {choice.message}")
        print(f"  Message content: {choice.message.content}")
        print(f"  Message content type: {type(choice.message.content)}")
        print(f"  Message content repr: {repr(choice.message.content)}")
