import os
from .constants import CHRONO_DIR, OBJECTS_DIR, COMMITS_DIR, INDEX_FILE, HEAD_FILE
import json
import hashlib
from .commits import load_commit_snapshot
def add(filename):
    if not os.path.exists(CHRONO_DIR):
        print("Chrono repository not initialized. Please run 'init()' first.")
        return
    if not os.path.exists(filename):
        print(f"File '{filename}' does not exist.")
        return
    with open(filename, 'rb') as f:
        content = f.read()
    file_hash = hashlib.sha1(content).hexdigest()
    object_path = os.path.join(OBJECTS_DIR, file_hash)
    if not os.path.exists(object_path):
        with open(object_path, 'wb') as f:
            f.write(content)
    with open(INDEX_FILE, 'r') as f:
        index=json.load(f)
    filepath = os.path.relpath(filename)
    index[filepath] = file_hash
    with open(INDEX_FILE, 'w') as f:
        json.dump(index, f,indent=4) 
    print(f"File added: {filename} (Hash: {file_hash})")

def rm(filename: str):
    if not os.path.exists(CHRONO_DIR):
        print("Chrono repository not initialized.")
        return
    index = {}
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "r") as f:
            index = json.load(f)
    tracked_in_head = False
    if os.path.exists(HEAD_FILE):
        with open(HEAD_FILE, "r") as f:
            head_hash = f.read().strip()
        if head_hash:
            latest_snapshot = load_commit_snapshot(head_hash)
            tracked_in_head = filename in latest_snapshot
    if filename not in index and not tracked_in_head:
        print(f"Error: '{filename}' is not staged or tracked by Chrono.")
        return
    if os.path.exists(filename):
        os.remove(filename)
    if tracked_in_head:
        index[filename] = None
    else:
        del index[filename]
    with open(INDEX_FILE, "w") as f:
        json.dump(index, f, indent=4)
    print(f"Removed '{filename}'.")