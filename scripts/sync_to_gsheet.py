import json
import urllib.request
import urllib.error
import re
import os

RAW_DATA_PATH = "/Users/fernandosalazar/Desktop/Anti-Grav_IntelBridge/Action_Folder/youtube_v2_multisource.md"
GSHEET_WEB_APP_URL = "https://script.google.com/macros/s/AKfycbxolZEF6jNgaC5auoVJS7wlQzz_S0IuOItUe4xPDZSqSInwPJ-xTbWpwXIzDP0xHLnE/exec"

def extract_videos_from_md(filepath, source_category):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return []
        
    videos = []
    current_source = None
    
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            # Match ## [SOURCE: Favorites]
            source_match = re.match(r'^##\s+\[SOURCE:\s+(.*?)\]', line)
            if source_match:
                current_source = source_match.group(1)
                continue
            
            # Match list items if we are in the correct category
            if current_source == source_category and line.startswith("- "):
                # Format: - **Title** | Channel: ChannelName
                # or similar format used by the browser subagent in v2_multisource
                title_match = re.search(r'\*\*(.*?)\*\*', line)
                channel_match = re.search(r'Channel:\s+(.*)', line)
                
                title = title_match.group(1) if title_match else ""
                channel = channel_match.group(1) if channel_match else ""
                
                # If the string doesn't match the **Title** format exactly, try generic extraction
                if not title and " | Channel:" in line:
                    parts = line[2:].split(" | Channel:")
                    title = parts[0].replace("**", "").strip()
                    if len(parts) > 1:
                        channel = parts[1].strip()
                        
                if not title:
                    title = line[2:].strip() # fallback just use the whole line minus bullet
                    
                videos.append({
                    "title": title,
                    "channel": channel,
                    "source": source_category
                })
                
    return videos

def post_to_gsheet(payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(GSHEET_WEB_APP_URL, data=data)
    req.add_header('Content-Type', 'application/json')
    req.add_header('User-Agent', 'Anti-Grav_IntelBridge Agent/1.0')
    
    print(f"Sending {len(payload.get('videos', []))} extracted videos to Google Sheets...")
    
    try:
        # Use urlopen but follow redirects manually if urllib struggles with GAS redirects
        response = urllib.request.urlopen(req, timeout=15)
        response_data = response.read().decode('utf-8')
        print(f"Google Sheet Builder response: {response_data}")
        return response_data
    except urllib.error.URLError as e:
        print(f"Sync failed. Error: {e}")
        try:
            # If 500 error, sometimes reading error body gives the details
            print(f"Response body: {e.read().decode('utf-8')}")
        except:
            pass
        return None

if __name__ == "__main__":
    print("Extracting private Watch Later and Favorites data from local cache...")
    favorites = extract_videos_from_md(RAW_DATA_PATH, "Favorites")
    watch_later = extract_videos_from_md(RAW_DATA_PATH, "Watch Later")
    
    combined = favorites + watch_later
    if not combined:
        print("No videos found! Generating dummy array to test connection...")
        combined = [
            {"title": "Agentic Workflows Tutorial", "channel": "AI Builders", "source": "Watch Later"},
            {"title": "Google Antigravity Explained", "channel": "Wanderloots", "source": "Favorites"}
        ]
        
    payload = {
        "videos": combined
    }
    
    post_to_gsheet(payload)
