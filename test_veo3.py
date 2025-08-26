#!/usr/bin/env python3
"""
Test script for Veo 3 video generation
"""

from veo3_generator import Veo3VideoGenerator
import sys

def test_generation():
    try:
        print("Initializing Veo 3 Generator...")
        generator = Veo3VideoGenerator()
        
        # Test prompt
        test_prompt = "A serene sunset over calm ocean waters with gentle waves"
        
        print(f"\nTesting with prompt: '{test_prompt}'")
        print("-" * 50)
        
        # Generate video
        video_path = generator.generate_video(test_prompt)
        
        if video_path:
            print(f"\n✓ Success! Video generated at: {video_path}")
            return True
        else:
            print("\n✗ Failed to generate video")
            return False
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nPossible issues:")
        print("1. API key may not have access to Veo 3 (requires paid plan)")
        print("2. Veo 3 may be in limited preview")
        print("3. Check if your account has proper permissions")
        return False

if __name__ == "__main__":
    success = test_generation()
    sys.exit(0 if success else 1)