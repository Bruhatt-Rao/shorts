import numpy as np

def find_best_segments(segments, duration=60, count=5):
    """
    Find 'count' segments of 'duration' seconds with high speech density.
    segments: list of dicts from Whisper [{'start', 'end', 'text'}]
    """
    if not segments:
        return []

    full_duration = segments[-1]['end']
    # Create a density map (weighted by character count / duration)
    # We'll use 1-second bins
    density = np.zeros(int(full_duration) + 1)
    
    for seg in segments:
        s = int(seg['start'])
        e = int(seg['end'])
        # Add character density to each second bin
        char_count = len(seg['text'])
        dur = max(1, e - s)
        val = char_count / dur
        density[s : e + 1] += val

    # Find the best window
    best_windows = []
    window_size = int(duration)
    
    # Simple sliding window approach
    for start in range(0, len(density) - window_size, window_size):
        score = np.sum(density[start : start + window_size])
        best_windows.append((start, score))

    # Sort by score descending
    best_windows.sort(key=lambda x: x[1], reverse=True)
    
    # Return top 'count' windows (start times)
    return [w[0] for w in best_windows[:count]]
