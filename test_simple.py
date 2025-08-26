#!/usr/bin/env python3
"""
Simple test for Veo 3 API
"""

import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)

print("Testing Veo 3 API...")
print("-" * 50)

try:
    prompt = "A peaceful garden with blooming flowers"
    print(f"Prompt: {prompt}")
    
    # Generate video
    print("Calling generate_videos...")
    response = client.models.generate_videos(
        model="models/veo-3.0-generate-preview",
        prompt=prompt
    )
    
    print(f"Response type: {type(response)}")
    print(f"Response: {response}")
    
    # Check if it's an operation
    if hasattr(response, 'name'):
        print(f"Operation name: {response.name}")
        
        # Poll for completion
        max_wait = 300  # 5 minutes
        poll_interval = 5
        elapsed = 0
        
        print("Polling for completion...")
        while elapsed < max_wait:
            # Get operation status
            operation = client.operations.get(name=response.name)
            print(f"Status: {operation}")
            
            if hasattr(operation, 'done') and operation.done:
                print("Operation complete!")
                if hasattr(operation, 'response'):
                    print(f"Response: {operation.response}")
                break
            
            time.sleep(poll_interval)
            elapsed += poll_interval
            print(f"Waiting... ({elapsed}s)")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()