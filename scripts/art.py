#!/usr/bin/env python3
"""Builds the hand-made animated SVGs in assets/.

Run:  python3 scripts/art.py
Everything is plain SVG + CSS animation (no scripts, no external fonts),
so GitHub renders it, and it calms down for people who ask for reduced motion.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import os

PREVIEW = os.environ.get("PREVIEW") == "1"  # hides typing covers for static previews

OUT = Path(__file__).resolve().parent.parent / "assets"

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
PINK = "#ff4fa3"
CYAN = "#3ee6e6"
YELLOW = "#ffd166"
GREEN = "#7ee787"
RED = "#ff7b72"
PURPLE = "#c39bff"

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"

CALM = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def pct(x):
    return f"{max(0.0, min(100.0, x)):.2f}%"


def write(name, svg):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print("wrote", name, len(svg), "bytes")


# ---------------------------------------------------------------- header
def bug(x, y, s=1.0, color=RED):
    legs = "".join(
        f'<line x1="{sx*9}" y1="{dy}" x2="{sx*19}" y2="{dy+ey}" />'
        for sx in (-1, 1)
        for dy, ey in ((-6, -5), (2, 0), (10, 6))
    )
    return f"""
    <g transform="translate({x} {y}) scale({s})">
      <g stroke="{color}" stroke-width="2.4" stroke-linecap="round">{legs}
        <line x1="-4" y1="-20" x2="-9" y2="-29"/><line x1="4" y1="-20" x2="9" y2="-29"/></g>
      <ellipse cx="0" cy="2" rx="12" ry="15" fill="{color}"/>
      <circle cx="0" cy="-15" r="7" fill="{color}"/>
      <line x1="0" y1="-11" x2="0" y2="17" stroke="{BG}" stroke-width="1.6"/>
      <circle cx="-5" cy="-2" r="2.2" fill="{BG}"/><circle cx="5" cy="7" r="2.2" fill="{BG}"/>
    </g>"""


def header():
    T = 9.0  # bug-hunt cycle in seconds
    bugs = [(790, 118), (905, 150), (820, 215)]
    squash_at = [2.0, 5.0, 8.0]
    css = []
    body = []
    for i, ((bx, by), t) in enumerate(zip(bugs, squash_at)):
        p = t / T * 100
        back = (p + 28) % 100
        if back > p:  # respawn wraps past the end
            keys = (f"0%{{transform:scale(1)}} {pct(p-2)}{{transform:scale(1)}} {pct(p)}{{transform:scale(1.45)}} "
                    f"{pct(p+2.5)}{{transform:scale(0)}} {pct(back-4)}{{transform:scale(0)}} {pct(back)}{{transform:scale(1)}} 100%{{transform:scale(1)}}")
        else:
            keys = (f"0%{{transform:scale(0)}} {pct(back-4)}{{transform:scale(0)}} {pct(back)}{{transform:scale(1)}} "
                    f"{pct(p-2)}{{transform:scale(1)}} {pct(p)}{{transform:scale(1.45)}} {pct(p+2.5)}{{transform:scale(0)}} 100%{{transform:scale(0)}}")
        css.append(f"@keyframes bug{i} {{ {keys} }}")
        css.append(f".bug{i} {{ animation: bug{i} {T}s infinite; transform-box: fill-box; transform-origin: center; }}")
        css.append(f"@keyframes fix{i} {{ 0%,{pct(p)}{{opacity:0}} {pct(p+2)}{{opacity:1;transform:translateY(0)}} {pct(p+14)}{{opacity:0;transform:translateY(-14px)}} 100%{{opacity:0}} }}")
        css.append(f".fix{i} {{ opacity:0; animation: fix{i} {T}s infinite; }}")
        body.append(f'<g class="bug{i}"><g class="wob" style="animation-delay:-{i*0.27:.2f}s">{bug(bx, by, 0.95)}</g></g>')
        body.append(f'<text class="fix{i}" x="{bx}" y="{by-34}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{GREEN}">✓ fixed</text>')

    # pointer that hunts the bugs
    stops = []
    for i, t in enumerate(squash_at):
        p = t / T * 100
        bx, by = bugs[i]
        stops.append(f"{pct(p-9)},{pct(p)} {{ transform: translate({bx+6}px, {by+4}px); }}")
    home = f"transform: translate({bugs[2][0] + 6}px, {bugs[2][1] + 4}px);"
    css.append(f"@keyframes hunt {{ 0% {{ {home} }} {' '.join(stops)} 100% {{ {home} }} }}")
    pointer = f"""
    <g class="hunt"><path d="M0 0 L0 24 L6 18 L11 29 L15 27 L10 16 L18 16 Z" fill="{TEXT}" stroke="{BG}" stroke-width="1.5"/></g>"""

    # typed bio
    rows = [
        ("by day", "writes code"),
        ("by night", "writes about it on Medium"),
        ("in between", "fixes what AI confidently got wrong"),
    ]
    fs, cw = 20, 12.0
    x0 = 62
    cycle = 15.0
    windows = [(0.4, 2.2), (2.8, 5.4), (6.0, 10.0)]
    typed = []
    for i, ((k, v), (a, b)) in enumerate(zip(rows, windows)):
        y = 214 + i * 33
        full = f"> {k:<10} : {v}"
        w = len(full) * cw
        pa, pb = a / cycle * 100, b / cycle * 100
        css.append(f"@keyframes type{i} {{ 0%,{pct(pa)} {{ transform: translateX(0); }} {pct(pb)},100% {{ transform: translateX({w+4:.0f}px); }} }}")
        css.append(f".type{i} {{ animation: type{i} {cycle}s infinite; animation-timing-function: steps({len(full)}, end); transform: translateX({w+4:.0f}px); }}")
        caret_end = windows[i + 1][0] / cycle * 100 if i + 1 < len(windows) else 100
        css.append(f"@keyframes car{i} {{ 0%,{pct(pa)} {{ opacity:0 }} {pct(pa+0.1)},{pct(caret_end)} {{ opacity:1 }} {pct(caret_end+0.1)},100% {{ opacity:0 }} }}")
        css.append(f".car{i} {{ opacity:0; animation: car{i} {cycle}s infinite; }}")
        label_end = len(f"> {k:<10} :") * cw
        typed.append(f"""
    <g>
      <text x="{x0}" y="{y}" font-family="{MONO}" font-size="{fs}" textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve"><tspan fill="{PINK}">&gt;</tspan><tspan fill="{MUTED}"> {escape(f'{k:<10}')} :</tspan><tspan fill="{TEXT}"> {escape(v)}</tspan></text>
      <g class="type{i}"><rect x="{x0-2}" y="{y-fs}" width="{w+10:.0f}" height="{fs+9}" fill="{BG}" opacity="{0 if PREVIEW else 1}"/>
        <g class="car{i}"><rect class="blink" x="{x0}" y="{y-fs+2}" width="11" height="{fs+2}" fill="{CYAN}"/></g></g>
    </g>""")
    _ = label_end

    css.append(f"@keyframes fade {{ 0%,92% {{ opacity:1 }} 97%,100% {{ opacity:0 }} }} .bio {{ animation: fade {cycle}s infinite; }}")

    # glitchy name
    name_kw = f'x="58" y="152" font-family="{SANS}" font-weight="900" font-size="96" textLength="600" lengthAdjust="spacingAndGlyphs"'
    css.append("""
