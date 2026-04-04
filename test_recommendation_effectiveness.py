import requests
import sys

URL = "http://127.0.0.1:5000"
MAIL = "tester_test_script_01@test.com"
PERSONA_KEYWORDS = ["anime", "game", "poker", "casino", "video", "computer"]

def test_effectiveness():
    print(f"Connecting to {URL}")
    ans = requests.post(f"{URL}/api/login", {"mail": MAIL})
    if ans.status_code != 200:
        print("Backend is not running. Please start api.py first!")
        sys.exit(1)
        
    ans = ans.json()
    uid = ans["id"]
    
    if ans["core"]["status"] == 1:
        core = {"uid": uid, "sex": 0, "age": 20, "hobbies": "gaming,anime,movies", "like_sport": 0}
        requests.post(f"{URL}/api/fill_core_form", core)
        
    session_quest = {"uid": uid, "free_hours": 3, "company": 1, "place": "online", "props": "computer,phone", "vibe": "chill"}
    ans = requests.post(f"{URL}/api/create_session", session_quest).json()
    
    sid = ans["id"]
    batch = ans["batch"]
    
    print("Session created. Starting swiping simulation.")
    print("Persona likes activities related to:", PERSONA_KEYWORDS)
    print("-" * 30)
    
    batch_num = 1
    while batch_num <= 5:
        if not batch:
            print("No more items!")
            break
            
        print(f"--- BATCH {batch_num} ---")
        likes_count = 0
        for i, activity in enumerate(batch):
            text = (activity["name"] + " " + activity["description"] + " " + activity["tags"]).lower()
            
            # Simple heuristic matching persona
            like = 1 if any(kw in text for kw in PERSONA_KEYWORDS) else 0
            likes_count += like
            
            print(f"[{'LIKE' if like else 'DISLIKE'}] {activity['name']} in {activity['category']} - {activity['subcategory']}")
            
            requests.post(f"{URL}/api/swipe", {
                "sid": sid, 
                "activity_id": activity["id"], 
                "activity_subcat": activity["subcategory"], 
                "like": like
            })
            
        acc = likes_count / len(batch) * 100
        print(f"Batch {batch_num} accuracy: {likes_count}/{len(batch)} ({acc:.1f}% items liked)")
        
        batch = requests.post(f"{URL}/api/generate_batch", {"sid": sid}).json()["batch"]
        batch_num += 1

if __name__ == "__main__":
    try:
        test_effectiveness()
    except Exception as e:
        print(f"Error: {e}")
