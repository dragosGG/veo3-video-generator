# Veo 3 Video Generation App

A simple local application to test Google's Veo 3 video generation capabilities.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get your Gemini API key:**
   - Go to [Google AI Studio](https://aistudio.google.com/apikey)
   - Create an API key
   - Note: You need a paid plan ($250/month) or special access for Veo 3

3. **Configure API key:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

## Usage

### Command Line Interface
```bash
python veo3_generator.py
```

### Web Interface
```bash
python app.py
# Open http://localhost:5000 in your browser
```

## Features

- **Text-to-Video Generation**: Create 8-second 720p videos from text prompts
- **Native Audio**: Videos include AI-generated synchronized audio
- **Web Interface**: Simple UI for easy video generation
- **Batch Processing**: Generate multiple videos with different prompts
- **Download Manager**: Save and manage generated videos

## Prompt Tips

Good prompts should include:
- **Subject**: What you want in the video (e.g., "golden retriever", "sunset")
- **Action**: What's happening (e.g., "running", "waves crashing")
- **Style**: Creative direction (e.g., "cinematic", "slow motion", "aerial view")
- **Camera**: Shot type (e.g., "close-up", "wide shot", "tracking shot")

### Example Prompts
- "Cinematic shot of a sunset over mountains with dramatic lighting"
- "Aerial view of waves crashing on a tropical beach at golden hour"
- "Close-up macro shot of water droplets falling on a leaf"
- "Time-lapse of clouds moving over a city skyline"

## Pricing

- **Veo 3**: $0.75 per second (video + audio)
- **Veo 3 Fast**: $0.40 per second (coming soon)
- Each video is 8 seconds = ~$6 per video

## Limitations

- Maximum 10 API requests per minute
- Videos are 8 seconds, 720p resolution
- Requires US-based account for some features
- Safety filters may block certain content

## API Response Format

The generator handles:
- Asynchronous video generation
- Base64 decoding of video data
- Automatic file naming and storage
- Error handling and retries