@keyframes gl1 { 0%,86%,100% { transform: translate(0,0); } 87% { transform: translate(-7px,2px); } 89% { transform: translate(5px,-3px); } 91% { transform: translate(-3px,1px); } 93% { transform: translate(0,0); } }
@keyframes gl2 { 0%,86%,100% { transform: translate(0,0); } 87% { transform: translate(7px,-2px); } 89% { transform: translate(-5px,3px); } 91% { transform: translate(4px,0); } 93% { transform: translate(0,0); } }
@keyframes slice { 0%,86%,100% { transform: translateX(0); opacity:0; } 87% { transform: translateX(18px); opacity:1; } 89% { transform: translateX(-12px); opacity:1; } 91% { transform: translateX(6px); opacity:1; } 92% { opacity:0; } }
.gl1 { animation: gl1 4.5s infinite steps(1,end); } .gl2 { animation: gl2 4.5s infinite steps(1,end); }
.slice { opacity:0; animation: slice 4.5s infinite steps(1,end); }
@keyframes blink { 0%,49% { opacity:1 } 50%,100% { opacity:0 } } .blink { animation: blink 1s infinite; }
@keyframes wob { from { transform: rotate(-9deg); } to { transform: rotate(9deg); } }
.wob { animation: wob .55s infinite alternate ease-in-out; transform-box: fill-box; transform-origin: center; }
.hunt { animation: hunt 9s infinite cubic-bezier(.6,0,.3,1); transform: translate(826px, 219px); }
@keyframes load { 0% { transform: scaleX(0); } 55% { transform: scaleX(.99); } 100% { transform: scaleX(.99); } }
.load { animation: load 7s infinite ease-out; transform-box: fill-box; transform-origin: left; transform: scaleX(.99); }
@keyframes shake { 0%,70%,100% { transform: translateX(0); } 72% { transform: translateX(-2px); } 74% { transform: translateX(2px); } 76% { transform: translateX(-2px); } 78% { transform: translateX(0); } }
.shake { animation: shake 7s infinite; }
@keyframes t99 { 0%,64% { opacity:1 } 66%,95% { opacity:0 } 100% { opacity:1 } } .t99 { animation: t99 7s infinite; }
@keyframes tship { 0%,64% { opacity:0 } 66%,95% { opacity:1 } 100% { opacity:0 } } .tship { opacity:0; animation: tship 7s infinite; }
@keyframes pulse { 0%,100% { opacity:.35 } 50% { opacity:1 } } .pulse { animation: pulse 2s infinite; }
""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 330" width="1000" height="330" role="img" aria-labelledby="t d">
  <title id="t">Sanjeevani</title>
  <desc id="d">By day I write code, by night I write about it on Medium, and in between I fix what AI confidently got wrong.</desc>
  <style>
{chr(10).join(css)}
{CALM}
  </style>
  <defs>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity=".045"/></pattern>
    <radialGradient id="glow" cx="78%" cy="45%" r="45%"><stop offset="0" stop-color="{PINK}" stop-opacity=".18"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
    <clipPath id="band"><rect x="40" y="96" width="680" height="22"/></clipPath>
  </defs>
  <rect x="1" y="1" width="998" height="328" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>
  <rect x="1" y="1" width="998" height="328" rx="18" fill="url(#grid)"/>
  <rect x="1" y="1" width="998" height="328" rx="18" fill="url(#glow)"/>
  <circle cx="30" cy="28" r="6" fill="#ff5f57"/><circle cx="50" cy="28" r="6" fill="#febc2e"/><circle cx="70" cy="28" r="6" fill="#28c840"/>
  <text x="96" y="33" font-family="{MONO}" font-size="13" fill="{MUTED}">~/sanjeevani — zsh — 80×24</text>

  <g class="shake" font-family="{MONO}" font-size="12">
    <text x="704" y="33" fill="{MUTED}">loading personality</text>
    <rect x="850" y="23" width="110" height="12" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
    <rect class="load" x="852" y="25" width="106" height="8" rx="4" fill="{PINK}"/>
    <text class="t99" x="968" y="33" fill="{TEXT}">99%</text>
    <text class="tship" x="968" y="33" fill="{YELLOW}">eh</text>
  </g>

  <text {name_kw} fill="{CYAN}" opacity=".9" class="gl1">SANJEEVANI</text>
  <text {name_kw} fill="{PINK}" opacity=".9" class="gl2">SANJEEVANI</text>
  <text {name_kw} fill="{TEXT}">SANJEEVANI</text>
  <g clip-path="url(#band)"><text {name_kw} fill="{YELLOW}" class="slice">SANJEEVANI</text></g>
  <g class="pulse"><circle cx="672" cy="146" r="7" fill="{GREEN}"/></g>
  <text x="62" y="178" font-family="{MONO}" font-size="14" fill="{MUTED}">// human. writes code, writes about code, un-writes AI's code.</text>

  <g class="bio">{''.join(typed)}
  </g>

  {''.join(body)}
  {pointer}
  <text x="868" y="300" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">bugs respawn. so do I.</text>
