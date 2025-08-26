#!/usr/bin/env python3
"""
Test the Gemini API structure
"""

import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Initialize client
api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)

# List available models
print("Available models:")
try:
    models = client.models.list()
    for model in models:
        print(f"  - {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")

# Check for video generation capabilities
print("\nChecking video generation...")
try:
    # Try the documented way
    prompt = "A test video"
    response = client.models.generate_content(
        model="models/veo-3.0-generate-preview",
        contents=prompt
    )
    print("Video generation available!")
except Exception as e:
    print(f"Video generation error: {e}")

# Check available methods
print("\nAvailable client.models methods:")
for attr in dir(client.models):
    if not attr.startswith('_'):
        print(f"  - {attr}")