import sqlite3
import json
import os

# --- CONFIGURATION ---
SOURCE_FILE = os.path.join(os.path.dirname(__file__), "../data/leetcode-problems-master/merged_problems.json")
DB_PATH = os.path.join(os.path.dirname(__file__), "../app/problems.db")

def validate_and_normalize(snippets_dict):
    """
    STRICT MODE: Returns a dictionary ONLY if Python, C++, AND Java exist.
    Otherwise returns None.
    """
    if not isinstance(snippets_dict, dict):
        return None

    normalized = {}

    # 1. Map Python (accepts 'python' or 'python3')
    if "python3" in snippets_dict:
        normalized["python"] = snippets_dict["python3"]
    elif "python" in snippets_dict:
        normalized["python"] = snippets_dict["python"]
    else:
        return None # Missing Python -> Reject

    # 2. Map C++ (accepts 'cpp' or 'c++')
    if "cpp" in snippets_dict:
        normalized["cpp"] = snippets_dict["cpp"]
    elif "c++" in snippets_dict:
        normalized["cpp"] = snippets_dict["c++"]
    else:
        return None # Missing C++ -> Reject

    # 3. Map Java
    if "java" in snippets_dict:
        normalized["java"] = snippets_dict["java"]
    else:
        return None # Missing Java -> Reject

    return normalized

def run_strict_etl():
    print(f"🚀 Starting Strict ETL Pipeline (All 3 Languages Required)...")
    
    if not os.path.exists(SOURCE_FILE):
        print(f"❌ Error: Source file not found at {SOURCE_FILE}")
        return

    # 1. READ RAW DATA
    try:
        with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
            problem_list = raw_data.get("questions", [])
            print(f"   📂 Loaded {len(problem_list)} raw records.")
    except Exception as e:
        print(f"   ❌ Failed to read JSON: {e}")
        return

    # 2. PREPARE DATABASE
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS problems")
    cursor.execute('''
        CREATE TABLE problems (
            id TEXT PRIMARY KEY,
            title TEXT,
            difficulty TEXT,
            description TEXT,
            starter_code TEXT,
            driver_code TEXT
        )
    ''')

    # 3. PROCESS DATA
    count_loaded = 0
    count_rejected = 0

    print(f"   ⚙️  Filtering and Loading...")

    for p in problem_list:
        # Standardize ID
        p_id = p.get('title_slug') or p.get('problem_slug')
        if not p_id: 
            count_rejected += 1
            continue

        # STRICT VALIDATION
        clean_snippets = validate_and_normalize(p.get('code_snippets'))
        if not clean_snippets:
            # Rejects problems that don't have ALL 3 languages
            count_rejected += 1
            continue

        # Placeholders (Front-end will see these until we patch them)
        placeholders = {
            "python": "# DRIVER_MISSING",
            "cpp": "// DRIVER_MISSING",
            "java": "// DRIVER_MISSING"
        }

        try:
            cursor.execute('''
                INSERT INTO problems VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                p_id,
                p.get('title'),
                p.get('difficulty', 'Medium'), # Default to Medium if unknown
                p.get('description') or p.get('content', 'No Description'),
                json.dumps(clean_snippets),
                json.dumps(placeholders)
            ))
            count_loaded += 1
        except Exception as e:
            print(f"   ⚠️ SQL Error on {p_id}: {e}")
            count_rejected += 1

    conn.commit()
    conn.close()
    
    print(f"\n📊 ETL Summary:")
    print(f"   - Total Raw Problems: {len(problem_list)}")
    print(f"   - ✅ Accepted (High Quality): {count_loaded}")
    print(f"   - 🗑️  Rejected (Missing Languages): {count_rejected}")
    print(f"   - Database: {DB_PATH}")

if __name__ == "__main__":
    run_strict_etl()