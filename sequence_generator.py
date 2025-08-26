import os
import time
import json
from pathlib import Path
from typing import List, Dict, Optional
from veo3_rest_generator import Veo3VideoGenerator
from prompt_expander_enhanced import EnhancedVideoPromptExpander
from vlog_prompt_optimizer import optimize_vlog_prompts
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

class VideoSequenceGenerator:
    def __init__(self):
        self.veo_generator = Veo3VideoGenerator()
        self.prompt_expander = EnhancedVideoPromptExpander()
        self.sequences_dir = Path("generated_sequences")
        self.sequences_dir.mkdir(exist_ok=True)
    
    def generate_sequence(self, original_prompt: str, sequence_name: Optional[str] = None) -> Dict:
        """
        Generate a complete video sequence from a single prompt
        
        Returns:
            Dict containing sequence info and generated video paths
        """
        print(f"\n{'='*60}")
        print(f"Starting Video Sequence Generation")
        print(f"Original Prompt: {original_prompt}")
        print(f"{'='*60}\n")
        
        # Generate timestamp for this sequence
        timestamp = int(time.time())
        if not sequence_name:
            sequence_name = f"sequence_{timestamp}"
        
        # Create sequence directory
        sequence_path = self.sequences_dir / sequence_name
        sequence_path.mkdir(exist_ok=True)
        
        result = {
            "sequence_name": sequence_name,
            "original_prompt": original_prompt,
            "timestamp": timestamp,
            "segments": [],
            "status": "processing",
            "total_duration": 0,
            "videos": []
        }
        
        try:
            # Step 1: Expand the prompt using ChatGPT with detailed consistency
            print("Step 1: Expanding prompt with AI (detailed consistency mode)...")
            detailed_sequence = self.prompt_expander.expand_prompt_to_detailed_sequence(original_prompt)
            
            # Generate the actual prompts from detailed sequence
            expanded_prompts = self.prompt_expander.generate_consistent_prompts(detailed_sequence)
            
            # Optimize for vlog/voice consistency if applicable
            optimization_result = optimize_vlog_prompts(expanded_prompts, original_prompt)
            if optimization_result["type"] == "vlog_sequence":
                print("Detected vlog style - applying voice consistency optimization...")
                expanded_prompts = optimization_result["optimized_prompts"]
            
            # Save the detailed sequence and prompts
            prompts_file = sequence_path / "prompts.json"
            with open(prompts_file, 'w') as f:
                json.dump({
                    "original": original_prompt,
                    "detailed_sequence": detailed_sequence,
                    "expanded_prompts": expanded_prompts,
                    "timestamp": timestamp
                }, f, indent=2)
            
            print(f"\nExpanded into {len(expanded_prompts)} segments:")
            for i, prompt in enumerate(expanded_prompts, 1):
                print(f"  Segment {i}: {prompt[:80]}...")
            
            result["segments"] = detailed_sequence.get("segments", [])
            
            # Step 2: Generate videos for each segment
            print(f"\nStep 2: Generating {len(expanded_prompts)} videos...")
            print("Note: This will take several minutes. Each video takes 30-60 seconds.\n")
            
            # Sequential generation (to avoid rate limits)
            for i, prompt in enumerate(expanded_prompts, 1):
                print(f"\nGenerating Segment {i}/{len(expanded_prompts)}...")
                print(f"Prompt: {prompt[:100]}...")
                
                # Generate video filename
                video_filename = f"{sequence_name}_segment_{i:02d}.mp4"
                
                try:
                    # Generate the video using the prompt string
                    video_path = self.veo_generator.generate_video(
                        prompt,
                        output_filename=video_filename
                    )
                    
                    if video_path:
                        # Move to sequence directory
                        final_path = sequence_path / video_filename
                        if video_path != final_path:
                            video_path.rename(final_path)
                        
                        result["videos"].append({
                            "segment": i,
                            "prompt": prompt,
                            "path": str(final_path),
                            "filename": video_filename,
                            "status": "completed"
                        })
                        print(f"✓ Segment {i} completed: {video_filename}")
                    else:
                        result["videos"].append({
                            "segment": i,
                            "prompt": prompt,
                            "status": "failed",
                            "error": "Generation failed"
                        })
                        print(f"✗ Segment {i} failed")
                    
                    # Add delay to avoid rate limits (2 requests per minute)
                    if i < len(expanded_prompts):
                        print("Waiting 30 seconds before next video (rate limit)...")
                        time.sleep(30)
                        
                except Exception as e:
                    print(f"Error generating segment {i}: {e}")
                    result["videos"].append({
                        "segment": i,
                        "prompt": prompt,
                        "status": "failed",
                        "error": str(e)
                    })
            
            # Calculate success
            successful_videos = [v for v in result["videos"] if v.get("status") == "completed"]
            result["total_duration"] = len(successful_videos) * 8  # Each video is 8 seconds
            result["status"] = "completed" if successful_videos else "failed"
            
            # Save final result
            result_file = sequence_path / "sequence_info.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2)
            
            print(f"\n{'='*60}")
            print(f"Sequence Generation Complete!")
            print(f"Successfully generated: {len(successful_videos)}/{len(expanded_prompts)} videos")
            print(f"Total duration: {result['total_duration']} seconds")
            print(f"Sequence saved to: {sequence_path}")
            print(f"{'='*60}\n")
            
        except Exception as e:
            print(f"Error in sequence generation: {e}")
            result["status"] = "error"
            result["error"] = str(e)
        
        return result
    
    def list_sequences(self) -> List[Dict]:
        """List all generated sequences"""
        sequences = []
        for seq_dir in self.sequences_dir.iterdir():
            if seq_dir.is_dir():
                info_file = seq_dir / "sequence_info.json"
                if info_file.exists():
                    with open(info_file) as f:
                        sequences.append(json.load(f))
        return sorted(sequences, key=lambda x: x.get("timestamp", 0), reverse=True)

def main():
    """Test the sequence generator"""
    generator = VideoSequenceGenerator()
    
    print("Video Sequence Generator")
    print("=" * 60)
    print("\nThis will create a 40-second video sequence from a single prompt.")
    print("It uses ChatGPT to expand your prompt into 5 connected scenes.")
    print("\nExample prompts:")
    print("1. A day in the life of a coffee shop")
    print("2. A spaceship exploring an alien planet")
    print("3. A chef preparing a gourmet meal")
    print("4. A cat's adventure in the city")
    
    prompt = input("\nEnter your prompt (or number for example): ").strip()
    
    examples = [
        "A day in the life of a coffee shop",
        "A spaceship exploring an alien planet", 
        "A chef preparing a gourmet meal",
        "A cat's adventure in the city"
    ]
    
    if prompt.isdigit() and 1 <= int(prompt) <= len(examples):
        prompt = examples[int(prompt) - 1]
    
    print(f"\nGenerating sequence for: {prompt}")
    confirm = input("This will use 5 of your 10 daily free videos. Continue? (y/n): ")
    
    if confirm.lower() == 'y':
        result = generator.generate_sequence(prompt)
        print("\nSequence generation complete!")
        print(json.dumps(result, indent=2))
    else:
        print("Cancelled.")

if __name__ == "__main__":
    main()