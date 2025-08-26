import os
import json
import openai
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class EnhancedVideoPromptExpander:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found. Please add it to .env file")
        
        openai.api_key = self.api_key
        self.client = openai.OpenAI(api_key=self.api_key)
    
    def expand_prompt_to_detailed_sequence(self, original_prompt: str) -> Dict[str, Any]:
        """
        Takes a single prompt and expands it into 5 highly detailed, consistent video prompts
        Returns a comprehensive JSON structure with all visual elements tracked
        """
        
        system_prompt = """You are an expert video sequence designer for AI video generation.
        Your task is to take a single video prompt and expand it into exactly 5 sequential, highly detailed prompts.
        
        CRITICAL REQUIREMENTS:
        1. Maintain ABSOLUTE consistency across all segments for:
           - Character appearances (exact clothing, colors, features)
           - Environment details (lighting, weather, time of day)
           - Object descriptions (colors, sizes, positions)
           - Camera style and quality
        
        2. Create a detailed JSON structure with these exact fields for EACH segment:
        
        {
          "sequence_metadata": {
            "title": "Sequence title",
            "total_duration": 40,
            "segments": 5,
            "style": "cinematic/realistic/animated/etc",
            "mood": "overall mood",
            "color_palette": ["hex1", "hex2", "hex3"],
            "lighting": "consistent lighting description",
            "time_of_day": "morning/afternoon/evening/night",
            "weather": "weather conditions",
            "location": "specific location details"
          },
          "consistent_elements": {
            "main_character": {
              "type": "human/animal/object",
              "appearance": "detailed physical description",
              "clothing": "exact clothing details",
              "colors": "specific colors used",
              "distinguishing_features": ["feature1", "feature2"]
            },
            "supporting_characters": [],
            "key_objects": [
              {
                "name": "object name",
                "description": "detailed description",
                "color": "specific color",
                "size": "relative size"
              }
            ],
            "environment": {
              "setting": "detailed setting",
              "background_elements": ["element1", "element2"],
              "foreground_elements": ["element1", "element2"],
              "textures": ["texture1", "texture2"]
            }
          },
          "segments": [
            {
              "segment_number": 1,
              "duration": 8,
              "prompt": "Complete detailed prompt for segment 1",
              "camera": {
                "shot_type": "wide/medium/close-up/extreme close-up",
                "movement": "static/pan/zoom/tracking",
                "angle": "eye-level/low/high/dutch",
                "focus": "what to focus on"
              },
              "action": "specific action happening",
              "audio_notes": "specific audio description for consistency",
              "voice_characteristics": {
                "tone": "voice tone (deep/high/medium)",
                "accent": "accent type if any",
                "speed": "speaking pace",
                "style": "narration style"
              },
              "transition": {
                "to_next": "how this connects to segment 2",
                "type": "cut/fade/wipe/match-cut"
              },
              "key_elements_visible": ["element1", "element2"],
              "lighting_details": "specific lighting for this shot",
              "emotional_tone": "emotional context"
            }
            // ... segments 2-5 with same structure
          ]
        }
        
        3. Each prompt must explicitly reference consistent elements using EXACT same descriptors
        4. Include specific technical details: resolution hints, depth of field, color grading
        5. Ensure temporal progression while maintaining visual continuity
        
        Return ONLY valid JSON, no additional text."""
        
        user_prompt = f"""Original prompt: "{original_prompt}"
        
        Create 5 sequential 8-second video segments with EXTREME attention to consistency.
        Every visual element must be tracked and maintained across all segments.
        Return as detailed JSON with all fields populated."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=3000
            )
            
            content = response.choices[0].message.content
            
            # Parse JSON response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                detailed_sequence = json.loads(json_match.group())
            else:
                detailed_sequence = json.loads(content)
            
            # Validate structure
            if "segments" not in detailed_sequence or len(detailed_sequence["segments"]) != 5:
                raise ValueError("Invalid sequence structure")
            
            return detailed_sequence
            
        except Exception as e:
            print(f"Error expanding prompt: {e}")
            return self.create_detailed_fallback(original_prompt)
    
    def create_detailed_fallback(self, original_prompt: str) -> Dict[str, Any]:
        """Creates a detailed fallback structure if AI fails"""
        return {
            "sequence_metadata": {
                "title": f"Sequence: {original_prompt[:50]}",
                "total_duration": 40,
                "segments": 5,
                "style": "cinematic realistic",
                "mood": "engaging",
                "color_palette": ["#4A90E2", "#7B68EE", "#FF6B6B"],
                "lighting": "natural daylight, soft shadows",
                "time_of_day": "afternoon",
                "weather": "clear",
                "location": "unspecified"
            },
            "consistent_elements": {
                "main_character": {
                    "type": "subject",
                    "appearance": "as described in prompt",
                    "clothing": "consistent throughout",
                    "colors": "natural colors",
                    "distinguishing_features": ["main subject of video"]
                },
                "environment": {
                    "setting": original_prompt,
                    "background_elements": ["natural environment"],
                    "foreground_elements": ["main action"],
                    "textures": ["realistic textures"]
                }
            },
            "segments": [
                {
                    "segment_number": i,
                    "duration": 8,
                    "prompt": f"{original_prompt} - Part {i}: {'Establishing shot' if i==1 else 'Action continues' if i<5 else 'Conclusion'}. Maintain exact same visual style, lighting, and all character/object appearances from previous segments.",
                    "camera": {
                        "shot_type": ["wide", "medium", "medium", "close-up", "wide"][i-1],
                        "movement": ["static", "slow pan", "tracking", "slow zoom", "pull back"][i-1],
                        "angle": "eye-level",
                        "focus": "main subject"
                    },
                    "action": f"Segment {i} action",
                    "audio_notes": "ambient sound",
                    "transition": {
                        "to_next": "smooth continuation" if i < 5 else "end",
                        "type": "cut"
                    },
                    "key_elements_visible": ["main subject", "environment"],
                    "lighting_details": "consistent natural lighting",
                    "emotional_tone": "engaging"
                }
                for i in range(1, 6)
            ]
        }
    
    def generate_consistent_prompts(self, detailed_sequence: Dict[str, Any]) -> List[str]:
        """
        Generates the actual prompts for Veo 3 from the detailed sequence
        Each prompt explicitly includes all consistent elements
        """
        prompts = []
        metadata = detailed_sequence["sequence_metadata"]
        consistent = detailed_sequence["consistent_elements"]
        
        for segment in detailed_sequence["segments"]:
            # Build comprehensive prompt with all consistent details
            prompt_parts = []
            
            # Camera and shot setup
            camera = segment["camera"]
            prompt_parts.append(f"{camera['shot_type']} shot, {camera['angle']} angle")
            
            # Main action with consistent character details
            if "main_character" in consistent:
                char = consistent["main_character"]
                prompt_parts.append(f"{char['appearance']} wearing {char['clothing']}")
            
            # The specific action for this segment
            prompt_parts.append(segment["prompt"])
            
            # Environment consistency
            env = consistent["environment"]
            prompt_parts.append(f"in {env['setting']}")
            
            # Lighting and style consistency
            prompt_parts.append(f"{metadata['lighting']}, {metadata['style']} style")
            prompt_parts.append(f"{metadata['time_of_day']} lighting")
            
            # Camera movement
            if camera['movement'] != 'static':
                prompt_parts.append(f"camera {camera['movement']}")
            
            # Audio consistency - CRITICAL for voice matching
            if "voice_characteristics" in segment:
                voice = segment["voice_characteristics"]
                prompt_parts.append(f"with {voice.get('tone', 'consistent')} voice narration")
                prompt_parts.append(f"{voice.get('style', 'documentary')} style audio")
            
            # Add explicit audio continuity instruction
            if segment["segment_number"] > 1:
                prompt_parts.append("maintaining EXACT same voice and audio style from previous segment")
            
            # Color and mood
            prompt_parts.append(f"{metadata['mood']} mood")
            
            # Join all parts into cohesive prompt
            full_prompt = ", ".join(prompt_parts)
            
            # Add consistency reminder
            if segment["segment_number"] > 1:
                full_prompt += f". EXACTLY matching the visual style, colors, character appearance, and environment from segment {segment['segment_number']-1}"
            
            prompts.append(full_prompt)
        
        return prompts
    
    def format_for_display(self, detailed_sequence: Dict[str, Any]) -> str:
        """Formats the detailed sequence for nice display"""
        output = []
        output.append(f"Title: {detailed_sequence['sequence_metadata']['title']}")
        output.append(f"Style: {detailed_sequence['sequence_metadata']['style']}")
        output.append(f"Duration: {detailed_sequence['sequence_metadata']['total_duration']}s")
        output.append("")
        
        for segment in detailed_sequence["segments"]:
            output.append(f"Segment {segment['segment_number']}:")
            output.append(f"  Prompt: {segment['prompt'][:100]}...")
            output.append(f"  Camera: {segment['camera']['shot_type']} - {segment['camera']['movement']}")
            output.append(f"  Action: {segment['action']}")
            output.append("")
        
        return "\n".join(output)

def main():
    """Test the enhanced prompt expander"""
    expander = EnhancedVideoPromptExpander()
    
    test_prompt = "A golden retriever playing in a park"
    
    print("Enhanced Video Prompt Expander")
    print("=" * 60)
    print(f"Original: {test_prompt}")
    print("-" * 40)
    
    # Generate detailed sequence
    detailed_sequence = expander.expand_prompt_to_detailed_sequence(test_prompt)
    
    # Display formatted version
    print(expander.format_for_display(detailed_sequence))
    
    # Generate actual prompts
    prompts = expander.generate_consistent_prompts(detailed_sequence)
    print("\nGenerated Prompts for Veo 3:")
    for i, prompt in enumerate(prompts, 1):
        print(f"\n{i}. {prompt}")
    
    # Save to file
    with open("sequence_details.json", "w") as f:
        json.dump({
            "original": test_prompt,
            "detailed_sequence": detailed_sequence,
            "final_prompts": prompts
        }, f, indent=2)
    
    print("\nFull details saved to sequence_details.json")

if __name__ == "__main__":
    main()