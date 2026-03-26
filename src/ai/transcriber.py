import whisper
import os

class Transcriber:
    def __init__(self, model_name="base"):
        self.model = whisper.load_model(model_name)

    def transcribe(self, audio_path):
        """Transcribe an audio file and return word-level timestamps."""
        result = self.model.transcribe(audio_path, word_timestamps=True)
        return result

    def get_segments(self, result):
        """Extract segments from the transcription result."""
        segments = []
        for segment in result['segments']:
            segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip()
            })
        return segments

    def generate_srt(self, segments, srt_path):
        """Generate a simple SRT file from the segments."""
        with open(srt_path, 'w', encoding='utf-8') as f:
            for i, seg in enumerate(segments, 1):
                start = self._format_timestamp(seg['start'])
                end = self._format_timestamp(seg['end'])
                f.write(f"{i}\n{start} --> {end}\n{seg['text']}\n\n")
        return srt_path

    def _format_timestamp(self, seconds):
        """Helper to format seconds into HH:MM:SS,mmm."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milli = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milli:03d}"
