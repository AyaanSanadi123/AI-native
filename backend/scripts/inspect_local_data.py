import json
import os

# --- CONFIGURATION ---
# Update this if your file has a different name
FILE_PATH = os.path.join(os.path.dirname(__file__), "../data/leetcode-problems-master/merged_problems.json")

def analyze_snippet(snippet_raw):
    """
    Helper to check if a snippet field is valid, stringified, or empty.
    Returns: (is_valid, has_python)
    """
    if not snippet_raw:
        return False, False

    data = []
    if not snippet_raw:
        return False, False

    # Check 1: Is it a string that needs parsing?
    if isinstance(snippet_raw, str):
        try:
            parsed_data = json.loads(snippet_raw)
            if isinstance(parsed_data, list):
                data = parsed_data
            elif isinstance(parsed_data, dict):
                # If a stringified dict, treat its values as individual snippets
                for lang_slug, code_content in parsed_data.items():
                    data.append({"langSlug": lang_slug, "code": code_content})
        except:
            return False, False # Corrupt string or not valid JSON
    # Check 2: Is it already a list of dictionaries?
    elif isinstance(snippet_raw, list):
        data = snippet_raw
    # Check 3: Is it already a dictionary (lang -> code)?
    elif isinstance(snippet_raw, dict):
        for lang_slug, code_content in snippet_raw.items():
            data.append({"langSlug": lang_slug, "code": code_content})
    else:
        return False, False

    if not data:
        return False, False

    # Check 4: Does it contain Python?
    has_python = False
    for s in data:
        # Ensure 's' is a dictionary with 'langSlug'
        if isinstance(s, dict) and (s.get("langSlug") in ["python3", "python"] or s.get("lang_slug") in ["python3", "python"]):
            has_python = True
            break
            
    return True, has_python

    # Check 3: Does it contain Python?
    has_python = False
    for s in data:
        slug = s.get("langSlug") or s.get("lang_slug")
        if slug in ["python3", "python"]:
            has_python = True
            break
            
    return True, has_python

def run_inspection():
    print(f"🔍 Inspecting file: {FILE_PATH}")
    
    if not os.path.exists(FILE_PATH):
        print("❌ File not found! Please check the path and filename.")
        return

    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load JSON: {e}")
        return

    # 1. ROOT STRUCTURE ANALYSIS
    print(f"\n--- Structure Analysis ---")
    print(f"Root Type: {type(raw_data)}")
    
    problems = []
    if isinstance(raw_data, dict):
        print(f"Root Keys: {list(raw_data.keys())}")
        # Try to find the list inside the dict
        if "questions" in raw_data:
            problems = raw_data["questions"]
            print("👉 Found data inside 'questions' key.")
        elif "data" in raw_data:
            problems = raw_data["data"]
            print("👉 Found data inside 'data' key.")
        else:
            print("❌ Could not locate the list of problems inside the dictionary.")
            return
    elif isinstance(raw_data, list):
        problems = raw_data
        print("👉 Root is already a List.")

    total_count = len(problems)
    print(f"Total Records Found: {total_count}")

    # 2. SAMPLE RECORD (To see field names)
    if total_count > 0:
        print(f"\n--- Sample Record (First Item) ---")
        first_item = problems[0]
        print(f"Keys available: {list(first_item.keys())}")
        print(f"Sample Title: {first_item.get('title', 'N/A')}")
        print(f"Sample Difficulty: {first_item.get('difficulty', 'N/A')}")
        snippet_sample = first_item.get('code_snippets', 'MISSING')
        print(f"Snippet Type: {type(snippet_sample)}")

    # 3. YIELD ANALYSIS (The "How Many" Question)
    print(f"\n--- Yield Analysis (Scanning all {total_count} records) ---")
    
    count_easy = 0
    count_valid_snippets = 0
    count_python_ready = 0

    for p in problems:
        # Check Difficulty
        if p.get('difficulty') == "Easy":
            count_easy += 1

        # Check Snippets
        is_valid_structure, has_python = analyze_snippet(p.get('code_snippets'))
        
        if is_valid_structure:
            count_valid_snippets += 1
        
        if is_valid_structure and has_python:
            count_python_ready += 1

    print(f"1. Total 'Easy' Problems: {count_easy}")
    print(f"2. Records with Valid Code Snippets: {count_valid_snippets}")
    print(f"3. Records with Valid Python Code: {count_python_ready}")
    
    print(f"\n📊 Conclusion:")
    if count_python_ready > 50:
        print("✅ DATA IS GOOD. We have enough valid problems to build the DB.")
    else:
        print("⚠️ DATA IS SCARCE. We might need to check 'Medium' problems or fix the parser.")

if __name__ == "__main__":
    run_inspection()