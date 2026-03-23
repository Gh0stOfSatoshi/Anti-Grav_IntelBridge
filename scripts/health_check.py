import os
import urllib.request
import urllib.error

REPLIT_ENDPOINT = "https://automation-backend-ghostofsatoshi.replit.app/youtube/profile/summary"
MASTER_API_KEY = os.environ.get("MASTER_API_KEY")

def run_health_check():
    if not MASTER_API_KEY:
        print("ABORT: MASTER_API_KEY not found in environment.")
        return False
        
    print(f"Executing Pre-Flight Diagnostic: Pinging {REPLIT_ENDPOINT}...")
    req = urllib.request.Request(REPLIT_ENDPOINT)
    req.add_header('x-api-key', MASTER_API_KEY)
    
    try:
        response = urllib.request.urlopen(req, timeout=10)
        if response.getcode() == 200:
            print("STATUS: 200 OK. Infrastructure Health Check Passed. Systems Go.")
            return True
        else:
            print(f"ABORT: Unexpected status code {response.getcode()}")
            return False
    except urllib.error.URLError as e:
        print(f"ABORT: Connection Error or 401 Unauthorized. Details: {e}")
        return False

if __name__ == "__main__":
    run_health_check()
