import requests
import json

# The URL we are trying to use
URL = "https://raw.githubusercontent.com/neenza/leetcode-problems/master/merged_problems.json"

def inspect():
    print(f"🔍 Fetching {URL}...")
    try:
        response = requests.get(URL)
        print(f"📡 Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Failed! Server returned: {response.text[:200]}")
            return

        data = response.json()
        print(f"📦 Data Type: {type(data)}")
        
        if isinstance(data, dict):
            print(f"🔑 Keys found: {list(data.keys())}")
            # Check if one of these keys holds the list
            for key in data.keys():
                if isinstance(data[key], list):
                    print(f"   👉 Key '{key}' contains a list of length {len(data[key])}")
        elif isinstance(data, list):
            print(f"✅ It is a list of {len(data)} items.")
            print(f"   First item keys: {data[0].keys() if len(data) > 0 else 'Empty'}")
            
    except Exception as e:
        print(f"💥 Error: {e}")

if __name__ == "__main__":
    inspect()