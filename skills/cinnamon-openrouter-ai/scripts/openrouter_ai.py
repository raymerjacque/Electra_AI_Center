#!/usr/bin/env python3
"""OpenRouter AI skill - access free models via OpenRouter API"""

import sys
from openrouter import OpenRouter

def list_free_models():
    """List all free OpenRouter models (0 prompt + 0 completion cost)"""
    try:
        client = OpenRouter()
        models = client.models.list()
        free = [m for m in models.result.data if m.pricing.prompt == '0' and m.pricing.completion == '0']
        return free
    except Exception as e:
        print(f"Error connecting to OpenRouter: {e}")
        return []

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        free = list_free_models()
        if free:
            print("Free OpenRouter models (0 prompt + 0 completion):")
            for m in free:
                print(f"  {m.id}: {m.name}")
            print(f"\nTotal free models: {len(free)}")
        else:
            print("No free models found or error connecting to OpenRouter")
    else:
        free = list_free_models()
        if free:
            print("OpenRouter AI is working!")
            print(f"Available free models: {len(free)}")
            print("Use 'openrouter-ai --list' to see all models")
        else:
            print("Failed to connect to OpenRouter API")

if __name__ == "__main__":
    main()