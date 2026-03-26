# AI TV-to-Shorts Bot 🎬

An automated tool to convert full-length TV episodes (MP4) into engagement-optimized YouTube Shorts with smart face-tracking and AI captions.

## Features

- **Smart 9:16 Cropping**: Uses MediaPipe AI to track faces and dynamically crop widescreen video.
- **AI Captions**: Uses OpenAI Whisper to transcribe dialogue and burn "Shorts-style" bold captions into the video.
- **Automatic Moment Detection**: Analyzes dialogue density to find the most interesting clip segments automatically.
- **Easy CLI**: Simple commands to process entire folders or single episodes.

## Prerequisites

1. **Python 3.10+**
2. **FFmpeg**: Required by MoviePy.
   ```bash
   brew install ffmpeg
   ```
3. **ImageMagick** (Optional, for advanced font rendering):
   ```bash
   brew install imagemagick
   ```

## Installation

1. Clone the project.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

To process a video and generate 5 shorts:

```bash
python main.py process path/to/episode.mp4 --num-shorts 5
```

### Options:

- `--num-shorts`: How many shorts to generate (default 5).
- `--duration`: Length of each short in seconds (default 59.0).
- `--whisper-model`: Model size for transcription (`tiny`, `base`, `small`, `medium`, `large`).
- `--output-dir`: Where to save the results.

## Project Structure

- `main.py`: Entry point and CLI logic.
- `src/core/processor.py`: Video cropping and caption rendering logic.
- `src/ai/transcriber.py`: Whisper AI transcription integration.
- `src/utils/helpers.py`: Moment detection algorithms.
