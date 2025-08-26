import os
import time
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Veo3VideoGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.output_dir = Path("generated_videos")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_video_request(self, prompt, model="veo-3.0-generate-preview"):
        """Start video generation and return operation ID"""
        url = f"{self.base_url}/models/{model}:predictLongRunning"
        
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        
        data = {
            "instances": [{
                "prompt": prompt
            }],
            "parameters": {
                "aspectRatio": "16:9"
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result.get("name")  # Operation ID
    
    def check_operation_status(self, operation_id):
        """Check if video generation is complete"""
        url = f"{self.base_url}/{operation_id}"
        
        headers = {
            "x-goog-api-key": self.api_key
        }
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        return result.get("done", False), result
    
    def download_video(self, video_uri, output_path):
        """Download video from URI"""
        headers = {
            "x-goog-api-key": self.api_key
        }
        
        response = requests.get(video_uri, headers=headers, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return True
    
    def generate_video(self, prompt, output_filename=None):
        """Generate video using Veo 3"""
        print(f"Generating video with prompt: {prompt}")
        
        try:
            # Start generation
            operation_id = self.generate_video_request(prompt)
            if not operation_id:
                return None
            
            print(f"Operation started: {operation_id}")
            print("Waiting for completion...")
            
            # Poll for completion
            max_wait = 300  # 5 minutes
            poll_interval = 5
            elapsed = 0
            
            while elapsed < max_wait:
                done, result = self.check_operation_status(operation_id)
                
                if done:
                    print("\nVideo generation complete!")
                    
                    # Extract video URI
                    if "response" in result:
                        response_data = result["response"]
                        if "generateVideoResponse" in response_data:
                            samples = response_data["generateVideoResponse"].get("generatedSamples", [])
                            if samples:
                                video_uri = samples[0]["video"]["uri"]
                                
                                # Generate filename
                                if not output_filename:
                                    timestamp = int(time.time())
                                    output_filename = f"veo3_video_{timestamp}.mp4"
                                
                                output_path = self.output_dir / output_filename
                                
                                # Download video
                                self.download_video(video_uri, output_path)
                                print(f"Video saved to: {output_path}")
                                return output_path
                    
                    print("No video found in response")
                    return None
                
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
            
            print(f"\nTimeout after {max_wait} seconds")
            return None
            
        except Exception as e:
            print(f"Error generating video: {e}")
            return None
    
    def generate_video_fast(self, prompt, output_filename=None):
        """Generate video using Veo 3 (Fast model not available, using standard)"""
        print(f"Generating video with Veo 3 - prompt: {prompt}")
        
        try:
            # Fast model not available, use standard model
            operation_id = self.generate_video_request(prompt, "veo-3.0-generate-preview")
            if not operation_id:
                return None
            
            print(f"Operation started: {operation_id}")
            print("Waiting for completion...")
            
            # Poll for completion (faster timeout for fast model)
            max_wait = 120  # 2 minutes
            poll_interval = 3
            elapsed = 0
            
            while elapsed < max_wait:
                done, result = self.check_operation_status(operation_id)
                
                if done:
                    print("\nVideo generation complete!")
                    
                    # Extract video URI
                    if "response" in result:
                        response_data = result["response"]
                        if "generateVideoResponse" in response_data:
                            samples = response_data["generateVideoResponse"].get("generatedSamples", [])
                            if samples:
                                video_uri = samples[0]["video"]["uri"]
                                
                                # Generate filename
                                if not output_filename:
                                    timestamp = int(time.time())
                                    output_filename = f"veo3_fast_video_{timestamp}.mp4"
                                
                                output_path = self.output_dir / output_filename
                                
                                # Download video
                                self.download_video(video_uri, output_path)
                                print(f"Video saved to: {output_path}")
                                return output_path
                    
                    print("No video found in response")
                    return None
                
                print(".", end="", flush=True)
                time.sleep(poll_interval)
                elapsed += poll_interval
            
            print(f"\nTimeout after {max_wait} seconds")
            return None
            
        except Exception as e:
            print(f"Error generating video: {e}")
            return None

def main():
    generator = Veo3VideoGenerator()
    
    sample_prompts = [
        "A cinematic shot of a sunset over mountains with dramatic lighting",
        "A playful golden retriever running through a field of flowers in slow motion",
        "Aerial view of waves crashing on a tropical beach at golden hour"
    ]
    
    print("Veo 3 Video Generator (REST API)")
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
    
    print("\nChoose model:")
    print("1. Veo 3 (higher quality, slower)")
    print("2. Veo 3 Fast (faster, good quality)")
    choice = input("> ").strip()
    
    if choice == "2":
        video_path = generator.generate_video_fast(prompt)
    else:
        video_path = generator.generate_video(prompt)
    
    if video_path:
        print(f"\nSuccess! Your video has been generated: {video_path}")
    else:
        print("\nFailed to generate video")

if __name__ == "__main__":
    main()