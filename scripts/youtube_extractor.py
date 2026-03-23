import json
import subprocess
import re
import os
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

# Configuration
OUTPUT_DIR = "/Users/fernandosalazar/Desktop/Anti-Grav_IntelBridge/YouTube_Scrubbing_Action"
MAX_VIDEOS = 50
RAW_DATA_FILE = os.path.join(OUTPUT_DIR, "raw_youtube_data.json")
SCRUBBED_DATA_FILE = os.path.join(OUTPUT_DIR, "scrubbed_youtube_data.json")

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch_history_metadata():
    """Use yt-dlp to fetch the last 50 videos from YouTube history."""
    print("Fetching YouTube history metadata using yt-dlp...")
    # Explicitly using a cookies.txt file to avoid macOS keychain blocking/hanging prompts.
    cookie_file = os.path.join(OUTPUT_DIR, "cookies.txt")
    if not os.path.exists(cookie_file):
        print(f"Error: Could not find cookies file at {cookie_file}")
        print("Please export your YouTube cookies to this file and try again.")
        return []

    cmd = [
        "yt-dlp",
        "--cookies", cookie_file,
        "--flat-playlist",
        "--dump-json",
        "--playlist-end", str(MAX_VIDEOS),
        "https://www.youtube.com/feed/history"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running yt-dlp: {e.stderr}")
        print("Attempting to fallback to liked videos if history fails...")
        cmd[-1] = "https://www.youtube.com/playlist?list=LL"
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as e2:
            print(f"Error running yt-dlp on liked videos: {e2.stderr}")
            return []

    videos = []
    for line in result.stdout.strip().split('\n'):
        if line:
            try:
                data = json.loads(line)
                video_id = data.get('id')
                # yt-dlp sometimes returns url instead of id in flat-playlist depending on version/arguments
                if not video_id and 'url' in data:
                    # extract id from url: watch?v=...
                    match = re.search(r"v=([a-zA-Z0-9_-]{11})", data['url'])
                    if match:
                        video_id = match.group(1)
                
                if video_id:
                    videos.append({
                        "id": video_id,
                        "title": data.get('title', ''),
                        "url": data.get('url', f"https://www.youtube.com/watch?v={video_id}"),
                        "channel": data.get('uploader', ''),
                        "description": data.get('description', '')
                    })
            except json.JSONDecodeError:
                continue
                
    print(f"Retrieved {len(videos)} video records.")
    return videos

def fetch_transcripts(videos):
    """Fetch transcripts for the given videos using youtube-transcript-api."""
    for i, video in enumerate(videos):
        print(f"Fetching transcript for video {i+1}/{len(videos)}: {video['id']}")
        try:
            api_instance = YouTubeTranscriptApi()
            transcript_list = api_instance.fetch(video['id'])
            formatter = TextFormatter()
            transcript_text = formatter.format_transcript(transcript_list)
            video['transcript'] = transcript_text
        except Exception as e:
            print(f"  Could not retrieve transcript for {video['id']}: {e}")
            video['transcript'] = ""
    return videos

def privacy_scrub(text):
    """Redact financial data, exact locations, and PII from text."""
    if not text:
        return ""
    
    # Financial: specific transaction amounts (e.g., $1,234.56, $500), credit cards, account IDs
    text = re.sub(r'\$\d+(?:,\d{3})*(?:\.\d{2})?', '[REDACTED_FINANCIAL]', text)
    text = re.sub(r'\b(?:\d[ -]*?){13,16}\b', '[REDACTED_CC]', text)
    text = re.sub(r'\b(?:account(?: id)?|acct)\s*:?\s*[a-zA-Z0-9-]+\b', '[REDACTED_ACCT]', text, flags=re.IGNORECASE)
    
    # Personal IDs / Phone numbers
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[REDACTED_PHONE]', text)
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_SSN]', text)
    
    # Location (very basic regex for street addresses)
    text = re.sub(r'\b\d{1,5}\s+[a-zA-Z0-9\s]+(?:street|st|avenue|ave|road|rd|boulevard|blvd|lane|ln|drive|dr|court|ct|circle|cir|way)\b', '[REDACTED_LOCATION]', text, flags=re.IGNORECASE)
    # Basic GPS coordinates
    text = re.sub(r'[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?)\s*,\s*[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)', '[REDACTED_GPS]', text)

    return text

def main():
    print("Starting Data Extraction...")
    videos = fetch_history_metadata()
    
    if not videos:
        print("No videos fetched. Ensure browser cookies can be accessed by yt-dlp.")
        return

    print("Fetching Transcripts...")
    videos_with_transcripts = fetch_transcripts(videos)
    
    # Save raw data
    with open(RAW_DATA_FILE, 'w') as f:
        json.dump(videos_with_transcripts, f, indent=2)
    print(f"Raw data saved to {RAW_DATA_FILE}")
    
    # Scrub Data
    print("Scrubbing data for privacy...")
    for video in videos_with_transcripts:
        video['title'] = privacy_scrub(video['title'])
        video['description'] = privacy_scrub(video['description'])
        video['transcript'] = privacy_scrub(video['transcript'])
        
    with open(SCRUBBED_DATA_FILE, 'w') as f:
        json.dump(videos_with_transcripts, f, indent=2)
    print(f"Scrubbed data saved to {SCRUBBED_DATA_FILE}")
    print("Data extraction and scrubbing complete.")

if __name__ == "__main__":
    main()
