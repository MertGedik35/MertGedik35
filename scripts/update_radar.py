"""Refresh a small, public discovery feed from the personal website."""
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, quote
from datetime import datetime, timezone
import html

URL = "https://mertgedik35.github.io/data/radar.json"
CATEGORIES = {"research": ("Research", "arxiv.org"), "models": ("AI models", "huggingface.co"), "github": ("Developer tools", "github.com")}
def render(data):
    rows = []
    for key, (label, host) in CATEGORIES.items():
        source = data["sources"][key]
        stamp = datetime.fromisoformat(source["updated"])
        age = datetime.now(timezone.utc) - stamp
        if not 0 <= age.total_seconds() <= 172800:
            continue
        for item in source["items"]:
            url = urlsplit(item["url"])
            if url.scheme != "https" or url.netloc != host:
                continue
            title = " ".join(str(item["title"]).split())[:110]
            if not title:
                continue
            safe = html.escape(title).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace("*", "&#42;").replace("`", "&#96;")
            link = quote(item["url"], safe=":/?=&%#-._~")
            rows.append(f"| {label} | [{safe}]({link}) | {stamp.date().isoformat()} |")
            break
    if not rows:
        raise ValueError("No fresh public discovery entries")
    return "\n\n| Explore | Discovery | Source date (UTC) |\n| :--- | :--- | :--- |\n" + "\n".join(rows) + "\n\n"

def main():
    with urlopen(Request(URL, headers={"User-Agent": "public-profile-radar"}), timeout=20) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Feed too large")
    block = render(json.loads(raw))
    path = Path("README.md")
    old = path.read_text(encoding="utf-8")
    start, end = "<!-- radar:start -->", "<!-- radar:end -->"
    if old.count(start) != 1 or old.count(end) != 1:
        raise ValueError("Invalid markers")
    before, rest = old.split(start)
    _, after = rest.split(end)
    path.write_text(before + start + block + end + after, encoding="utf-8")

if __name__ == "__main__":
    main()