</svg>"""
    write("header.svg", svg)


# ---------------------------------------------------------------- terminal
def terminal():
    PROMPT = "sanjeevani@laptop ~ $"
    lines = [
        ("cmd", 'ai "write me a debounce for the search box"'),
        ("ai", "AI › Sure! Here is a perfect, production-ready debounce:"),
        ("bad", "     const debounce = (fn, ms) => (...a) => setTimeout(() => fn(...a), ms);"),
        ("ai", "AI › I am 100% confident this is correct."),
        ("cmd", 'type "hello" into the search box'),
        ("err", "✗ 5 keystrokes, 5 API calls. Nothing ever gets cancelled."),
        ("cmd", "fix --by-hand"),
        ("good", "     let t; const debounce = (fn, ms) => (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };"),
        ("ok", "✓ 5 keystrokes, 1 API call. Search box saved. Coffee level: critical."),
        ("ai", "AI › Great catch! That is exactly what I meant."),
        ("end", ""),
    ]
    colors = {"ai": PINK, "bad": YELLOW, "err": RED, "good": GREEN, "ok": GREEN}
    fs, cw, lh = 14, 8.4, 25
    x0, y0 = 26, 70
    cycle = 24.0
    t = 0.6
    css, rows = [], []
    for i, (kind, txt) in enumerate(lines):
        y = y0 + i * lh
        start = t
        if kind in ("cmd", "end"):
            dur = min(1.7, 0.045 * max(len(txt), 4))
            t += dur + 0.7
        else:
            t += 0.9 if kind != "ai" else 1.1
        ps = start / cycle * 100
        css.append(f"@keyframes l{i} {{ 0%,{pct(ps)} {{ opacity:0 }} {pct(ps+0.2)},94% {{ opacity:1 }} 97%,100% {{ opacity:0 }} }}")
        css.append(f".l{i} {{ animation: l{i} {cycle}s infinite; }}")
        if kind in ("cmd", "end"):
            px = x0 + (len(PROMPT) + 1) * cw
            w = len(txt) * cw
            pe = (start + dur) / cycle * 100
            if txt:
                css.append(f"@keyframes c{i} {{ 0%,{pct(ps)} {{ transform: translateX(0) }} {pct(pe)},100% {{ transform: translateX({w+2:.0f}px) }} }}")
                css.append(f".c{i} {{ animation: c{i} {cycle}s infinite; animation-timing-function: steps({len(txt)}, end); transform: translateX({w+2:.0f}px); }}")
            content = (f'<text x="{x0}" y="{y}" fill="{GREEN}" textLength="{len(PROMPT)*cw:.0f}" lengthAdjust="spacingAndGlyphs">{PROMPT}</text>'
                       + (f'<text x="{px:.0f}" y="{y}" fill="{TEXT}" textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(txt)}</text>' if txt else ''))
            cover = (f'<g class="c{i}"><rect x="{px-1:.0f}" y="{y-fs}" width="{w+14:.0f}" height="{lh}" fill="{PANEL}" opacity="{0 if PREVIEW else 1}"/>'
                     f'<rect class="blink" x="{px:.0f}" y="{y-fs+1}" width="8" height="{fs+3}" fill="{CYAN}" opacity=".9"/></g>') if txt else \
                    f'<rect class="blink" x="{px:.0f}" y="{y-fs+1}" width="8" height="{fs+3}" fill="{CYAN}"/>'
            rows.append(f'<g class="l{i}">{content}{cover}</g>')
        else:
            rows.append(f'<g class="l{i}"><text x="{x0}" y="{y}" fill="{colors[kind]}" xml:space="preserve">{escape(txt)}</text></g>')
    h = y0 + len(lines) * lh
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" width="1000" height="{h}" role="img" aria-labelledby="t d">
  <title id="t">A typical pair-programming session with AI</title>
  <desc id="d">The AI writes a debounce that never clears its timer and says it is 100% confident. Five keystrokes cause five API calls. Sanjeevani fixes it by hand with clearTimeout, and the AI replies that this is exactly what it meant.</desc>
  <style>
@keyframes blink {{ 0%,49% {{ opacity:1 }} 50%,100% {{ opacity:0 }} }} .blink {{ animation: blink 1s infinite; }}
{chr(10).join(css)}
{CALM}
  </style>
  <rect x="1" y="1" width="998" height="{h-2}" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="2"/>
  <path d="M1 15 a14 14 0 0 1 14 -14 H985 a14 14 0 0 1 14 14 V38 H1 Z" fill="#1f242c"/>
  <circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
  <text x="500" y="25" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">pair-programming-with-ai.session  (based on a true story, many times)</text>
  <g font-family="{MONO}" font-size="{fs}">
  {chr(10).join(rows)}
  </g>
</svg>"""
    write("terminal.svg", svg)


