import os
import json
import urllib.request
import urllib.error

API_KEY = os.environ.get("MASTER_API_KEY")
BASE_URL = "https://automation-backend-ghostofsatoshi.replit.app"
SCRATCHPAD_FILE = "/Users/fernandosalazar/.gemini/antigravity/brain/2054a08c-1150-497a-8e83-178771d4e514/browser/scratchpad_dywbz2i9.md"

def get_scraped_json():
    with open(SCRATCHPAD_FILE, 'r') as f:
        data = f.read()
    json_str = data.split('```json')[1].split('```')[0].strip()
    return json.loads(json_str)

def api_post(endpoint, payload):
    req = urllib.request.Request(f"{BASE_URL}{endpoint}", data=json.dumps(payload).encode('utf-8'))
    req.add_header('x-api-key', API_KEY)
    req.add_header('Content-Type', 'application/json')
    try:
        res = urllib.request.urlopen(req)
        return json.loads(res.read().decode('utf-8'))
    except Exception as e:
        print(f"Error calling {endpoint}: {e}")
        return None

def api_get(endpoint):
    req = urllib.request.Request(f"{BASE_URL}{endpoint}")
    req.add_header('x-api-key', API_KEY)
    try:
        res = urllib.request.urlopen(req)
        return json.loads(res.read().decode('utf-8'))
    except Exception as e:
        print(f"Error calling {endpoint}: {e}")
        return None

if __name__ == "__main__":
    videos = get_scraped_json()
    print(f"Loaded {len(videos)} videos from scratchpad.")
    
    print("1. POSTing to /youtube/watchlater/ingest...")
    ingest_res = api_post("/youtube/watchlater/ingest", {"videos": videos})
    print(f"Ingest Result: {ingest_res}")
    
    print("2. GETting /youtube/profile/summary...")
    summary = api_get("/youtube/profile/summary")
    print("Summary obtained. Ready for Twin-Brain Handshake.")
    
    print("3. Pruning memory via /youtube/profile/prune...")
    urls = [v["Url"] for v in videos]
    prune_res = api_post("/youtube/profile/prune", {"urls": urls})
    print(f"Prune Result: {prune_res}")
