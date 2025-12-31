import os
import json
import time
import random
import requests
from bs4 import BeautifulSoup
from instagrapi import Client
from flask import Flask

# ================= CONFIG =================
IG_USERNAME = "roshan683197"
IG_PASSWORD = "8757474590@123"

PUBLIC_FOLDER_ID = "1fGo03pctv_Eg198z3_eptes0LXHK_Sr3"
UPLOAD_TRACK = "uploaded.json"
DOWNLOAD_DIR = "downloads"
POST_INTERVAL = 24 * 60 * 60  # 1 reel per day

# =========================================

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ---------- Replit keep alive ----------
app = Flask(__name__)

@app.route("/")
def home():
    return "Instagram Reel Bot Running"

def start_server():
    app.run(host="0.0.0.0", port=8080)

# ---------- Helpers ----------
def load_uploaded():
    if not os.path.exists(UPLOAD_TRACK):
        return []
    with open(UPLOAD_TRACK, "r") as f:
        return json.load(f)

def save_uploaded(data):
    with open(UPLOAD_TRACK, "w") as f:
        json.dump(data, f)

def random_caption():
    with open("captions.txt") as f:
        caps = f.read().splitlines()
    with open("hashtags.txt") as f:
        tags = f.read().splitlines()
    return random.choice(caps) + "\n\n" + random.choice(tags)

# ---------- Fetch public Drive files ----------
def fetch_drive_files():
    url = f"https://drive.google.com/drive/folders/{PUBLIC_FOLDER_ID}"
    r = requests.get(url)
    soup = BeautifulSoup(r.text, "html.parser")

    files = []
    for tag in soup.find_all("a"):
        href = tag.get("href", "")
        if "file/d/" in href:
            file_id = href.split("file/d/")[1].split("/")[0]
            name = tag.text.strip() or f"{file_id}.mp4"
            files.append({"id": file_id, "name": name})

    return files

def download_video(file_id):
    url = f"https://drive.google.com/uc?id={file_id}&export=download"
    path = os.path.join(DOWNLOAD_DIR, f"{file_id}.mp4")

    with requests.get(url, stream=True) as r:
        with open(path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
    return path

# ---------- Instagram ----------
def upload_reel(video_path):
    cl = Client()
    cl.login(IG_USERNAME, IG_PASSWORD)
    cl.clip_upload(video_path, caption=random_caption())

# ---------- MAIN LOOP ----------
def bot_loop():
    uploaded = load_uploaded()
    files = fetch_drive_files()

    for f in files:
        if f["id"] not in uploaded:
            print("Uploading:", f["id"])

            video_path = download_video(f["id"])
            upload_reel(video_path)

            uploaded.append(f["id"])
            save_uploaded(uploaded)

            os.remove(video_path)  # DELETE LOCAL FILE
            print("Deleted local file")

            break

# ---------- RUN ----------
if __name__ == "__main__":
    import threading
    threading.Thread(target=start_server).start()

    while True:
        try:
            bot_loop()
        except Exception as e:
            print("Error:", e)
        time.sleep(POST_INTERVAL)