# ---------------------------------------------------------------- table tennis
def paddle(x, y, color, flip=False):
    sx = -1 if flip else 1
    return f"""<g transform="translate({x} {y}) scale({sx} 1)">
      <rect x="-4" y="20" width="8" height="26" rx="3" fill="#a37b4f"/>
      <ellipse cx="0" cy="0" rx="17" ry="24" fill="{color}" stroke="#00000055" stroke-width="2"/></g>"""


def pingpong():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 250" width="1000" height="250" role="img" aria-labelledby="t d">
  <title id="t">Table tennis: Sanjeevani 11, Bugs 0</title>
  <desc id="d">An endless table tennis rally between Sanjeevani and a bug. The scoreboard reads Sanjeevani 11, Bugs 0. The bugs keep appealing and keep losing.</desc>
  <style>
@keyframes bx {{ from {{ transform: translateX(0); }} to {{ transform: translateX(740px); }} }}
@keyframes by {{ 0% {{ transform: translateY(0); animation-timing-function: ease-in; }} 68% {{ transform: translateY(52px); animation-timing-function: ease-out; }} 100% {{ transform: translateY(0); }} }}
.bx {{ animation: bx 1.1s infinite alternate linear; transform: translateX(370px); }}
.by {{ animation: by 1.1s infinite; }}
@keyframes swingL {{ 0% {{ transform: rotate(-28deg); }} 14%,86% {{ transform: rotate(4deg); }} 100% {{ transform: rotate(-28deg); }} }}
.swL {{ animation: swingL 2.2s infinite; transform-box: fill-box; transform-origin: 50% 90%; }}
.swR {{ animation: swingL 2.2s infinite; animation-delay: -1.1s; transform-box: fill-box; transform-origin: 50% 90%; }}
@keyframes zero {{ 0%,78% {{ opacity:1 }} 79%,90% {{ opacity:0 }} 91%,100% {{ opacity:1 }} }}
@keyframes appeal {{ 0%,78% {{ opacity:0 }} 79%,90% {{ opacity:1 }} 91%,100% {{ opacity:0 }} }}
.zero {{ animation: zero 6s infinite; }} .appeal {{ opacity:0; animation: appeal 6s infinite; }}
@keyframes rej {{ 0%,90% {{ opacity:0 }} 91%,99% {{ opacity:1 }} 100% {{ opacity:0 }} }} .rej {{ opacity:0; animation: rej 6s infinite; }}
@keyframes wob {{ from {{ transform: rotate(-8deg); }} to {{ transform: rotate(8deg); }} }}
.wob {{ animation: wob .5s infinite alternate; transform-box: fill-box; transform-origin: center; }}
{CALM}
  </style>
  <rect x="1" y="1" width="998" height="248" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>
  <g font-family="{MONO}" text-anchor="middle">
    <rect x="360" y="16" width="280" height="44" rx="8" fill="{PANEL}" stroke="{BORDER}"/>
    <text x="440" y="46" font-size="22" font-weight="700" fill="{TEXT}">ME 11</text>
    <text x="500" y="46" font-size="22" fill="{MUTED}">:</text>
    <text class="zero" x="560" y="46" font-size="22" font-weight="700" fill="{RED}">0 BUGS</text>
    <text class="appeal" x="560" y="46" font-size="22" font-weight="700" fill="{YELLOW}">1? BUGS</text>
    <text class="rej" x="500" y="80" font-size="12" fill="{MUTED}">appeal rejected. the ball was out.</text>
  </g>
  <!-- table -->
  <rect x="110" y="178" width="780" height="10" rx="2" fill="#1f6feb"/>
  <rect x="110" y="178" width="780" height="2" fill="#ffffff" opacity=".7"/>
  <rect x="497" y="150" width="6" height="30" fill="{MUTED}"/>
  <rect x="150" y="188" width="8" height="42" fill="#30363d"/><rect x="842" y="188" width="8" height="42" fill="#30363d"/>
  <!-- players -->
  <g class="swL">{paddle(88, 126, PINK)}</g>
  <g class="swR">{paddle(912, 126, RED, flip=True)}</g>
  <text x="88" y="218" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{PINK}">me</text>
  <g class="wob"><g transform="translate(912 214) scale(.5)">
      <ellipse cx="0" cy="2" rx="12" ry="15" fill="{RED}"/><circle cx="0" cy="-15" r="7" fill="{RED}"/>
      <circle cx="-5" cy="-2" r="2.2" fill="{BG}"/><circle cx="5" cy="7" r="2.2" fill="{BG}"/></g></g>
  <!-- ball -->
  <g class="bx"><g class="by"><circle cx="128" cy="118" r="7" fill="{YELLOW}"/></g></g>
  <text x="500" y="238" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">fun fact: I play table tennis. so far the bugs have not won a single point.</text>
