import os
import requests
import time
import yt_dlp

# For testing only: token hardcoded (replace with environment variable in production!)
BOT_TOKEN = "7990330770:AAEqVKQu-G2Px0-IJqT9OOyG6-d7B-f6bc4"
URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def get_updates(offset=None):
    params = {'timeout': 100, 'offset': offset}
    resp = requests.get(URL + '/getUpdates', params=params)
    return resp.json()

def send_message(chat_id, text):
    requests.post(URL + '/sendMessage', data={'chat_id': chat_id, 'text': text})

def send_audio(chat_id, file_path):
    with open(file_path, 'rb') as f:
        requests.post(URL + '/sendAudio', data={'chat_id': chat_id}, files={'audio': f})

def download_song(query):
    ydl_opts = {
        'format': 'bestaudio/best',
        'quiet': True,
        'outtmpl': 'song.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '128',
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch1:{query}", download=True)
        title = info['entries'][0]['title']
    return "song.mp3", title

def main():
    offset = None
    print("🤖 Bot is running...")
    while True:
        try:
            updates = get_updates(offset)
            if "result" in updates:
                for item in updates["result"]:
                    offset = item["update_id"] + 1
                    if "message" in item and "text" in item["message"]:
                        chat_id = item["message"]["chat"]["id"]
                        text = item["message"]["text"]
                        print(f"Received: {text}")
                        send_message(chat_id, f"🎵 Searching for '{text}' ... please wait!")
                        try:
                            path, title = download_song(text)
                            send_message(chat_id, f"✅ Found: {title}")
                            send_audio(chat_id, path)
                            os.remove(path)
                        except Exception as e:
                            send_message(chat_id, f"❌ Error: {e}")
        except Exception as e:
            print("⚠️ Bot error:", e)
        time.sleep(2)

if _name_ == "_main_":
    main()