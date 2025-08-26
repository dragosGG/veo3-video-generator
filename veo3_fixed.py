#!/usr/bin/env python3
"""
Fixed Veo 3 video generator
"""

import os
import time
import base64
from pathlib import Path
from google import genai
from dotenv import load_dotenv

load_dotenv()

class Veo3VideoGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=api_key)
        self.output_dir = Path("generated_videos")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_video(self, prompt, output_filename=None, model="veo-3.0-generate-preview"):
        """
        Generate a video using Veo 3 model
        
        Args:
            prompt: Text description of the video to generate
            output_filename: Optional custom filename for the output
            model: Model to use (veo-3.0-generate-preview or veo-3.0-fast-generate-preview)
        
        Returns:
            Path to the generated video file
        """
        print(f"Generating video with prompt: {prompt}")
        print(f"Using model: {model}")
        
        try:
            # Start video generation
            operation = self.client.models.generate_videos(
                model=f"models/{model}",
                prompt=prompt
            )
            
            print(f"Operation started: {operation.name}")
            print("Waiting for video generation to complete...")
            
            # Poll for completion
            max_wait = 600  # 10 minutes
            poll_interval = 5
            elapsed = 0
            
            while elapsed < max_wait:
                # The operation object itself updates when polled
                if operation.done:
                    print("\nVideo generation complete!")
                    break
                
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
                
                # Refresh operation status by passing the operation object itself
                operation = self.client.operations.get(operation)
            
            if not operation.done:
                print(f"\nTimeout after {max_wait} seconds")
                return None
            
            # Check for errors
            if operation.error:
                print(f"Error: {operation.error}")
                return None
            
            # Extract video
            if operation.response and hasattr(operation.response, 'videos'):
                videos = operation.response.videos
                if videos and len(videos) > 0:
                    video = videos[0]
                    
                    if not output_filename:
                        timestamp = int(time.time())
                        output_filename = f"veo3_video_{timestamp}.mp4"
                    
                    output_path = self.output_dir / output_filename
                    
                    # Decode and save video
                    if hasattr(video, 'video_data'):
                        video_data = base64.b64decode(video.video_data)
                    elif hasattr(video, 'data'):
                        video_data = base64.b64decode(video.data)
                    else:
                        # Try to access the raw video bytes
                        video_data = video
                    
                    with open(output_path, 'wb') as f:
                        f.write(video_data)
                    
                    print(f"Video saved to: {output_path}")
                    return output_path
            
            print("No video was generated in the response")
            print(f"Response structure: {operation.response}")
            return None
                
        except Exception as e:
            print(f"Error generating video: {e}")
            import traceback
            traceback.print_exc()
            return None

def main():
    generator = Veo3VideoGenerator()
    
    # Test prompts
    prompts = [
        "A tranquil zen garden with cherry blossoms falling",
        "Ocean waves gently rolling onto a sandy beach at sunset",
        "Northern lights dancing across a starry night sky"
    ]
    
    print("Veo 3 Video Generator Test")
    print("=" * 50)
    
    for i, prompt in enumerate(prompts, 1):
        print(f"\nTest {i}: {prompt}")
        video_path = generator.generate_video(prompt)
        
        if video_path:
            print(f"✓ Success! Video saved to: {video_path}")
        else:
            print("✗ Failed to generate video")
        
        if i < len(prompts):
            print("\nWaiting before next request...")
            time.sleep(10)

if __name__ == "__main__":
    main()