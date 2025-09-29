import subprocess
import os
from datetime import datetime, timedelta
import sys
from pathlib import Path

def time_to_seconds(time_str):
    """Convert time string (MM:SS or HH:MM:SS) to seconds"""
    parts = time_str.split(':')
    if len(parts) == 2:  # MM:SS format
        minutes, seconds = map(int, parts)
        return minutes * 60 + seconds
    elif len(parts) == 3:  # HH:MM:SS format
        hours, minutes, seconds = map(int, parts)
        return hours * 3600 + minutes * 60 + seconds
    else:
        raise ValueError(f"Invalid time format: {time_str}")

def seconds_to_time(seconds):
    """Convert seconds to HH:MM:SS format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def get_video_duration(filename):
    """Get video duration in seconds using FFprobe"""
    try:
        result = subprocess.run([
            'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
            '-of', 'csv=p=0', filename
        ], capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except subprocess.CalledProcessError:
        print(f"Error: Could not get duration of {filename}")
        return None
    except FileNotFoundError:
        print("Error: FFmpeg/FFprobe not found. Please install FFmpeg first.")
        return None

def split_video(filename, timestamps, source_folder=".", target_folder="output"):
    """Split video into segments based on timestamps
    
    Args:
        filename: Name of the video file
        timestamps: List of timestamp strings (e.g., ["2:00", "5:00"])
        source_folder: Path to folder containing the input video (default: current directory)
        target_folder: Path to folder where segments will be saved (default: "output")
    """
    
    # Create Path objects for easier path manipulation
    source_path = Path(source_folder)
    target_path = Path(target_folder)
    
    # Construct full path to input file
    input_file_path = source_path / filename
    
    # Check if source folder exists
    if not source_path.exists():
        print(f"Error: Source folder '{source_folder}' not found.")
        return
    
    # Check if input file exists
    if not input_file_path.exists():
        print(f"Error: File '{input_file_path}' not found.")
        print(f"Looking in source folder: {source_path.absolute()}")
        return
    
    # Create target folder if it doesn't exist
    target_path.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {target_path.absolute()}")
    
    # Get video duration
    total_duration = get_video_duration(str(input_file_path))
    if total_duration is None:
        return
    
    print(f"Processing: {input_file_path.name}")
    print(f"Video duration: {seconds_to_time(total_duration)}")
    
    # Convert timestamps to seconds and sort them
    timestamp_seconds = []
    for ts in timestamps:
        try:
            seconds = time_to_seconds(ts)
            if seconds > total_duration:
                print(f"Warning: Timestamp {ts} exceeds video duration. Skipping.")
                continue
            timestamp_seconds.append(seconds)
        except ValueError as e:
            print(f"Error: {e}")
            return
    
    timestamp_seconds.sort()
    
    # Add 0 at the beginning and total duration at the end
    segments = [0] + timestamp_seconds + [total_duration]
    
    # Remove duplicates while preserving order
    segments = list(dict.fromkeys(segments))
    
    # Get file name without extension for output naming
    name = input_file_path.stem  # filename without extension
    ext = input_file_path.suffix  # file extension
    
    print(f"Creating {len(segments)-1} segments...")
    
    # Create segments
    for i in range(len(segments) - 1):
        start_time = segments[i]
        end_time = segments[i + 1]
        duration = end_time - start_time
        
        # Skip segments that are too short (less than 1 second)
        if duration < 1:
            continue
        
        output_filename = target_path / f"{name}_segment_{i+1:02d}_{seconds_to_time(start_time).replace(':', '-')}_to_{seconds_to_time(end_time).replace(':', '-')}{ext}"
        
        print(f"Creating segment {i+1}: {seconds_to_time(start_time)} to {seconds_to_time(end_time)} ({duration:.1f}s)")
        
        # FFmpeg command to extract segment
        cmd = [
            'ffmpeg', '-i', str(input_file_path),
            '-ss', str(start_time),
            '-t', str(duration),
            '-c', 'copy',  # Copy without re-encoding for speed
            '-avoid_negative_ts', 'make_zero',
            str(output_filename),
            '-y'  # Overwrite output files without asking
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✓ Created: {output_filename.name}")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error creating {output_filename.name}: {e}")

def list_videos_in_folder(folder_path):
    """List all video files in a folder"""
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
    folder = Path(folder_path)
    
    if not folder.exists():
        print(f"Folder '{folder_path}' not found.")
        return []
    
    video_files = []
    for file_path in folder.iterdir():
        if file_path.suffix.lower() in video_extensions:
            video_files.append(file_path.name)
    
    return sorted(video_files)

def main():
    """Main function with example usage"""
    
    # Example usage
    if len(sys.argv) < 3:
        print("Usage examples:")
        print("python video_splitter.py video.mp4 '2:00,5:00,7:30'")
        print("python video_splitter.py video.mp4 '2:00,5:00,7:30' --source /path/to/videos --target /path/to/output")
        print("python video_splitter.py video.mp4 '1:30' '3:45' '6:20' --source ./input --target ./segments")
        print("\nOr modify the code below for direct usage:")
        
        # Direct usage - modify these values
        filename = "3.mkv"  # Change this to your video file
        timestamps = ["6:00","12:00","18:00","24:00","30:00","36:00","42:00","48:00","54:00","60:00"]  # Change these timestamps
        source_folder = "C:\\Users\\Adarsh\\Desktop\\temp\\source"  # Change this to your source folder
        target_folder = "C:\\Users\\Adarsh\\Desktop\\temp\\parts"  # Change this to your target folder

        print(f"\nLooking for videos in source folder: {source_folder}")
        videos = list_videos_in_folder(source_folder)
        if videos:
            print("Available videos:")
            for i, video in enumerate(videos, 1):
                print(f"  {i}. {video}")
        else:
            print("No video files found in source folder.")
            return
        
        print(f"\nSplitting {filename} at timestamps: {timestamps}")
        print(f"Source folder: {source_folder}")
        print(f"Target folder: {target_folder}")
        split_video(filename, timestamps, source_folder, target_folder)
        
    else:
        # Command line usage
        filename = sys.argv[1]
        
        # Parse timestamps from command line
        if ',' in sys.argv[2]:
            # Single argument with comma-separated timestamps
            timestamps = [ts.strip() for ts in sys.argv[2].split(',')]
            remaining_args = sys.argv[3:]
        else:
            # Multiple arguments, find where timestamps end
            timestamps = []
            remaining_args = []
            for i, arg in enumerate(sys.argv[2:], 2):
                if arg.startswith('--'):
                    remaining_args = sys.argv[i:]
                    break
                timestamps.append(arg)
            if not remaining_args:
                remaining_args = []
        
        # Parse source and target folder arguments
        source_folder = "."
        target_folder = "output"
        
        i = 0
        while i < len(remaining_args):
            if remaining_args[i] == '--source' and i + 1 < len(remaining_args):
                source_folder = remaining_args[i + 1]
                i += 2
            elif remaining_args[i] == '--target' and i + 1 < len(remaining_args):
                target_folder = remaining_args[i + 1]
                i += 2
            else:
                i += 1
        
        print(f"Splitting {filename} at timestamps: {timestamps}")
        print(f"Source folder: {source_folder}")
        print(f"Target folder: {target_folder}")
        split_video(filename, timestamps, source_folder, target_folder)

if __name__ == "__main__":
    main()