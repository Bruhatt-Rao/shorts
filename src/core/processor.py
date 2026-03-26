from moviepy import VideoFileClip, CompositeVideoClip, vfx
import cv2
import numpy as np
import os
from PIL import Image, ImageDraw, ImageFont

class VideoShortsProcessor:
    def __init__(self):
        # Use OpenCV's built-in Haar Cascade for face detection (super stable)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        self._configure_imagemagick()

    def _configure_imagemagick(self):
        """ImageMagick configuration if needed."""
        pass

    def get_face_center(self, frame):
        """Find the most prominent face center coordinate (x) using OpenCV."""
        # Face detection works better on grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            # Pick the largest face detected
            largest_face = max(faces, key=lambda f: f[2] * f[3])
            (x, y, w, h) = largest_face
            center_x = (x + w / 2) / frame.shape[1]
            return center_x
            
        return 0.5 # Default to center if no face found

    def smart_crop_shorts(self, input_path, output_path, start_time, duration):
        """Create a 9:16 vertical video by tracking faces."""
        clip = VideoFileClip(input_path).subclipped(start_time, start_time + duration)
        
        target_aspect = 9/16
        w, h = clip.size
        target_w = int(h * target_aspect)
        
        centers = []
        sample_times = np.arange(0, clip.duration, 0.1)
        
        for t in sample_times:
            frame = clip.get_frame(t)
            center_x = self.get_face_center(frame)
            centers.append(center_x)
            
        # Smooth the tracking for cinematic pan/scan
        # window_size=10 (1 second) makes it highly responsive
        # uses a triangular kernel for smoother non-box movement transitions
        window_size = 10
        if len(centers) > window_size:
            kernel = np.bartlett(window_size) # Triangular window
            kernel /= kernel.sum()
            smoothed_centers = np.convolve(centers, kernel, mode='same')
        else:
            smoothed_centers = np.array(centers)
        
        def crop_function(get_frame, t):
            idx = int(t * 10)
            if idx >= len(smoothed_centers):
                idx = len(smoothed_centers) - 1
            
            center_x_rel = smoothed_centers[idx]
            center_x_abs = int(center_x_rel * w)
            x1 = max(0, center_x_abs - target_w // 2)
            x2 = x1 + target_w
            if x2 > w:
                x2 = w
                x1 = x2 - target_w
            
            frame = get_frame(t)
            return frame[:, x1:x2]

        final_clip = clip.transform(crop_function)
        return final_clip

    def add_captions(self, video_clip, segments):
        """Burn subtitles into frames using Pillow (vibrant, no ImageMagick needed)."""
        w, h = video_clip.size
        # macOS Default Font
        font_path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if not os.path.exists(font_path):
            font_path = "/System/Library/Fonts/Helvetica.ttc" # Fallback
            
        font_size = int(h * 0.05) # Responsive font size
        try:
            font = ImageFont.truetype(font_path, font_size)
        except:
            font = ImageFont.load_default()

        def draw_text_on_frame(get_frame, t):
            frame = get_frame(t)
            current_text = ""
            for seg in segments:
                if seg['start'] <= t <= seg['end']:
                    current_text = seg['text'].upper()
                    break
            
            if not current_text:
                return frame
            
            img = Image.fromarray(frame)
            draw = ImageDraw.Draw(img)
            left, top, right, bottom = draw.textbbox((0, 0), current_text, font=font)
            text_w = right - left
            text_h = bottom - top
            x = (w - text_w) // 2
            y = int(h * 0.75)
            
            outline_range = 3
            for ox in range(-outline_range, outline_range + 1):
                for oy in range(-outline_range, outline_range + 1):
                    draw.text((x + ox, y + oy), current_text, font=font, fill="black")
            draw.text((x, y), current_text, font=font, fill="yellow")
            
            return np.array(img)

        final_clip = video_clip.transform(draw_text_on_frame)
        return final_clip

    def save_video(self, video_clip, output_path):
        """Final save method."""
        video_clip.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=24, logger=None)
        return output_path
