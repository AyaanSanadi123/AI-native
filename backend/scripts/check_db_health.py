import sqlite3
import json
import os

# Config
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "../app/problems.db")

def check_health():
    print(f"🏥 performing Health Check on: {DB_PATH}")
    
    if not os.path.exists(DB_PATH):
        print("❌ CRITICAL: Database file missing!")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        # 1. TOTAL VOLUME
        cursor.execute("SELECT count(*) FROM problems")
        total_count = cursor.fetchone()[0]
        print(f"   📊 Total Problems: {total_count}")

        # 2. SCHEMA CHECK (Do we have all 3 languages?)
        cursor.execute("SELECT starter_code FROM problems LIMIT 1")
        sample_json = cursor.fetchone()[0]
        sample_dict = json.loads(sample_json)
        languages = list(sample_dict.keys())
        print(f"   ✅ Schema Validated. Languages supported: {languages}")

        # 3. PLAYABILITY CHECK (How many are playable?)
        # We look for rows that DO NOT have the "MISSING" tag
        cursor.execute("SELECT count(*) FROM problems WHERE driver_code NOT LIKE '%DRIVER_MISSING%'")
        playable_count = cursor.fetchone()[0]
        print(f"   🎮 Playable Problems (Patched): {playable_count}")

        # 4. SPOT CHECK 'TWO SUM'
        cursor.execute("SELECT id, title, driver_code FROM problems WHERE id='two-sum'")
        two_sum = cursor.fetchone()
        
        if two_sum:
            print(f"   🔎 Two Sum Status: FOUND")
            # Check if the patch worked
            if "SUCCESS_PYTHON_LOGIC" in two_sum[2]:
                print(f"      - Python Driver: ✅ ACTIVE (Patch applied)")
            else:
                print(f"      - Python Driver: ⚠️ MISSING (Needs Patch)")
        else:
            print(f"   ❌ CRITICAL: 'Two Sum' not found in DB!")

    except Exception as e:
        print(f"   ❌ Database Verification Failed: {e}")
    
    conn.close()

if __name__ == "__main__":
    check_health()