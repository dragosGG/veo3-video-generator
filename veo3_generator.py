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
            
            print(f"Downloading video...")
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"Video saved to: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error downloading video: {e}")
            return False
    
    def generate_video(self, prompt, output_filename=None):
        """
        Generate a video using Veo 3 model
        
        Args:
            prompt: Text description of the video to generate
            output_filename: Optional custom filename for the output
        
        Returns:
            Path to the generated video file
        """
        print(f"Generating video with prompt: {prompt}")
        
        try:
            operation = self.client.models.generate_videos(
                model="models/veo-3.0-generate-preview",
                prompt=prompt
            )
            
            print(f"Operation started: {operation.name}")
            print("Waiting for video generation to complete...")
            
            max_wait = 600
            poll_interval = 5
            elapsed = 0
            
            while elapsed < max_wait:
                if operation.done:
                    print("\nVideo generation complete!")
                    break
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
                operation = self.client.operations.get(operation)
            
            if not operation.done:
                print(f"\nTimeout after {max_wait} seconds")
                return None
            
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
                            return None
                    else:
                        print("No video URI found in response")
            
            print("No video was generated")
            return None
                
        except Exception as e:
            print(f"Error generating video: {e}")
            return None
    
    def generate_video_fast(self, prompt, output_filename=None):
        """
        Generate a video using Veo 3 Fast model
        
        Args:
            prompt: Text description of the video to generate
            output_filename: Optional custom filename for the output
        
        Returns:
            Path to the generated video file
        """
        print(f"Generating video with Veo 3 Fast - prompt: {prompt}")
        
        try:
            operation = self.client.models.generate_videos(
                model="models/veo-3.0-fast-generate-preview",
                prompt=prompt
            )
            
            print(f"Operation started: {operation.name}")
            print("Waiting for video generation to complete...")
            
            max_wait = 300  # Faster model
            poll_interval = 3
            elapsed = 0
            
            while elapsed < max_wait:
                if operation.done:
                    print("\nVideo generation complete!")
                    break
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
                operation = self.client.operations.get(operation)
            
            if not operation.done:
                print(f"\nTimeout after {max_wait} seconds")
                return None
            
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
                            output_filename = f"veo3_fast_video_{timestamp}.mp4"
                        
                        output_path = self.output_dir / output_filename
                        
                        # Download the video
                        if self.download_video_from_uri(video_uri, output_path):
                            return output_path
                        else:
                            return None
                    else:
                        print("No video URI found in response")
            
            print("No video was generated")
            return None
                
        except Exception as e:
            print(f"Error generating video: {e}")
            return None

def main():
    generator = Veo3VideoGenerator()
    
    sample_prompts = [
        "A cinematic shot of a sunset over mountains with dramatic lighting",
        "A playful golden retriever running through a field of flowers in slow motion",
        "Aerial view of waves crashing on a tropical beach at golden hour",
        "A time-lapse of clouds moving over a city skyline",
        "Close-up macro shot of water droplets falling on a leaf"
    ]
    
    print("Veo 3 Video Generator")
    print("=" * 50)
    print("\nSample prompts:")
    for i, prompt in enumerate(sample_prompts, 1):
        print(f"{i}. {prompt}")
    
    print("\nEnter a number to use a sample prompt, or type your own:")
    user_input = input("> ").strip()
    
    if user_input.isdigit() and 1 <= int(user_input) <= len(sample_prompts):
        prompt = sample_prompts[int(user_input) - 1]
    else:
        prompt = user_input
    
    video_path = generator.generate_video(prompt)
    
    if video_path:
        print(f"\nSuccess! Your video has been generated: {video_path}")
    else:
        print("\nFailed to generate video")

if __name__ == "__main__":
    main()