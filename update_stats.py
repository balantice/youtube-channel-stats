import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ["YOUTUBE_API_KEY"]
DATA_FILE = Path("channels.json")
LIST_FILE = Path("channel-list.json")


def youtube_request(params):
    params["key"] = API_KEY
    url = (
        "https://www.googleapis.com/youtube/v3/channels?"
        + urllib.parse.urlencode(params)
    )
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    handles = json.loads(LIST_FILE.read_text(encoding="utf-8"))

    saved = {}
    if DATA_FILE.exists():
        saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    for handle in handles:
        data = youtube_request({
            "part": "snippet,statistics",
            "forHandle": handle
        })

        if not data.get("items"):
            print(f"Channel not found: {handle}")
            continue

        channel = data["items"][0]
        snippet = channel["snippet"]
        stats = channel["statistics"]
        channel_id = channel["id"]

        saved[channel_id] = {
            "channelId": channel_id,
            "name": snippet["title"],
            "handle": snippet.get("customUrl", handle),
            "description": snippet.get("description", ""),
            "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
            "publishedAt": snippet.get("publishedAt", ""),
            "country": snippet.get("country", ""),
            "subscribers": stats.get("subscriberCount"),
            "views": stats.get("viewCount"),
            "videoCount": stats.get("videoCount"),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }

        print(f"Updated: {snippet['title']} ({channel_id})")

    DATA_FILE.write_text(
        json.dumps(saved, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
