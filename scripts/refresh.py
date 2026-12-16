#!/usr/bin/env python3
"""Keeps the profile alive. Run by .github/workflows/refresh.yml.

1. Pulls my latest Medium stories from the public RSS feed into README.md.
2. Redraws assets/stats.svg from public GitHub data.
3. Resets the "days since AI was confidently wrong" sign to 0. Every day.

Anything that fails is skipped, and the old version stays.
Only standard library, so the workflow needs no installs.
"""
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Asia/Kolkata")
except Exception:  # pragma: no cover
    TZ = timezone.utc

ROOT = Path(__file__).resolve().parent.parent
USER = "Sanjeevani15"
MEDIUM_FEED = "https://medium.com/feed/@sanjeevanibhandari3"
README = ROOT / "README.md"
ASSETS = ROOT / "assets"

BG, PANEL, BORDER = "#0d1117", "#161b22", "#30363d"
TEXT, MUTED = "#e6edf3", "#8b949e"
PINK, CYAN, YELLOW, GREEN, RED = "#ff4fa3", "#3ee6e6", "#ffd166", "#7ee787", "#ff7b72"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
CALM = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"
LANG_COLORS = [PINK, CYAN, YELLOW, GREEN, "#c39bff", MUTED]

TODAY = datetime.now(TZ)


def get(url, accept="application/json"):
    headers = {"User-Agent": "profile-readme-refresh", "Accept": accept}
    token = os.environ.get("GH_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def write_if_changed(path, text):
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != text:
        path.write_text(text, encoding="utf-8")
        print("updated", path.relative_to(ROOT))


# ------------------------------------------------------------------ medium
def md_escape(s):
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"([\\\[\]<>|*_`])", r"\\\1", s)


def medium():
    try:
        raw = get(MEDIUM_FEED, accept="application/rss+xml, application/xml, text/xml")
        root = ET.fromstring(raw)
    except Exception as e:
        print("medium: skipped,", e)
        return
    rows = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").split("?")[0].strip()
        if not title or not link.startswith("https://"):
            continue
        try:
            when = parsedate_to_datetime(item.findtext("pubDate") or "").astimezone(TZ).strftime("%d %b %Y")
        except Exception:
            when = ""
        rows.append(f"- [{md_escape(title)}]({link})" + (f" <sub>· {when}</sub>" if when else ""))
        if len(rows) == 5:
            break
    if not rows:
        print("medium: feed had no stories, left as is")
        return
    text = README.read_text(encoding="utf-8")
    block = "<!-- MEDIUM:START -->\n" + "\n".join(rows) + "\n<!-- MEDIUM:END -->"
    new = re.sub(r"<!-- MEDIUM:START -->.*?<!-- MEDIUM:END -->", lambda m: block, text, flags=re.S)
    write_if_changed(README, new)


# ------------------------------------------------------------------ stats
def github_data():
    fixture = os.environ.get("STATS_FIXTURE")
    if fixture:
        return json.loads(Path(fixture).read_text())
    user = json.loads(get(f"https://api.github.com/users/{USER}"))
    repos = []
    for page in range(1, 6):
        batch = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}"))
        repos += batch
        if len(batch) < 100:
            break
    return {"followers": user.get("followers", 0), "repos": repos}


