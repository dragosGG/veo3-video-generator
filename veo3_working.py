#!/usr/bin/env python3
"""
Working Veo 3 video generator with URI download support
"""

import os
import time
import requests
from pathlib import Path
from google import genai
from dotenv import load_dotenv

load_dotenv()

class Veo3VideoGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
        self.output_dir = Path("generated_videos")
        self.output_dir.mkdir(exist_ok=True)
    
    def download_video_from_uri(self, uri, output_path):
        """Download video from Google's URI"""
        try:
            # Add API key to the URI for authentication
            if '?' in uri:
                download_url = f"{uri}&key={self.api_key}"
            else:
                download_url = f"{uri}?key={self.api_key}"
            
            print(f"Downloading video from URI...")
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"Video downloaded successfully to: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error downloading video: {e}")
            return False
    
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
                if operation.done:
                    print("\nVideo generation complete!")
                    break
                
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
                
                # Refresh operation status
                operation = self.client.operations.get(operation)
            
            if not operation.done:
                print(f"\nTimeout after {max_wait} seconds")
                return None
            
            # Check for errors
            if operation.error:
                print(f"Error: {operation.error}")
                return None
            
            # Extract video URI
            if operation.response and hasattr(operation.response, 'generated_videos'):
                videos = operation.response.generated_videos
                if videos and len(videos) > 0:
                    video = videos[0]
                    
                    # Get the video URI
                    video_uri = None
                    if hasattr(video, 'video') and hasattr(video.video, 'uri'):
                        video_uri = video.video.uri
                    elif hasattr(video, 'uri'):
                        video_uri = video.uri
                    
                    if video_uri:
                        if not output_filename:
                            timestamp = int(time.time())
                            output_filename = f"veo3_video_{timestamp}.mp4"
                        
                        output_path = self.output_dir / output_filename
                        
                        # Download the video
                        if self.download_video_from_uri(video_uri, output_path):
                            return output_path
                        else:
                            print("Failed to download video")
                            return None
                    else:
                        print("No video URI found in response")
                        print(f"Video object: {video}")
            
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
    
    # Test with a simple prompt
    test_prompt = "A peaceful sunrise over a calm lake with mist"
    
    print("Veo 3 Video Generator Test")
    print("=" * 50)
    print(f"Generating video for: {test_prompt}")
    
    video_path = generator.generate_video(test_prompt)
    
    if video_path:
        print(f"\n✓ Success! Video saved to: {video_path}")
        print(f"You can now play the video at: {video_path.absolute()}")
    else:
        print("\n✗ Failed to generate video")

if __name__ == "__main__":
    main()