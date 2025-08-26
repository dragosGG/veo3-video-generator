#!/usr/bin/env python3
"""
Test Veo 2 as an alternative
"""

import os
from google import genai
from dotenv import load_dotenv
import time
import base64
from pathlib import Path

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)

print("Testing Veo 2.0 video generation...")
print("-" * 50)

try:
    prompt = "A beautiful sunset over the ocean"
    print(f"Prompt: {prompt}")
    
    # Try Veo 2.0
    operation = client.models.generate_videos(
        model="models/veo-2.0-generate-001",
        prompt=prompt
    )
    
    print("Waiting for video generation...")
    while not operation.done():
        print(".", end="", flush=True)
        time.sleep(2)
    
    print("\nVideo generation complete!")
    
    result = operation.result()
    if result and result.generated_videos:
        video = result.generated_videos[0]
        
        # Save video
        output_dir = Path("generated_videos")
        output_dir.mkdir(exist_ok=True)
        
        output_path = output_dir / "veo2_test.mp4"
        video_data = base64.b64decode(video.video_data)
        
        with open(output_path, 'wb') as f:
            f.write(video_data)
        
        print(f"✓ Success! Video saved to: {output_path}")
    else:
        print("✗ No video was generated")
        
except Exception as e:
    print(f"\n✗ Error: {e}")
    print("\nNote: Veo models require:")
    print("- Paid Gemini API plan")
    print("- Sufficient quota allocation")
    print("- Access approval (for some models)")