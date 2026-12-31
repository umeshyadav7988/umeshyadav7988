import json
import os
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

USER = "umeshyadav7988"
def api(path):
    req = Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-stats",
    })
    with urlopen(req, timeout=30) as response:
        return json.load(response)

def card(title, rows, footer):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="420" height="230" viewBox="0 0 420 230">',
             '<rect width="420" height="230" rx="14" fill="#0f172a"/>',
             '<g font-family="Arial,sans-serif" font-size="14" fill="#e2e8f0">',
             f'<text x="22" y="32" font-size="19" font-weight="bold" fill="#5eead4">{escape(title)}</text>']
    for i, (label, value) in enumerate(rows[:5]):
        y = 62 + i * 30
        lines.append(f'<text x="22" y="{y}">{escape(str(label))}</text><text x="398" y="{y}" text-anchor="end" fill="#5eead4">{escape(str(value))}</text>')
    lines.append(f'<text x="22" y="216" font-size="11" fill="#94a3b8">{escape(footer)}</text></g></svg>')
    return "\n".join(lines) + "\n"

def main():
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["fork"] and not r["archived"] and not r["private"])
        if len(batch) < 100:
            break
        page += 1
    languages = Counter()
    for repo in repos:
        languages.update(api(f"/repos/{USER}/{repo['name']}/languages"))
    total = sum(languages.values())
    stamp = "Public repos • " + datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")
    assets = Path("assets")
    assets.mkdir(exist_ok=True)
    (assets / "overview.svg").write_text(card("GitHub overview", [
        ("Active public repositories", len(repos)),
        ("Stars earned", sum(r["stargazers_count"] for r in repos)),
        ("Forks received", sum(r["forks_count"] for r in repos)),
        ("Languages detected", len(languages)),
    ], stamp), encoding="utf-8")
    rows = [(lang, f"{count / total:.1%}") for lang, count in languages.most_common(5)] if total else [("No language data", "—")]
    (assets / "languages.svg").write_text(card("Top languages", rows, stamp + " • by bytes"), encoding="utf-8")

if __name__ == "__main__":
    main()
