import os
import json
import openai
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

class VideoPromptExpander:
    def __init__(self):
        # Try to get OpenAI key from environment or use the one from ProComedian
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            # If not in .env, you'll need to add it
            raise ValueError("OPENAI_API_KEY not found. Please add it to .env file")
        
        openai.api_key = self.api_key
        self.client = openai.OpenAI(api_key=self.api_key)
    
    def expand_prompt_to_sequence(self, original_prompt: str) -> List[Dict[str, str]]:
        """
        Takes a single prompt and expands it into 5 sequential video prompts
        that create a coherent 40-second narrative
        """
        
        system_prompt = """You are a video sequence designer for an AI video generation system.
        Your task is to take a single video prompt and expand it into exactly 5 sequential prompts 
        that will create a coherent 40-second video story (5 segments of 8 seconds each).
        
        Guidelines:
        1. Maintain visual continuity - same characters, setting, lighting style
        2. Create temporal progression - each prompt should flow naturally to the next
        3. Keep consistent visual style and mood throughout
        4. Include specific details about camera movement, angles, and composition
        5. Ensure smooth narrative flow from beginning to end
        6. Each prompt should be self-contained but connected to the others
        7. Use consistent character/object descriptions (e.g., "the same golden retriever")
        
        Return ONLY a JSON array with exactly 5 objects, each containing:
        - "segment": segment number (1-5)
        - "prompt": the detailed video prompt for that segment
        - "transition_note": brief note about how this connects to the next segment
        """
        
        user_prompt = f"""Original prompt: "{original_prompt}"
        
        Create 5 sequential 8-second video prompts that tell a complete story.
        Make sure each prompt maintains visual consistency while advancing the narrative.
        Return as JSON array."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            # Parse the response
            content = response.choices[0].message.content
            
            # Try to extract JSON from the response
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                prompts_data = json.loads(json_match.group())
            else:
                # If no JSON found, try to parse the entire content
                prompts_data = json.loads(content)
            
            # Validate we have 5 prompts
            if len(prompts_data) != 5:
                raise ValueError(f"Expected 5 prompts, got {len(prompts_data)}")
            
            return prompts_data
            
        except Exception as e:
            print(f"Error expanding prompt: {e}")
            # Fallback: create basic sequence
            return self.create_fallback_sequence(original_prompt)
    
    def create_fallback_sequence(self, original_prompt: str) -> List[Dict[str, str]]:
        """
        Creates a basic sequence if AI expansion fails
        """
        return [
            {
                "segment": 1,
                "prompt": f"{original_prompt}, wide establishing shot, beginning of scene",
                "transition_note": "Zoom in to main subject"
            },
            {
                "segment": 2,
                "prompt": f"{original_prompt}, medium shot, action beginning",
                "transition_note": "Action intensifies"
            },
            {
                "segment": 3,
                "prompt": f"{original_prompt}, dynamic camera movement, peak action",
                "transition_note": "Action continues"
            },
            {
                "segment": 4,
                "prompt": f"{original_prompt}, close-up details, continuing action",
                "transition_note": "Winding down"
            },
            {
                "segment": 5,
                "prompt": f"{original_prompt}, wide shot, peaceful conclusion",
                "transition_note": "End scene"
            }
        ]
    
    def format_for_display(self, prompts: List[Dict[str, str]]) -> str:
        """
        Formats the prompts for nice display
        """
        output = []
        for p in prompts:
            output.append(f"Segment {p['segment']}:")
            output.append(f"  Prompt: {p['prompt']}")
            output.append(f"  Transition: {p.get('transition_note', 'N/A')}")
            output.append("")
        return "\n".join(output)

def main():
    """Test the prompt expander"""
    expander = VideoPromptExpander()
    
    test_prompts = [
        "A cat exploring a mysterious garden",
        "A futuristic city at night with flying cars",
        "A chef preparing an elaborate meal",
        "Children playing in a park on a sunny day"
    ]
    
    print("Video Prompt Expander Test")
    print("=" * 60)
    
    for test in test_prompts[:1]:  # Test with first prompt
        print(f"\nOriginal: {test}")
        print("-" * 40)
        
        expanded = expander.expand_prompt_to_sequence(test)
        print(expander.format_for_display(expanded))
        print("\nJSON Output:")
        print(json.dumps(expanded, indent=2))
        break

if __name__ == "__main__":
    main()