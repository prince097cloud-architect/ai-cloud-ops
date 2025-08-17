import json, os, time, uuid

HISTORY_FILE = "history.json"

def save_interaction(user_input: str, action: str, output: str):
    entry = {
        "id": str(uuid.uuid4()),
        "timestamp": int(time.time()),
        "user_input": user_input,
        "action": action,
        "output": output,
    }
    history = load_history()
    history.append(entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)
    return entry

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)