</svg>"""
    write("pingpong.svg", svg)


# ---------------------------------------------------------------- featured cards
def card_tools():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 210" width="490" height="210" role="img" aria-labelledby="t d">
  <title id="t">best-ai-tools-for-developers</title>
  <desc id="d">A curated list of 73 AI tools worth a developer's time, in 11 sections, each checked in December 2026.</desc>
  <style>
@keyframes dash {{ to {{ stroke-dashoffset: -400; }} }} .run {{ animation: dash 6s linear infinite; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }} .spin {{ animation: spin 9s linear infinite; transform-box: fill-box; transform-origin: center; }}
{CALM}
  </style>
  <rect x="2" y="2" width="486" height="206" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="2"/>
  <rect class="run" x="2" y="2" width="486" height="206" rx="14" fill="none" stroke="{CYAN}" stroke-width="2" stroke-dasharray="60 340" stroke-linecap="round"/>
  <g transform="translate(46 54)" class="spin"><path d="M0 -20 L5 -5 L20 0 L5 5 L0 20 L-5 5 L-20 0 L-5 -5 Z" fill="{YELLOW}"/></g>
  <text x="82" y="50" font-family="{MONO}" font-size="12" fill="{MUTED}">public repo · fresh</text>
  <text x="82" y="72" font-family="{SANS}" font-size="21" font-weight="700" fill="{TEXT}">best-ai-tools-for-developers</text>
  <g font-family="{SANS}" font-size="15" fill="{TEXT}">
    <text x="26" y="112">73 AI tools that are actually worth your time,</text>
    <text x="26" y="134">sorted into 11 sections and checked in Dec 2026.</text>
  </g>
  <g font-family="{MONO}" font-size="12">
    <rect x="26" y="152" width="112" height="24" rx="12" fill="#3ee6e6" fill-opacity=".14"/><text x="82" y="168" text-anchor="middle" fill="{CYAN}">coding agents</text>
    <rect x="146" y="152" width="104" height="24" rx="12" fill="#ff4fa3" fill-opacity=".14"/><text x="198" y="168" text-anchor="middle" fill="{PINK}">code review</text>
    <rect x="258" y="152" width="114" height="24" rx="12" fill="#ffd166" fill-opacity=".14"/><text x="315" y="168" text-anchor="middle" fill="{YELLOW}">local models</text>
    <text x="464" y="168" text-anchor="end" fill="{GREEN}">open →</text>
  </g>
</svg>"""
    write("card-ai-tools.svg", svg)


