"""Draws every SVG in assets/. README.md is yours and is never touched. --demo uses fake data."""
import json, math, os, random, sys, urllib.request
from pathlib import Path

USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "trffffffy")
OUT = Path("assets"); OUT.mkdir(exist_ok=True)
T = {"dark":  dict(bg="#1f1f24", line="#3a3a42", text="#f5f5f7", dim="#a1a1aa", c=["#2a2a31","#1d5a8a","#2f86cc","#5ab4ff","#b5ddff"]),
     "light": dict(bg="#ffffff", line="#d9d9de", text="#1d1d1f", dim="#62626a", c=["#ececf0","#a9d2fb","#62aaf0","#2180dc","#0a4f94"])}

def svg(w, h, t, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}}.m{{font-family:ui-monospace,Menlo,monospace}}{css}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="{t['bg']}" stroke="{t['line']}"/>{body}</svg>'''

def text(x, y, s, size, color, extra=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{s}</text>'

def hero(t):
    lines = ['<tspan fill="#ff7ab2">struct</tspan> Developer {', '    <tspan fill="#ff7ab2">let</tspan> name = <tspan fill="#ff9f45">"Marwan"</tspan>',
             '    <tspan fill="#ff7ab2">let</tspan> now  = <tspan fill="#ff9f45">"Building Allie"</tspan>', '}']
    b = "".join(f'<circle cx="{24+i*20}" cy="24" r="6" fill="{c}"/>' for i, c in enumerate(["#ff5f57","#febc2e","#28c840"]))
    b += "".join(f'<text class="m l" style="animation-delay:{.3+i*.4}s" x="32" y="{66+i*24}" font-size="14" fill="{t["text"]}" xml:space="preserve">{l}</text>' for i, l in enumerate(lines))
    b += text(32, 204, "Marwan", 38, t["text"], 'font-weight="700"') + text(32, 236, "Developer and creator of Allie", 18, t["dim"])
    return svg(840, 260, t, b, ".l{animation:in .4s both}@keyframes in{from{opacity:0}}")

def allie(t):
    bars = "".join(f'<rect class="w" style="animation-delay:-{i*.23:.2f}s" x="{512+i*8}" y="30" width="4" height="24" rx="2" fill="#5ab4ff"/>' for i in range(5))
    b = f'<rect class="i" x="270" y="14" width="300" height="56" rx="28" fill="#000"/><g class="o">{text(298, 48, "Allie", 17, "#fff", "font-weight=" + chr(34) + "700" + chr(34))}{bars}</g>'
    b += text(420, 122, "Your Mac, in the island.", 30, t["text"], 'text-anchor="middle" font-weight="700"')
    b += text(420, 154, "Music, timers, clipboard, file shelf and the Vela launcher, right in your notch.", 15, t["dim"], 'text-anchor="middle"')
    b += text(420, 184, "Free and open source. Native Swift for macOS 15+", 13, t["dim"], 'text-anchor="middle"')
    css = (".i{animation:g 6s infinite;transform-origin:420px 42px}@keyframes g{0%,12%{transform:scaleX(.4)}22%,88%{transform:scaleX(1)}100%{transform:scaleX(.4)}}"
           ".o{animation:o 6s infinite}@keyframes o{0%,18%{opacity:0}26%,84%{opacity:1}90%,100%{opacity:0}}"
           ".w{animation:w .9s ease-in-out infinite alternate;transform-origin:0 42px}@keyframes w{from{transform:scaleY(.25)}}")
    return svg(840, 208, t, b, css)

def game(weeks, total, t):
    """Island Breakout: a fireball bounces off the Dynamic Island and smashes every contribution."""
    X0, Y0, S, PY = 23, 58, 15, 272
    bricks = {(x, d): lv for x, w in enumerate(weeks[-53:]) for d, lv in w if lv}
    alive = {k: (X0+k[0]*S+6, Y0+k[1]*S+6) for k in bricks}
    rnd = random.Random(total)
    pts, hits, dist, px = [(420, PY)], {}, 0.0, 420
    def move(x, y):
        nonlocal dist
        ax, ay = pts[-1]
        length = math.hypot(x-ax, y-ay) or 1
        for k, (bx, by) in list(alive.items()):
            u = max(0, min(1, ((bx-ax)*(x-ax)+(by-ay)*(y-ay))/length**2))
            if math.hypot(ax+u*(x-ax)-bx, ay+u*(y-ay)-by) < 17:
                hits[k] = dist+u*length; del alive[k]
        dist += length; pts.append((x, y))
    while alive:
        tx, ty = alive[rnd.choice(sorted(alive))]
        top = max(12, min(828, px+(tx-px)*(PY-46)/(PY-ty)))
        move(top, 46)
        px = max(70, min(770, top+rnd.uniform(-160, 160)))
        move(px, PY)
    end = dist/.92
    dur = max(8, end/620)
    at = [0]
    for a, b in zip(pts, pts[1:]): at.append(at[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    ball = "".join(f"{d/end*100:.3f}%{{transform:translate({x:.0f}px,{y-9:.0f}px)}}" for d, (x, y) in zip(at, pts))
    pad = "".join(f"{d/end*100:.3f}%{{transform:translateX({x:.0f}px)}}" for d, (x, y) in zip(at, pts) if y == PY)
    css = f"@keyframes ball{{{ball}100%{{transform:translate({px:.0f}px,{PY-9}px)}}}}@keyframes pad{{{pad}100%{{transform:translateX({px:.0f}px)}}}}"
    css += f".ball{{animation:ball {dur:.1f}s linear infinite}}.pad{{animation:pad {dur:.1f}s linear infinite}}"
    body = text(23, 32, "Island Breakout", 17, t["text"], 'font-weight="700"') + text(817, 32, f"{total} contributions this year", 13, t["dim"], 'text-anchor="end"')
    for x, w in enumerate(weeks[-53:]):
        for d, lv in w:
            r = f'x="{X0+x*S}" y="{Y0+d*S}" width="12" height="12" rx="3"'
            body += f'<rect {r} fill="{t["c"][0]}"/>'
            if lv:
                p = hits[(x, d)]/end*100
                css += f"@keyframes k{x}_{d}{{0%,{p:.2f}%{{opacity:1}}{p+.3:.2f}%,96%{{opacity:0}}100%{{opacity:1}}}}"
                body += f'<rect {r} fill="{t["c"][lv]}" style="animation:k{x}_{d} {dur:.1f}s linear infinite"/>'
    body += f'<g class="ball"><circle r="11" fill="#ff9f45" opacity=".3"/><circle r="6" fill="#ff9f45"/></g>'
    body += f'<g class="pad"><rect x="-55" y="{PY-2}" width="110" height="24" rx="12" fill="#000" stroke="{t["line"]}"/>{text(0, PY+15, "Allie", 12, "#fff", "text-anchor=" + chr(34) + "middle" + chr(34))}</g>'
    return svg(840, 306, t, body, css)

def stats(rows, t):
    b = text(24, 36, "GitHub in numbers", 17, t["text"], 'font-weight="700"')
    for i, (k, v) in enumerate(rows):
        b += text(24, 72+i*28, k, 14, t["dim"]) + text(388, 72+i*28, str(v), 15, t["text"], 'text-anchor="end" font-weight="700"')
    return svg(412, 180, t, b)

def languages(langs, t):
    b = text(24, 36, "Most used languages", 17, t["text"], 'font-weight="700"')
    whole = sum(v for _, v, _ in langs) or 1
    for i, (name, v, color) in enumerate(langs[:4]):
        y, pct = 62+i*28, v/whole
        b += text(24, y+9, name, 13, t["text"]) + f'<rect x="140" y="{y}" width="200" height="9" rx="4" fill="{t["c"][0]}"/><rect x="140" y="{y}" width="{max(4, 200*pct):.0f}" height="9" rx="4" fill="{color}"/>'
        b += text(388, y+9, f"{pct:.0%}", 12, t["dim"], 'text-anchor="end"')
    return svg(412, 180, t, b)

def fetch():
    if "--demo" in sys.argv:
        r = random.Random(7)
        weeks = [[(d, r.choice([0,0,0,1,1,2,3,4])) for d in range(7)] for _ in range(53)]
        return weeks, 1234, [("Contributions this year",1234),("Stars earned",42),("Public repos",12),("Followers",30)], [("Swift",70,"#F05138"),("TypeScript",20,"#3178c6"),("CSS",10,"#663399")]
    q = """query($u:String!){user(login:$u){followers{totalCount}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name color}}}}}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode(), {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as res:
        u = json.load(res)["data"]["user"]
    cal, repos = u["contributionsCollection"]["contributionCalendar"], u["repositories"]
    lv = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)
    weeks = [[(d["weekday"], lv[d["contributionLevel"]]) for d in w["contributionDays"]] for w in cal["weeks"]]
    langs = {}
    for repo in repos["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]; key = (n["name"], n["color"] or "#888888")
            langs[key] = langs.get(key, 0)+e["size"]
    total = cal["totalContributions"]
    rows = [("Contributions this year", total), ("Stars earned", sum(r["stargazerCount"] for r in repos["nodes"])), ("Public repos", repos["totalCount"]), ("Followers", u["followers"]["totalCount"])]
    return weeks, total, rows, sorted(((n, s, c) for (n, c), s in langs.items()), key=lambda x: -x[1])

weeks, total, rows, langs = fetch()
for mode, t in T.items():
    for name, out in {"hero": hero(t), "allie": allie(t), "breakout": game(weeks, total, t), "stats": stats(rows, t), "languages": languages(langs, t)}.items():
        (OUT/f"{name}-{mode}.svg").write_text(out, encoding="utf-8")
