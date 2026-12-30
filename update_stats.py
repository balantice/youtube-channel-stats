
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ["YOUTUBE_API_KEY"]
CHANNEL_HANDLE = "@viberefuel"
DATA_FILE = Path("channels.json")


def youtube_request(params):
    params["key"] = API_KEY
    url = (
        "https://www.googleapis.com/youtube/v3/channels?"
        + urllib.parse.urlencode(params)
    )

    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    data = youtube_request({
        "part": "snippet,statistics",
        "forHandle": CHANNEL_HANDLE
    })

    if not data.get("items"):
        raise RuntimeError(f"Channel not found: {CHANNEL_HANDLE}")

    channel = data["items"][0]
    snippet = channel["snippet"]
    stats = channel["statistics"]

    saved = {}
    if DATA_FILE.exists():
        saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    channel_id = channel["id"]

    saved[channel_id] = {
        "channelId": channel_id,
        "name": snippet["title"],
        "handle": snippet.get("customUrl", CHANNEL_HANDLE),
        "description": snippet.get("description", ""),
        "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
        "publishedAt": snippet.get("publishedAt", ""),
        "country": snippet.get("country", ""),
        "subscribers": stats.get("subscriberCount"),
        "views": stats.get("viewCount"),
        "videoCount": stats.get("videoCount"),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }

    DATA_FILE.write_text(
        json.dumps(saved, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"Updated: {snippet['title']} ({channel_id})")


if __name__ == "__main__":
    main()
