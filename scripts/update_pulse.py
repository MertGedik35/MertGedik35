"""Visualize observed public push activity, not the full contribution calendar."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from collections import Counter

def main():
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=89)
    days = Counter()
    seen = set()
    for page in range(1, 4):
        url = f"https://api.github.com/users/MertGedik35/events/public?per_page=100&page={page}"
        with urlopen(Request(url, headers={"User-Agent": "public-profile-pulse", "Accept": "application/vnd.github+json"}), timeout=20) as response:
            events = json.load(response)
        for event in events:
            if event.get("public") is not True or event.get("type") != "PushEvent" or event.get("actor", {}).get("login", "").lower() != "mertgedik35" or event["id"] in seen:
                continue
            seen.add(event["id"])
            date = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).date()
            if start <= date <= today:
                days[date] += 1
        if len(events) < 100:
            break
    palette = ["#252729", "#354627", "#57763a", "#8cb64e", "#c8fa75"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="176" viewBox="0 0 1000 176" role="img" aria-label="Observed public push events over the past 90 days">', '<rect width="1000" height="176" rx="16" fill="#101113"/>', '<text x="28" y="32" fill="#f1f0e9" font-family="Arial,sans-serif" font-size="19" font-weight="bold">PUBLIC BUILD PULSE</text>', '<text x="28" y="54" fill="#a4a6a8" font-family="Arial,sans-serif" font-size="13">Observed public push events / trailing 90 days</text>']
    for i in range(90):
        date = start + timedelta(days=i)
        count = days[date]
        x = 28 + i * 10.5
        h = 8 + min(count, 8) * 6
        parts.append(f'<rect x="{x}" y="{125-h}" width="7" height="{h}" rx="2" fill="{palette[min(count,4)]}"/>')
    parts.append('<path d="M28 130H973" stroke="#303236"/>')
    parts.append(f'<text x="28" y="151" fill="#a4a6a8" font-family="monospace" font-size="12">{start.isoformat()} / limited public event feed; gaps may reflect unavailable history</text>')
    parts.append('<rect x="28" y="65" width="2" height="65" fill="#c8fa75" opacity=".5"><animate attributeName="x" from="28" to="973" dur="14s" repeatCount="indefinite"/></rect></svg>')
    Path("assets/pulse.svg").write_text("".join(parts), encoding="utf-8")

if __name__ == "__main__":
    main()