def stats():
    try:
        data = github_data()
    except Exception as e:
        print("stats: skipped,", e)
        return
    own = [r for r in data["repos"] if not r.get("fork") and not r.get("private")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    langs = Counter(r["language"] for r in own if r.get("language"))
    top = langs.most_common(5)
    other = sum(langs.values()) - sum(n for _, n in top)
    if other:
        top.append(("Other", other))
    total = sum(n for _, n in top) or 1
    latest = max((r for r in own if r["name"].lower() != USER.lower()),
                 key=lambda r: r.get("pushed_at") or "", default=None)

    nums = [("public repos", len(own), PINK), ("stars earned" if stars else "stars. be the first", stars, YELLOW), ("followers", data["followers"], CYAN)]
    cells = "".join(
        f'<text x="{40 + i*150}" y="98" font-family="{SANS}" font-size="44" font-weight="800" fill="{c}">{n}</text>'
        f'<text x="{40 + i*150}" y="124" font-family="{MONO}" font-size="13" fill="{MUTED}">{escape(label)}</text>'
        for i, (label, n, c) in enumerate(nums))

    bar, legend, x = [], [], 520.0
    width = 440.0
    for i, (name, n) in enumerate(top):
        w = width * n / total
        bar.append(f'<rect x="{x:.1f}" y="64" width="{max(w - 2, 1):.1f}" height="16" fill="{LANG_COLORS[i]}"/>')
        x += w
        col, row = i % 3, i // 3
        legend.append(
            f'<circle cx="{526 + col*148}" cy="{106 + row*24}" r="5" fill="{LANG_COLORS[i]}"/>'
            f'<text x="{538 + col*148}" y="{111 + row*24}" font-family="{MONO}" font-size="13" fill="{TEXT}">{escape(name)} '
            f'<tspan fill="{MUTED}">{round(100*n/total)}%</tspan></text>')
    latest_txt = f"latest push: {latest['name']}" if latest else ""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 200" width="1000" height="200" role="img" aria-labelledby="t d">
  <title id="t">GitHub stats</title>
  <desc id="d">{len(own)} public repositories, {stars} stars, {data['followers']} followers. Most used languages: {escape(', '.join(n for n, _ in top))}.</desc>
  <style>
@keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
.bar {{ animation: grow 1.6s cubic-bezier(.2,.8,.2,1) both; transform-box: fill-box; transform-origin: left; }}
{CALM}
  </style>
  <rect x="1" y="1" width="998" height="198" rx="16" fill="{PANEL}" stroke="{BORDER}" stroke-width="2"/>
  <text x="40" y="40" font-family="{MONO}" font-size="13" fill="{MUTED}">$ gh stats --honest</text>
  <text x="520" y="40" font-family="{MONO}" font-size="13" fill="{MUTED}">languages, by number of repos</text>
  {cells}
  <clipPath id="r"><rect x="520" y="64" width="{width:.0f}" height="16" rx="8"/></clipPath>
  <g class="bar" clip-path="url(#r)">{''.join(bar)}</g>
  {''.join(legend)}
  <text x="40" y="176" font-family="{MONO}" font-size="12" fill="{MUTED}">{escape(latest_txt)}</text>
  <text x="960" y="176" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">counted by a robot on {TODAY.strftime('%d %b %Y')}</text>
</svg>
"""
    write_if_changed(ASSETS / "stats.svg", svg)


# ------------------------------------------------------------------ the sign
def incident():
    day = TODAY.strftime("%d %b %Y").upper()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 210" width="1000" height="210" role="img" aria-labelledby="t d">
  <title id="t">Days since AI was confidently wrong: 0</title>
  <desc id="d">A workplace safety sign. Days since AI was confidently wrong: 0. Last incident: {day}, today, again. A robot resets it every day.</desc>
  <style>
@keyframes roll {{ 0%,62% {{ transform: translateY(0); }} 70%,78% {{ transform: translateY(-96px); }} 79%,100% {{ transform: translateY(0); }} }}
.roll {{ animation: roll 6s infinite cubic-bezier(.5,0,.3,1); }}
@keyframes flash {{ 0%,78% {{ opacity:0 }} 79% {{ opacity:.9 }} 88%,100% {{ opacity:0 }} }}
.flash {{ opacity:0; animation: flash 6s infinite; }}
@keyframes reset {{ 0%,78% {{ opacity:0 }} 79%,92% {{ opacity:1 }} 96%,100% {{ opacity:0 }} }}
.reset {{ opacity:0; animation: reset 6s infinite; }}
@keyframes hope {{ 0%,64% {{ opacity:0 }} 68%,77% {{ opacity:1 }} 78%,100% {{ opacity:0 }} }}
.hope {{ opacity:0; animation: hope 6s infinite; }}
{CALM}
  </style>
  <defs>
    <pattern id="hz" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="28" height="28" fill="{YELLOW}"/><rect width="14" height="28" fill="#111"/></pattern>
    <clipPath id="win"><rect x="770" y="36" width="160" height="110" rx="10"/></clipPath>
  </defs>
  <rect x="1" y="1" width="998" height="208" rx="16" fill="url(#hz)"/>
  <rect x="16" y="16" width="968" height="178" rx="10" fill="#111"/>
  <g font-family="{SANS}" font-weight="900" fill="{TEXT}">
    <text x="48" y="78" font-size="38" letter-spacing="1">DAYS SINCE AI WAS</text>
    <text x="48" y="124" font-size="38" letter-spacing="1" fill="{YELLOW}">CONFIDENTLY WRONG</text>
  </g>
  <rect x="770" y="36" width="160" height="110" rx="10" fill="#1b1b1b" stroke="#333" stroke-width="2"/>
  <g clip-path="url(#win)"><g class="roll" font-family="{MONO}" font-weight="700" font-size="92" text-anchor="middle" fill="{RED}">
    <text x="850" y="124">0</text><text x="850" y="220">1</text></g></g>
  <rect class="flash" x="770" y="36" width="160" height="110" rx="10" fill="{RED}"/>
  <text class="hope" x="850" y="166" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{GREEN}">a whole day? surely...</text>
  <text class="reset" x="850" y="166" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{RED}">nope. reset.</text>
  <text x="48" y="166" font-family="{MONO}" font-size="14" fill="{MUTED}">last incident: <tspan fill="{TEXT}">{day}</tspan> (today. again.)  ·  record: 0 days</text>
</svg>
"""
    write_if_changed(ASSETS / "incident.svg", svg)


if __name__ == "__main__":
    jobs = sys.argv[1:] or ["incident", "stats", "medium"]
    for job in jobs:
        {"incident": incident, "stats": stats, "medium": medium}[job]()
