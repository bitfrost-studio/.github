#!/usr/bin/env python3
"""Baut profile/assets/stats-dark.svg und stats-light.svg für die Org aus der GitHub API.
Läuft täglich per GitHub Action (.github/workflows/stats.yml). Zählt nur öffentliche Daten."""
import base64, json, os, pathlib, urllib.request
from datetime import datetime, timezone
from html import escape

ORG = os.environ.get("STATS_ORG", "bitfrost-studio")
OUT = pathlib.Path(__file__).resolve().parent.parent / "profile" / "assets"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "profile-stats",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def collect():
    if os.environ.get("STATS_MOCK"):
        return json.loads(pathlib.Path(os.environ["STATS_MOCK"]).read_text())
    repos, page = [], 1
    while True:
        batch = api(f"/orgs/{ORG}/repos?type=public&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    repos = [r for r in repos if not r["fork"] and r["name"] != ".github"]
    langs = {}
    for r in repos:
        if r["language"]:
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    commits = sum(contributor_commits(r["name"]) for r in repos)
    members = len(api(f"/orgs/{ORG}/public_members?per_page=100"))
    return dict(commits=commits, repos=len(repos), stars=sum(r["stargazers_count"] for r in repos),
                members=members, langs=langs)

def contributor_commits(repo):
    """Commits im Standard-Branch, über die Contributors-Liste (ohne Bots)."""
    try:
        people = api(f"/repos/{ORG}/{repo}/contributors?per_page=100")
    except Exception:
        return 0  # leeres Repo
    return sum(p["contributions"] for p in people or [] if p.get("type") != "Bot")

# Palette wie das BitFrost-Logo (Polarlicht), Schrift Monocraft
FONT = base64.b64encode((pathlib.Path(__file__).resolve().parent.parent / "profile/assets/fonts/Monocraft.woff2").read_bytes()).decode()
PALETTE = ["#7df9ff", "#5ad1ff", "#4f9dff", "#6b6bff", "#9b5cff", "#c86bff"]  # Polarlicht wie im Logo
THEMES = {"light": dict(bg="#eef6ff", ink="#0b1020", mut="#4f5f80", shadow="#c9dcf2", track="#d6e6f8"),
          "dark": dict(bg="#0b1020", ink="#d6ecff", mut="#8fa6c8", shadow="#05070f", track="#1d2a55")}


def card(d, t):
    W, H, S = 900, 216, 8  # S = harter Pixel-Schatten
    cw, ch = W - S, H - S
    nums = [("Commits", d["commits"]), ("Public repos", d["repos"]), ("Stars", d["stars"]), ("Members", d["members"])]
    cells = []
    for i, (label, n) in enumerate(nums):
        x = 36 + i * 140
        cells.append(f'<text x="{x}" y="104" class="n">{n:,}</text><text x="{x}" y="130" class="l">{escape(label)}</text>')
    top = sorted(d["langs"].items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    total = sum(v for _, v in top) or 1
    if not top:
        legend_empty = f'<text x="610" y="96" class="l">First projects coming soon</text>'
    else:
        legend_empty = ""
    bx, bw, y = 610, 240, 58
    bar, legend, x = [], [], bx
    for i, (lang, v) in enumerate(top):
        c = PALETTE[i % len(PALETTE)]
        w = round(bw * v / total)
        bar.append(f'<rect x="{x}" y="{y}" width="{w}" height="12" fill="{c}"/>')
        x += w
        ly = 96 + i * 20
        legend.append(f'<rect x="{bx}" y="{ly - 9}" width="9" height="9" fill="{c}" stroke="{t['ink']}" stroke-width="1"/>'
                      f'<text x="{bx + 18}" y="{ly}" class="l">{escape(lang)}</text>'
                      f'<text x="{bx + bw}" y="{ly}" class="l" text-anchor="end">{v} repo{"" if v == 1 else "s"}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats for {ORG}">
<style>@font-face{{font-family:'Monocraft';src:url(data:font/woff2;base64,{FONT}) format('woff2')}}
.n{{font-family:'Monocraft',monospace;font-size:36px;fill:{t['ink']}}}.l{{font-family:'Monocraft',monospace;font-size:13px;fill:{t['mut']}}}.h{{font-family:'Monocraft',monospace;font-size:18px;fill:{t['ink']}}}</style>
<rect x="{S}" y="{S}" width="{cw}" height="{ch}" fill="{t['shadow']}"/>
<rect x="2" y="2" width="{cw - 4}" height="{ch - 4}" fill="{t['bg']}" stroke="{t['ink']}" stroke-width="4"/>
<text x="36" y="44" class="h">Activity</text><text x="{bx}" y="44" class="h">Languages</text>
{''.join(cells)}
<rect x="{bx}" y="{y}" width="{bw}" height="12" fill="{t['track']}"/>{''.join(bar)}<rect x="{bx}" y="{y}" width="{bw}" height="12" fill="none" stroke="{t['ink']}" stroke-width="2"/>
{''.join(legend)}{legend_empty}
<text x="36" y="{ch - 22}" class="l">Public data only · updated {datetime.now(timezone.utc):%d %b %Y}</text>
</svg>'''


def main():
    d = collect()
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"stats-{name}.svg").write_text(card(d, t), encoding="utf-8")
    print(json.dumps(d))

if __name__ == "__main__":
    main()
