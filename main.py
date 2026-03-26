import argparse
import os
from pathlib import Path
from src.core.processor import VideoShortsProcessor
from src.ai.transcriber import Transcriber
from src.utils.helpers import find_best_segments

def main():
    parser = argparse.ArgumentParser(
        description="Auto-generate YouTube Shorts from a full TV episode."
    )
    parser.add_argument("input_video", help="Path to the full MP4 episode")
    parser.add_argument("--output-dir", default="output_shorts", help="Directory to save the shorts")
    parser.add_argument("--num-shorts", type=int, default=5, help="Number of shorts to generate")
    parser.add_argument("--duration", type=float, default=59.0, help="Duration of each short (max 60s)")
    parser.add_argument("--whisper-model", default="base", help="Whisper model (tiny, base, small, etc)")
    
    args = parser.parse_args()

    print(f"🎬 Processing: {args.input_video}")
    
    # 1. Setup
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    processor = VideoShortsProcessor()
    transcriber = Transcriber(model_name=args.whisper_model)
    
    # 2. Transcribe
    audio_temp = "temp_audio.wav"
    print("🔊 Extracting audio for transcription...")
    from moviepy import VideoFileClip
    video_orig = VideoFileClip(args.input_video)
    video_orig.audio.write_audiofile(audio_temp, logger=None)
    
    print(f"🤖 Transcribing with Whisper ({args.whisper_model})...")
    transcription_result = transcriber.transcribe(audio_temp)
    segments = transcriber.get_segments(transcription_result)
    
    # 3. Best segments
    best_starts = find_best_segments(segments, duration=args.duration, count=args.num_shorts)
    print(f"✨ Found {len(best_starts)} interesting segments at {best_starts}")
    
    # 4. Generate
    for i, start_time in enumerate(best_starts):
        print(f"🎞️ Generating Short {i+1} starting at {start_time}s...")
        try:
            # Shift segments for the clip window
            window_segments = [
                {
                    'start': max(0, s['start'] - start_time),
                    'end': s['end'] - start_time,
                    'text': s['text']
                } 
                for s in segments 
                if s['start'] >= start_time and s['end'] <= start_time + args.duration
            ]
            
            # Crop + Caption
            clip_cropped = processor.smart_crop_shorts(args.input_video, None, start_time, args.duration)
            final_clip = processor.add_captions(clip_cropped, window_segments)
            
            # Save
            output_filename = f"short_{i+1}_{int(start_time)}s.mp4"
            output_path = os.path.join(args.output_dir, output_filename)
            processor.save_video(final_clip, output_path)
            print(f"✅ Saved: {output_path}")
            
        except Exception as e:
            print(f"❌ Error generating Short {i+1}: {e}")
            continue

    if os.path.exists(audio_temp):
        os.remove(audio_temp)
    print("🚀 Finished! All shorts ready in " + args.output_dir)

if __name__ == "__main__":
    main()
