import json
import re
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

REPOS = ("awesome-agent-skills", "awesome-python-ecosystem")
def get(path):
    with urlopen(Request("https://api.github.com/repos/MertGedik35/" + path, headers={"User-Agent": "public-profile-updater", "Accept": "application/vnd.github+json"}), timeout=20) as response:
        return json.load(response)

rows = []
for name in REPOS:
    data = get(name)
    if data.get("private") is not False or data.get("visibility") != "public" or data.get("full_name") != "MertGedik35/" + name:
        raise RuntimeError("Repository is not an approved public source")
    try:
        release = get(name + "/releases/latest")
        tag = re.sub(r"[^a-zA-Z0-9._+/-]", "", release["tag_name"])[:80]
        latest = "[" + tag + "](https://github.com/MertGedik35/" + name + "/releases)" if tag else "—"
    except HTTPError as exc:
        if exc.code != 404:
            raise
        latest = "—"
    pulls = get(name + "/pulls?state=closed&sort=updated&direction=desc&per_page=30")
    external = [p for p in pulls if p.get("merged_at") and p.get("user") and p["user"].get("type") == "User" and p["user"]["login"].lower() != "mertgedik35"]
    recent = ", ".join("[#" + str(int(p["number"])) + "](https://github.com/MertGedik35/" + name + "/pull/" + str(int(p["number"])) + ")" for p in external[:3]) or "—"
    rows.append(f"| [{name}](https://github.com/MertGedik35/{name}) | {int(data['stargazers_count'])} | {int(data['forks_count'])} | {latest} | {recent} |")

path = Path("README.md")
old = path.read_text(encoding="utf-8")
start, end = "<!-- activity:start -->", "<!-- activity:end -->"
if old.count(start) != 1 or old.count(end) != 1:
    raise RuntimeError("Missing or duplicate markers")
block = "\n\n| Public project | Stars | Forks | Latest release | Recent community PRs |\n| --- | ---: | ---: | --- | --- |\n" + "\n".join(rows) + "\n\n"
new = old.split(start)[0] + start + block + end + old.split(end)[1]
if new != old:
    path.write_text(new, encoding="utf-8")
