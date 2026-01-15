import sqlite3
import requests
import json
import os
import argparse

# 1. Config
DB_PATH = os.path.join(os.path.dirname(__file__), "../app/problems.db")
SOURCE_URL = "https://raw.githubusercontent.com/neenza/leetcode-problems/master/merged_problems.json"

def get_starter_code(problem, lang_slug):
    """Safely extracts starter code, handling stringified JSON weirdness."""
    snippets_raw = problem.get("code_snippets", [])
    
    # FIX: If the dataset gave us a String instead of a List, parse it!
    if isinstance(snippets_raw, str):
        try:
            snippets = json.loads(snippets_raw)
        except:
            return "" # Give up if it's garbage
    else:
        snippets = snippets_raw

    if not snippets: return ""
    
    for snippet in snippets:
        if not isinstance(snippet, dict): continue
        # Check if "langSlug" (camelCase) or "lang_slug" (snake_case) is used
        s_slug = snippet.get("langSlug") or snippet.get("lang_slug")
        if s_slug == lang_slug:
            return snippet["code"]
    return ""

def ingest_data(difficulty, limit):
    print(f"🚀 Downloading dataset from GitHub...")
    try:
        response = requests.get(SOURCE_URL)
        data = response.json()
        problems_list = data.get("questions", [])
        print(f"✅ Downloaded metadata for {len(problems_list)} problems.")
    except Exception as e:
        print(f"❌ Error downloading: {e}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS problems (
            id TEXT PRIMARY KEY,
            title TEXT,
            difficulty TEXT,
            description TEXT,
            starter_code TEXT,
            driver_code TEXT
        )
    ''')

    count = 0
    print("💾 Inserting data into SQLite...")
    
    for p in problems_list:
        print(p)
        if p.get('difficulty') != difficulty: continue
            
        p_id = p.get('title_slug')
        title = p.get('title')
        
        # Extract starter codes (Now robust against dirty data)
        starter_map = {
            "cpp": get_starter_code(p, "cpp"),
            "python": get_starter_code(p, "python3") or get_starter_code(p, "python"),
            "java": get_starter_code(p, "java")
        }
        
        # If no Python code found, skip (bad data)
        if not starter_map["python"]: continue

        # Placeholder Driver Code
        driver_map = {
            "cpp": "// DRIVER_MISSING",
            "python": "# DRIVER_MISSING",
            "java": "// DRIVER_MISSING"
        }

        try:
            cursor.execute('''
                INSERT OR IGNORE INTO problems (id, title, difficulty, description, starter_code, driver_code)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (p_id, title, p['difficulty'], p['content'], json.dumps(starter_map), json.dumps(driver_map)))
            
            count += 1
        except Exception as e:
            print(f"Skipping {title}: {e}")

        if count >= limit: break 

    conn.commit()
    conn.close()
    print(f"🎉 Success! Database populated with {count} problems.")

def parse_arguments():
    parser = argparse.ArgumentParser(description='Ingest problems into the database.')
    parser.add_argument('--difficulty', type=str, default='Easy', help='Difficulty of problems to ingest.')
    parser.add_argument('--limit', type=int, default=50, help='Maximum number of problems to ingest.')
    args = parser.parse_args()
    return args.difficulty, args.limit

if __name__ == "__main__":
    difficulty, limit = parse_arguments()
    ingest_data(difficulty, limit)