"""List uploads on the YouTube channel that are not yet in data.json."""
import json, os, urllib.request, xml.etree.ElementTree as ET

channel = os.environ.get("YOUTUBE_CHANNEL_ID", "").strip()
if not channel:
    raise SystemExit("Set the repository variable YOUTUBE_CHANNEL_ID (the UC... string).")

feed_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel}"
ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}

with urllib.request.urlopen(feed_url, timeout=30) as r:
    root = ET.fromstring(r.read())

with open("data.json", encoding="utf-8") as f:
    videos = json.load(f)["videos"].values()
known = {v[3] for v in videos if len(v) > 3 and v[3]}

new = []
for e in root.findall("a:entry", ns):
    vid = e.findtext("yt:videoId", namespaces=ns)
    if vid not in known:
        new.append((vid, e.findtext("a:title", namespaces=ns), e.findtext("a:published", namespaces=ns)[:10]))

with open("new_videos.md", "w", encoding="utf-8") as f:
    for vid, title, when in new:
        f.write(f"- [{title}](https://www.youtube.com/watch?v={vid}) - {when}\n")
    f.write("\nAdd these to data.json.\n")

with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
    f.write(f"new_count={len(new)}\n")
print(f"{len(new)} new video(s)")
