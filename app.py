from flask import Flask, render_template, request, jsonify, send_file
from veo3_rest_generator import Veo3VideoGenerator
from sequence_generator import VideoSequenceGenerator
from prompt_expander_enhanced import EnhancedVideoPromptExpander
import os
from pathlib import Path
import json

app = Flask(__name__)
generator = None
sequence_generator = None
prompt_expander = None

def initialize_generator():
    global generator
    if not generator:
        try:
            generator = Veo3VideoGenerator()
            return True
        except ValueError as e:
            print(f"Error initializing generator: {e}")
            return False
    return True

@app.route('/favicon.ico')
def favicon():
    return '', 204

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_video():
    if not initialize_generator():
        return jsonify({'error': 'API key not configured. Please set GEMINI_API_KEY in .env file'}), 500
    
    data = request.json
    prompt = data.get('prompt', '')
    use_fast = data.get('use_fast', False)
    
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        if use_fast:
            video_path = generator.generate_video_fast(prompt)
        else:
            video_path = generator.generate_video(prompt)
        
        if video_path:
            return jsonify({
                'success': True,
                'video_path': str(video_path),
                'filename': video_path.name
            })
        else:
            return jsonify({'error': 'Failed to generate video'}), 500
    
    except Exception as e:
        import traceback
        error_msg = f"Error in /generate: {e}"
        print(error_msg)
        traceback.print_exc()
        return jsonify({'error': error_msg}), 500

@app.route('/download/<filename>')
def download_video(filename):
    video_path = Path("generated_videos") / filename
    if video_path.exists():
        return send_file(video_path, as_attachment=True)
    else:
        return jsonify({'error': 'File not found'}), 404

@app.route('/videos')
def list_videos():
    video_dir = Path("generated_videos")
    if video_dir.exists():
        videos = [f.name for f in video_dir.iterdir() if f.suffix == '.mp4']
        return jsonify({'videos': videos})
    return jsonify({'videos': []})

