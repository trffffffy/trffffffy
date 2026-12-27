"""Builds README.md and every SVG from config.json. Run with --demo to preview using fake data."""
import json, os, random, sys, datetime, urllib.request
from html import escape
from pathlib import Path

C = json.loads(Path("config.json").read_text(encoding="utf-8"))
USER = os.environ.get("GITHUB_REPOSITORY_OWNER") or C["username"]
OUT = Path("assets"); OUT.mkdir(exist_ok=True)
FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
THEMES = {
  "dark":  dict(bg="#1f1f24", bar="#2b2b31", line="#3a3a42", text="#f5f5f7", dim="#a1a1aa",
                accent="#6cb6ff", pink="#ff7ab2", orange="#ffa14f", green="#32d74b",
                cells=["#2e2e35", "#1d4f7a", "#2a72b5", "#46a0ee", "#9bd0ff"]),
  "light": dict(bg="#ffffff", bar="#f1f1f4", line="#d9d9de", text="#1d1d1f", dim="#62626a",
                accent="#0066cc", pink="#ad1d72", orange="#b04a00", green="#1c8a36",
                cells=["#ececf0", "#bcdcfb", "#7ab8f2", "#2f8ae0", "#0a5299"]),
}

def window(w, h, title, body, t, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<style>text{{font-family:{FONT}}} .m{{font-family:{MONO}}} {css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['line']}"/>
<path d="M1 36V13Q1 1 13 1H{w-13}Q{w-1} 1 {w-1} 13V36Z" fill="{t['bar']}"/>
<circle cx="20" cy="18" r="6" fill="#ff5f57"/><circle cx="40" cy="18" r="6" fill="#febc2e"/><circle cx="60" cy="18" r="6" fill="#28c840"/>
<text x="{w/2}" y="23" text-anchor="middle" font-size="13" fill="{t['dim']}">{escape(title)}</text>
{body}</svg>'''

def hero(t):
    q = lambda s: f'<tspan fill="{t["orange"]}">"{escape(s)}"</tspan>'
    kw = lambda s: f'<tspan fill="{t["pink"]}">{s}</tspan>'
    lines = [f'{kw("struct")} Developer: View {{',
             f'    {kw("let")} name = {q(C["name"])}',
             f'    {kw("let")} now  = {q(C["now"])}',
             '}']
    body = "".join(f'<text class="m l" style="animation-delay:{.3+i*.45}s" x="32" y="{70+i*24}" font-size="14" fill="{t["text"]}" xml:space="preserve">{l}</text>' for i, l in enumerate(lines))
    body += f'''<line x1="32" y1="164" x2="808" y2="164" stroke="{t['line']}"/>
<g class="p"><text x="32" y="214" font-size="38" font-weight="700" fill="{t['text']}">{escape(C["name"])}</text>
<text x="32" y="246" font-size="18" fill="{t['accent']}">{escape(C["tagline"])}</text></g>'''
    css = ".l{animation:in .4s ease both}.p{animation:in .7s 2.3s ease both}@keyframes in{from{opacity:0;transform:translateY(6px)}}"
    return window(840, 272, "Developer.swift", body, t, css)

def build_graph(weeks, total, t):
    cells = ""
    for x, week in enumerate(weeks[-53:]):
        for day, level in week:
            cells += f'<rect class="c" style="animation-delay:{x*.07:.2f}s" x="{23+x*15}" y="{56+day*15}" width="12" height="12" rx="3" fill="{t["cells"][level]}"/>'
    cells += f'''<rect x="23" y="172" width="794" height="4" rx="2" fill="{t['cells'][0]}"/>
<rect class="bar" x="23" y="172" width="794" height="4" rx="2" fill="{t['accent']}"/>
<text class="a" x="23" y="204" font-size="14" fill="{t['dim']}">Compiling {total} contributions…</text>
<text class="b" x="23" y="204" font-size="14" font-weight="600" fill="{t['green']}">✓ Build Succeeded: {total} contributions in the last year</text>'''
    css = """.c{animation:pop 9s infinite both;transform-box:fill-box;transform-origin:center}
@keyframes pop{0%{opacity:.12;transform:scale(.4)}5%{opacity:1;transform:scale(1.25)}9%,93%{opacity:1;transform:scale(1)}100%{opacity:.12;transform:scale(.4)}}
.bar{animation:grow 9s linear infinite;transform-origin:23px 0}@keyframes grow{0%{transform:scaleX(0)}45%,93%{transform:scaleX(1)}100%{transform:scaleX(0)}}
.a{opacity:0;animation:a 9s infinite}@keyframes a{0%,44%{opacity:1}45%,100%{opacity:0}}
.b{animation:b 9s infinite}@keyframes b{0%,44%{opacity:0}46%,93%{opacity:1}100%{opacity:0}}"""
    return window(840, 222, "Activity — Xcode build", cells, t, css)

def card(p, t):
    words, lines = p["what"].split(), [""]
    for w in words:
        if len(lines[-1]) + len(w) > 32 and lines[-1]: lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    body = f'<text x="20" y="68" font-size="19" font-weight="700" fill="{t["text"]}">{escape(p["name"])}</text>'
    body += "".join(f'<text x="20" y="{94+i*19}" font-size="13" fill="{t["dim"]}">{escape(l)}</text>' for i, l in enumerate(lines[:2]))
    body += f'<text class="m" x="20" y="142" font-size="12" fill="{t["accent"]}">{escape(p["tech"])}</text>'
    return window(270, 160, "", body, t)

def contributions():
    if "--demo" in sys.argv:
        random.seed(7)
        weeks = [[(d, random.choice([0,0,0,1,1,2,3,4])) for d in range(7)] for _ in range(53)]
        return weeks, 1234
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    lv = {"NONE":0, "FIRST_QUARTILE":1, "SECOND_QUARTILE":2, "THIRD_QUARTILE":3, "FOURTH_QUARTILE":4}
    return [[(d["weekday"], lv[d["contributionLevel"]]) for d in w["contributionDays"]] for w in cal["weeks"]], cal["totalContributions"]

def pic(name, alt, width):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{escape(alt)}" width="{width}"></picture>')

weeks, total = contributions()
for mode, t in THEMES.items():
    files = {"hero": hero(t), "build": build_graph(weeks, total, t)}
    files |= {f"project-{i}": card(p, t) for i, p in enumerate(C["projects"])}
    for n, svg in files.items():
        (OUT / f"{n}-{mode}.svg").write_text(svg, encoding="utf-8")

cards = "\n".join(f'<a href="{escape(p["url"])}">{pic(f"project-{i}", p["name"] + ": " + p["what"], "32%")}</a>' for i, p in enumerate(C["projects"]))
stack = "\n".join(f'| **{k}** | {" ".join(f"`{x}`" for x in v)} |' for k, v in C["stack"].items())
links = " &nbsp; ".join(f'<a href="{escape(u)}">{k}</a>' for k, u in C["links"].items())
Path("README.md").write_text(f'''<div align="center">
{pic("hero", C["name"] + ", " + C["tagline"], "100%")}
</div>

{C["about"]}

### What I’m building

<div align="center">
{cards}
</div>

### Toolbox

| | |
|---|---|
{stack}

### A year of commits

<div align="center">
{pic("build", f"{total} contributions in the last year", "100%")}

{links}
</div>
''', encoding="utf-8")