def card_secret():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 210" width="490" height="210" role="img" aria-labelledby="t d">
  <title id="t">Classified project</title>
  <desc id="d">A redacted card for a project that is still private: something for frontend developers heading into AI. Declassified soon.</desc>
  <style>
@keyframes peekA {{ 0%,40% {{ opacity:1 }} 42%,52% {{ opacity:0 }} 54%,100% {{ opacity:1 }} }}
@keyframes peekB {{ 0%,72% {{ opacity:1 }} 74%,84% {{ opacity:0 }} 86%,100% {{ opacity:1 }} }}
.pa {{ animation: peekA 7s infinite; }} .pb {{ animation: peekB 7s infinite; }}
@keyframes stamp {{ 0%,6% {{ transform: scale(2.2) rotate(-14deg); opacity:0 }} 10% {{ transform: scale(.95) rotate(-14deg); opacity:1 }} 12%,100% {{ transform: scale(1) rotate(-14deg); opacity:1 }} }}
.stamp {{ animation: stamp 7s infinite; transform-box: fill-box; transform-origin: center; transform: rotate(-14deg); }}
{CALM}
  </style>
  <rect x="2" y="2" width="486" height="206" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="2" stroke-dasharray="7 5"/>
  <text x="26" y="50" font-family="{MONO}" font-size="12" fill="{MUTED}">private repo · eyes only</text>
  <text x="26" y="76" font-family="{SANS}" font-size="21" font-weight="700" fill="{TEXT}">project</text>
  <rect x="112" y="58" width="128" height="22" rx="3" fill="{MUTED}" fill-opacity=".55"/>
  <g font-family="{SANS}" font-size="15" fill="{TEXT}">
    <text x="26" y="116">A <tspan fill="{PINK}">roadmap</tspan> for frontend devs who want to</text>
    <text x="26" y="138"><tspan fill="{CYAN}">level up</tspan> into AI. Stages, checklists,</text>
    <text x="26" y="160">the lot.</text>
  </g>
  <rect class="pa" x="39" y="101" width="64" height="20" rx="2" fill="#000"/>
  <rect class="pb" x="24" y="123" width="60" height="20" rx="2" fill="#000"/>
  <g class="stamp"><g transform="translate(372 168)">
    <rect x="-98" y="-22" width="196" height="44" rx="6" fill="none" stroke="{RED}" stroke-width="3"/>
    <text x="0" y="9" text-anchor="middle" font-family="{MONO}" font-size="24" font-weight="700" fill="{RED}" letter-spacing="3">CLASSIFIED</text></g></g>
  <text x="26" y="184" font-family="{MONO}" font-size="12" fill="{YELLOW}">status: declassified soon</text>
</svg>"""
    write("card-secret.svg", svg)


if __name__ == "__main__":
    header()
    terminal()
    pingpong()
    card_tools()
    card_secret()