@app.route('/expand-prompt', methods=['POST'])
def expand_prompt():
    """Expand a single prompt into 5 sequential prompts using ChatGPT"""
    global prompt_expander
    
    if not prompt_expander:
        try:
            prompt_expander = EnhancedVideoPromptExpander()
        except Exception as e:
            return jsonify({'error': f'Failed to initialize prompt expander: {e}'}), 500
    
    data = request.json
    original_prompt = data.get('prompt', '')
    
    if not original_prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        # Get detailed sequence with consistency tracking
        detailed_sequence = prompt_expander.expand_prompt_to_detailed_sequence(original_prompt)
        
        # Generate the actual prompts
        final_prompts = prompt_expander.generate_consistent_prompts(detailed_sequence)
        
        # Format for frontend
        formatted_segments = []
        for i, segment in enumerate(detailed_sequence["segments"]):
            formatted_segments.append({
                "segment": segment["segment_number"],
                "prompt": final_prompts[i],
                "camera": segment["camera"],
                "action": segment["action"],
                "transition_note": segment["transition"]["to_next"]
            })
        
        return jsonify({
            'success': True,
            'original_prompt': original_prompt,
            'expanded_prompts': formatted_segments,
            'detailed_sequence': detailed_sequence
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate-sequence', methods=['POST'])
def generate_sequence():
    """Generate a complete 40-second video sequence"""
    global sequence_generator
    
    if not sequence_generator:
        try:
            sequence_generator = VideoSequenceGenerator()
        except Exception as e:
            return jsonify({'error': f'Failed to initialize sequence generator: {e}'}), 500
    
    data = request.json
    prompt = data.get('prompt', '')
    sequence_name = data.get('sequence_name', None)
    
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        # This will take a while, so we return immediately
        # In production, you'd want to use a task queue like Celery
        result = sequence_generator.generate_sequence(prompt, sequence_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/sequences')
def list_sequences():
    """List all generated sequences"""
    global sequence_generator
    
    if not sequence_generator:
        sequence_generator = VideoSequenceGenerator()
    
    sequences = sequence_generator.list_sequences()
    return jsonify({'sequences': sequences})

@app.route('/sequence/<sequence_name>')
def get_sequence(sequence_name):
    """Get details of a specific sequence"""
    sequence_path = Path("generated_sequences") / sequence_name / "sequence_info.json"
    
    if sequence_path.exists():
        with open(sequence_path) as f:
            return jsonify(json.load(f))
    else:
        return jsonify({'error': 'Sequence not found'}), 404

@app.route('/download-sequence/<sequence_name>/<filename>')
def download_sequence_video(sequence_name, filename):
    """Download a video from a sequence"""
    video_path = Path("generated_sequences") / sequence_name / filename
    if video_path.exists():
        return send_file(video_path, as_attachment=True, mimetype='video/mp4')
    else:
        return jsonify({'error': 'Video not found'}), 404

@app.route('/generated_sequences/<sequence_name>/')
@app.route('/generated_sequences/<sequence_name>')
def browse_sequence(sequence_name):
    """Browse files in a sequence directory"""
    sequence_dir = Path("generated_sequences") / sequence_name
    
    if not sequence_dir.exists():
        return jsonify({'error': 'Sequence not found'}), 404
    
    files = []
    for file in sequence_dir.iterdir():
        if file.is_file():
            files.append({
                'name': file.name,
                'size': file.stat().st_size,
                'url': f'/download-sequence/{sequence_name}/{file.name}'
            })
    
    # Create a simple HTML page to browse files
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sequence: {sequence_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #667eea; }}
            .file-list {{ list-style: none; padding: 0; }}
            .file-item {{ 
                background: #f8f9fa; 
                padding: 15px; 
                margin: 10px 0; 
                border-radius: 8px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .download-btn {{ 
                background: #667eea; 
                color: white; 
                padding: 8px 16px; 
                text-decoration: none;
                border-radius: 5px;
            }}
            .download-btn:hover {{ background: #764ba2; }}
            video {{ width: 100%; max-width: 600px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <h1>Sequence: {sequence_name}</h1>
        <h2>Videos in this sequence:</h2>
        <ul class="file-list">
    '''
    
    for file in sorted(files, key=lambda x: x['name']):
        size_mb = file['size'] / (1024 * 1024)
        if file['name'].endswith('.mp4'):
            html += f'''
            <li class="file-item">
                <div>
                    <strong>{file['name']}</strong> ({size_mb:.2f} MB)
                    <br>
                    <video controls>
                        <source src="{file['url']}" type="video/mp4">
                    </video>
                </div>
                <a href="{file['url']}" download class="download-btn">Download</a>
            </li>
            '''
        else:
            html += f'''
            <li class="file-item">
                <div>
                    <strong>{file['name']}</strong> ({size_mb:.2f} MB)
                </div>
                <a href="{file['url']}" download class="download-btn">Download</a>
            </li>
            '''
    
    html += '''
        </ul>
        <a href="/" style="color: #667eea;">← Back to Generator</a>
    </body>
    </html>
    '''
    
    return html

@app.route('/generated_sequences/')
def list_all_sequences():
    """List all generated sequences"""
    sequences_dir = Path("generated_sequences")
    
    if not sequences_dir.exists():
        return jsonify({'error': 'No sequences found'}), 404
    
    sequences = []
    for seq_dir in sequences_dir.iterdir():
        if seq_dir.is_dir():
            video_count = len(list(seq_dir.glob("*.mp4")))
            sequences.append({
                'name': seq_dir.name,
                'videos': video_count,
                'url': f'/generated_sequences/{seq_dir.name}/'
            })
    
    # Create HTML list of sequences
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>All Generated Sequences</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #667eea; }
            .seq-list { list-style: none; padding: 0; }
            .seq-item { 
                background: #f8f9fa; 
                padding: 15px; 
                margin: 10px 0; 
                border-radius: 8px;
            }
            a { color: #667eea; text-decoration: none; font-weight: bold; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>All Generated Sequences</h1>
        <ul class="seq-list">
    '''
    
    for seq in sequences:
        html += f'''
        <li class="seq-item">
            <a href="{seq['url']}">{seq['name']}</a>
            <br>
            <small>{seq['videos']} videos</small>
        </li>
        '''
    
    html += '''
        </ul>
        <a href="/">← Back to Generator</a>
    </body>
    </html>
    '''
    
    return html

if __name__ == '__main__':
    print("Starting Veo 3 Video Generation App...")
    print("Make sure you have set GEMINI_API_KEY in your .env file")
    
    # Get port from environment (for deployment) or use 8081
    port = int(os.environ.get('PORT', 8081))
    
    # Check if running in production
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    
    print(f"Access the app at http://localhost:{port}")
    app.run(debug=debug_mode, port=port, host='0.0.0.0')