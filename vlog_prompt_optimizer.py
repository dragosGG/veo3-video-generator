"""
Vlog-specific prompt optimizer for consistent voice and style
"""

class VlogPromptOptimizer:
    @staticmethod
    def optimize_for_vlog(prompts_list, vlog_style="selfie"):
        """
        Optimize prompts specifically for vlog-style videos with consistent voice
        
        Args:
            prompts_list: List of 5 prompts
            vlog_style: Type of vlog (selfie, documentary, travel, etc.)
        
        Returns:
            List of optimized prompts with voice consistency markers
        """
        
        # Define voice consistency parameters
        voice_params = {
            "narrator": "single consistent male voice throughout",
            "audio_style": "vlog narration with enthusiasm",
            "background": "ambient location sounds, no music",
            "continuity": "continuous monologue as if single take"
        }
        
        optimized = []
        
        for i, prompt in enumerate(prompts_list):
            # Add voice consistency markers to EVERY prompt
            voice_markers = [
                "maintaining identical narrator voice from start",
                f"{voice_params['narrator']}",
                f"{voice_params['audio_style']}",
                "consistent audio levels and tone"
            ]
            
            # For selfie/vlog style, emphasize POV consistency
            if vlog_style == "selfie":
                voice_markers.extend([
                    "selfie stick POV maintained",
                    "vlogger speaking directly to camera",
                    "handheld camera movement"
                ])
            
            # Build optimized prompt
            if i == 0:
                # First segment establishes voice
                optimized_prompt = f"{prompt}, {', '.join(voice_markers)}, establishing narrator voice for entire sequence"
            else:
                # Subsequent segments maintain voice
                optimized_prompt = f"{prompt}, {', '.join(voice_markers)}, EXACTLY matching voice from segment 1, continuing monologue"
            
            # Add technical audio instructions
            optimized_prompt += ", [AUDIO: Keep exact same voice actor/style throughout all segments]"
            
            optimized.append(optimized_prompt)
        
        return optimized
    
    @staticmethod
    def add_audio_bridge_instructions(prompts_list):
        """
        Add instructions for audio bridging between segments
        """
        bridged = []
        
        for i, prompt in enumerate(prompts_list):
            if i == 0:
                bridge = "starting mid-sentence as if continuing from previous thought"
            elif i == len(prompts_list) - 1:
                bridge = "concluding thought but voice continues same tone"
            else:
                bridge = "mid-conversation tone, no audio breaks"
            
            bridged.append(f"{prompt}, [{bridge}]")
        
        return bridged
    
    @staticmethod
    def create_vlog_sequence_instructions(original_prompt):
        """
        Create specific instructions for vlog consistency
        """
        return {
            "master_instructions": {
                "voice": {
                    "type": "single_narrator",
                    "consistency": "CRITICAL - must be identical across all segments",
                    "style": "vlog/documentary narration",
                    "emotion": "enthusiastic but natural",
                    "pacing": "conversational"
                },
                "audio": {
                    "music": "none - ambient only",
                    "effects": "natural location sounds",
                    "levels": "consistent throughout",
                    "transitions": "seamless - no gaps"
                },
                "visual": {
                    "pov": "first-person vlog perspective",
                    "camera": "handheld/selfie stick movement",
                    "framing": "vlogger-centric",
                    "style": "documentary realism"
                }
            },
            "segment_bridges": [
                "Begin mid-thought",
                "Continue narration seamlessly",
                "Maintain energy level",
                "Bridge with 'and then...' or 'so next...'",
                "End with complete thought"
            ],
            "technical_notes": [
                "Request same voice model/actor for all segments",
                "Maintain consistent audio processing",
                "No music changes between segments",
                "Keep microphone distance consistent"
            ]
        }

def optimize_vlog_prompts(expanded_prompts, original_prompt):
    """
    Main function to optimize prompts for vlog consistency
    """
    optimizer = VlogPromptOptimizer()
    
    # Extract just the prompt strings if they're in dict format
    if isinstance(expanded_prompts[0], dict):
        prompt_strings = [p.get('prompt', p) for p in expanded_prompts]
    else:
        prompt_strings = expanded_prompts
    
    # Determine if it's a vlog style
    vlog_keywords = ['vlog', 'selfie', 'exploring', 'touring', 'visiting']
    is_vlog = any(keyword in original_prompt.lower() for keyword in vlog_keywords)
    
    if is_vlog:
        # Apply vlog-specific optimizations
        optimized = optimizer.optimize_for_vlog(prompt_strings, "selfie")
        optimized = optimizer.add_audio_bridge_instructions(optimized)
        
        # Add master instructions
        instructions = optimizer.create_vlog_sequence_instructions(original_prompt)
        
        return {
            "optimized_prompts": optimized,
            "instructions": instructions,
            "type": "vlog_sequence"
        }
    else:
        # Return original prompts with basic consistency markers
        basic_optimized = []
        for i, prompt in enumerate(prompt_strings):
            if i == 0:
                basic_optimized.append(f"{prompt}, establishing consistent voice and audio style for sequence")
            else:
                basic_optimized.append(f"{prompt}, maintaining exact same voice and audio from segment 1")
        
        return {
            "optimized_prompts": basic_optimized,
            "instructions": None,
            "type": "standard_sequence"
        }

if __name__ == "__main__":
    # Test with vlog example
    test_prompts = [
        "Yeti with camera in front of castle",
        "Yeti walking through castle halls",
        "Yeti at castle tower",
        "Yeti in castle courtyard",
        "Yeti leaving castle"
    ]
    
    result = optimize_vlog_prompts(test_prompts, "yeti vlogging in romania")
    
    print("Optimized Vlog Prompts:")
    print("=" * 60)
    for i, prompt in enumerate(result["optimized_prompts"], 1):
        print(f"\nSegment {i}:")
        print(prompt[:200] + "...")
    
    if result["instructions"]:
        print("\n\nVlog Instructions:")
        print(result["instructions"]["master_instructions"]["voice"])