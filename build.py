"""Builds the themed profile cards (dark + light) for the GitHub profile README.

Run locally:  python build.py
In CI:        runs daily via .github/workflows/build.yml and refreshes live stats.
Stdlib only, no dependencies. Contact details live in contact.json.
"""
import base64
import json
import re
import os
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
USER = "Kuswaa"
FEATURED = "clash-timers"
JOINED = date(2024, 9, 19)  # GitHub account created

# ---------------------------------------------------------------- content
INFO = [
    ("OS", "Windows, Android"),
    ("Uptime", "{uptime}"),
    ("Host", "Bahawalpur, Pakistan"),
    ("Kernel", "Software Engineer"),
    ("IDE", "VS Code, Android Studio"),
    None,
    ("Languages", "TypeScript, JavaScript, Kotlin, Python, C++"),
    ("Markup", "HTML, CSS, JSON, YAML"),
    None,
    ("Frameworks.Web", "Angular, React, Next.js, Tailwind"),
    ("Frameworks.Backend", "Node.js, Express, NestJS"),
    ("Frameworks.Mobile", "Android, Flutter, React Native"),
    ("Data", "PostgreSQL, MongoDB, Firebase"),
    ("Tooling", "pnpm, Turborepo, Nx, Storybook, Docker"),
    None,
    ("Focus", "Design Systems, Monorepo Tooling"),
    ("Education", "BS Computer Science (2023 - 2027)"),
]
CONTACT = [tuple(c) for c in json.loads((ROOT / "contact.json").read_text())["contact"]]

THEMES = {
    "dark": dict(
        panel="#161b22", border="#30363d", bar="#1c2128",
        text="#c9d1d9", art="#b1bac4", key="#d2a8ff", value="#a5d6ff",
        head="#7ee787", dots="#484f58", accent="#ffa657",
        lights=("#ff5f57", "#febc2e", "#28c840"),
    ),
    "light": dict(
        panel="#f6f8fa", border="#d0d7de", bar="#eaeef2",
        text="#24292f", art="#424a53", key="#8250df", value="#0a3069",
        head="#1a7f37", dots="#afb8c1", accent="#bc4c00",
        lights=("#ff5f57", "#febc2e", "#28c840"),
    ),
}

# ---------------------------------------------------------------- layout
FONT = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
CHAR = 8.8          # info text advance at 14.5px
LINE = 20
ART_SIZE, ART_CHAR, ART_LINE = 10, 6.0, 12.0
WIDTH = 985
PAD = 24
BAR = 34
INFO_X = 412
INFO_COLS = 62      # characters per info line


# ---------------------------------------------------------------- stats
def gh(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "profile-card-builder"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def stats():
    s = {"followers": 5, "stars": 56, "forks": 12, "license": "MIT",
         "topics": ["android", "kotlin", "widget"]}
    try:
        u = gh(f"/users/{USER}")
        r = gh(f"/repos/{USER}/{FEATURED}")
        s.update(followers=u["followers"], stars=r["stargazers_count"],
                 forks=r["forks_count"], topics=r.get("topics") or s["topics"],
                 license=(r.get("license") or {}).get("spdx_id") or s["license"])
    except Exception as e:  # keep last-known values if the API is unreachable
        print("stats fallback:", e)
    return s


def uptime(today=None):
    today = today or date.today()
    y = today.year - JOINED.year
    m = today.month - JOINED.month
    d = today.day - JOINED.day
    if d < 0:
        m -= 1
        d += (date(today.year, today.month, 1) - date.resolution).day
    if m < 0:
        y -= 1
        m += 12
    p = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    return f"{p(y, 'year')}, {p(m, 'month')}, {p(d, 'day')}"


# ---------------------------------------------------------------- svg helpers
def t(s):
    return escape(s, quote=False)


def row(x, y, inner, cols=INFO_COLS, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y:.0f}" textLength="{cols * CHAR:.0f}" lengthAdjust="spacing"{c}>{inner}</text>'


def leader_line(x, y, key, value, cols=INFO_COLS):
    """'. key: ........ value', padded to exactly `cols` characters."""
    dots = cols - 2 - len(key) - 3 - len(value)
    if dots < 2:
        raise ValueError(f"line too long for {cols} cols: {key}: {value}")
    keys = '<tspan class="dot">.</tspan>'.join(f'<tspan class="key">{t(k)}</tspan>' for k in key.split("."))
    return row(x, y, f'<tspan class="dot">. </tspan>{keys}<tspan class="dot">: {"." * dots} </tspan>'
                     f'<tspan class="value">{t(value)}</tspan>', cols)


def heading(x, y, label, cols=INFO_COLS):
    return row(x, y, f'<tspan class="head">{t(label)}</tspan> <tspan class="dot">{"—" * (cols - len(label) - 1)}</tspan>', cols)


def frame(theme, w, h, title):
    c = THEMES[theme]
    l1, l2, l3 = c["lights"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="14.5">
<style>
text {{ fill: {c["text"]}; white-space: pre; }}
.key {{ fill: {c["key"]}; }}
.value {{ fill: {c["value"]}; }}
.head {{ fill: {c["head"]}; font-weight: 700; }}
.dot {{ fill: {c["dots"]}; }}
.accent {{ fill: {c["accent"]}; }}
.lang {{ fill: #a97bff; }}
.art {{ fill: {c["art"]}; font-size: {ART_SIZE}px; }}
.title {{ fill: {c["dots"]}; font-size: 13px; }}
</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{c["panel"]}" stroke="{c["border"]}"/>
<path d="M0.5 {BAR} V12.5 a12 12 0 0 1 12 -12 H{w - 12.5} a12 12 0 0 1 12 12 V{BAR} Z" fill="{c["bar"]}" stroke="{c["border"]}"/>
<circle cx="22" cy="{BAR / 2}" r="6" fill="{l1}"/><circle cx="42" cy="{BAR / 2}" r="6" fill="{l2}"/><circle cx="62" cy="{BAR / 2}" r="6" fill="{l3}"/>
<text x="{w / 2}" y="{BAR / 2 + 4.5}" text-anchor="middle" class="title">{t(title)}</text>
'''


# ---------------------------------------------------------------- cards
def hero(theme, s):
    art = (ROOT / f"art_{theme}.txt").read_text().rstrip("\n").split("\n")
    info_lines = 1 + len(INFO) + 2 + len(CONTACT) + 2 + 1
    body_h = max(len(art) * ART_LINE, info_lines * LINE)
    h = int(BAR + PAD + body_h + PAD)
    out = [frame(theme, WIDTH, h, "kuswa@github: ~/profile")]

    ay = BAR + PAD + (body_h - len(art) * ART_LINE) / 2 + ART_SIZE
    for i, line in enumerate(art):
        if line.strip():
            out.append(f'<text x="{PAD}" y="{ay + i * ART_LINE:.1f}" class="art" '
                       f'textLength="{len(line) * ART_CHAR:.1f}" lengthAdjust="spacingAndGlyphs">{t(line)}</text>')

    x, y = INFO_X, BAR + PAD + 14
    out.append(row(x, y, f'<tspan class="head">kuswa</tspan><tspan class="dot">@</tspan><tspan class="head">tulkaabah</tspan>'
                         f' <tspan class="dot">{"—" * (INFO_COLS - 16)}</tspan>'))
    for item in INFO:
        y += LINE
        if item:
            k, v = item
            out.append(leader_line(x, y, k, v.format(uptime=uptime())))
    y += LINE * 2
    out.append(heading(x, y, "- Contact"))
    for k, v in CONTACT:
        y += LINE
        out.append(leader_line(x, y, k, v))
    y += LINE * 2
    out.append(heading(x, y, "- GitHub Stats"))
    y += LINE
    sep = '<tspan class="dot"> | </tspan>'
    kv = lambda k, v: f'<tspan class="key">{k}</tspan><tspan class="dot">: </tspan><tspan class="value">{v}</tspan>'
    out.append(row(x, y, '<tspan class="dot">. </tspan>' + sep.join([
        kv("Stars", f"{s['stars']:,}"), kv("Forks", f"{s['forks']:,}"),
        kv("Followers", f"{s['followers']:,}"), kv("Updated", f"{date.today():%b %d}")])))
    out.append("</svg>\n")
    return "\n".join(out)


def chip(x, y, label, theme, icon="", icon_cls="accent", size=13):
    """Rounded pill with optional coloured icon; returns (svg, width)."""
    c = THEMES[theme]
    cw = size * 0.6
    text_w = (len(icon) + (1 if icon else 0) + len(label)) * cw
    w = text_w + 22
    ic = f'<tspan class="{icon_cls}">{t(icon)} </tspan>' if icon else ""
    svg = (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{c["bar"]}" stroke="{c["border"]}"/>'
           f'<text x="{x + 11}" y="{y + 17.5}" font-size="{size}" textLength="{text_w:.0f}" lengthAdjust="spacing">{ic}{t(label)}</text>')
    return svg, w


def featured(theme, s):
    c = THEMES[theme]
    h = 240
    out = [frame(theme, WIDTH, h, f"kuswa@github: ~/{FEATURED}")]
    x = PAD + 4
    y = BAR + 44
    out.append(f'<text x="{x}" y="{y}" class="dot" font-size="12" letter-spacing="2">FEATURED PROJECT</text>')
    y += 34
    out.append(f'<text x="{x}" y="{y}" font-size="26" font-weight="700" class="head">{FEATURED}</text>')
    pill_x = x + len(FEATURED) * 26 * 0.6 + 14
    out.append(f'<rect x="{pill_x:.0f}" y="{y - 18}" width="58" height="22" rx="11" fill="none" stroke="{c["border"]}"/>'
               f'<text x="{pill_x + 29:.0f}" y="{y - 3}" font-size="12" text-anchor="middle" class="dot">Public</text>')
    y += 30
    out.append(f'<text x="{x}" y="{y}" class="value">Android home screen widget for Clash of Clans builder, lab and pet timers.</text>')
    y += 22
    out.append(f'<text x="{x}" y="{y}" class="dot">Works offline <tspan class="accent">·</tspan> No internet permission '
               f'<tspan class="accent">·</tspan> Unofficial fan project</text>')
    y += 26
    cx = x
    for args in [("Kotlin", "●", "lang"), (s["license"] + " License", "⚖", "key")] + [(tp, "#", "key") for tp in s["topics"]]:
        svg, w = chip(cx, y, args[0], theme, args[1], args[2])
        out.append(svg)
        cx += w + 8

    # stat block on the right
    rx = WIDTH - PAD - 236
    out.append(f'<line x1="{rx - 24}" y1="{BAR + 26}" x2="{rx - 24}" y2="{h - 26}" stroke="{c["border"]}"/>')
    for i, (icon, num, label) in enumerate([("★", s["stars"], "stars"), ("⑂", s["forks"], "forks")]):
        bx = rx + i * 112
        out.append(f'<text x="{bx}" y="{BAR + 104}" font-size="40" font-weight="700" class="value">{num:,}</text>')
        out.append(f'<text x="{bx}" y="{BAR + 132}" font-size="14"><tspan class="accent">{icon}</tspan>'
                   f'<tspan class="dot"> {label}</tspan></text>')
    out.append(f'<text x="{rx}" y="{h - 34}" font-size="12.5" class="dot">→ open on GitHub</text>')
    out.append("</svg>\n")
    return "\n".join(out)


STACK = [  # (label, icon file, recolour-for-theme)
    ("TypeScript", "typescript-original"), ("JavaScript", "javascript-original"),
    ("Kotlin", "kotlin-original"), ("Python", "python-original"), ("C++", "cplusplus-original"),
    ("HTML", "html5-original"), ("CSS", "css3-original"), ("Angular", "angular-original"),
    ("React", "react-original"), ("Next.js", "si-nextdotjs"), ("Tailwind", "tailwindcss-original"),
    ("Node.js", "nodejs-original"), ("Express", "si-express"), ("NestJS", "nestjs-original"),
    ("Postgres", "postgresql-original"), ("MongoDB", "mongodb-original"), ("Firebase", "firebase-original"),
    ("Android", "android-original"), ("Flutter", "flutter-original"), ("Storybook", "storybook-original"),
    ("npm", "npm-original-wordmark"), ("pnpm", "pnpm-original"), ("Turborepo", "turbo-original"),
    ("Nx", "si-nx"), ("Docker", "docker-original"), ("Git", "git-original"),
    ("Vercel", "si-vercel"), ("Cloudinary", "si-cloudinary"),
]
SI_COLOURS = {"si-cloudinary": "#3448C5"}  # other simple-icons follow the theme text colour


ICON_SRC = {
    "devicon": "https://raw.githubusercontent.com/devicons/devicon/master/icons/{d}/{n}.svg",
    "si": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{n}.svg",
}


def load_icon(name):
    """Read icons/<name>.svg, downloading it once from devicon / simple-icons if missing."""
    path = ROOT / "icons" / f"{name}.svg"
    if not path.exists():
        if name.startswith("si-"):
            url = ICON_SRC["si"].format(n=name[3:])
        else:
            url = ICON_SRC["devicon"].format(d=name.split("-")[0], n=name)
        path.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(url, timeout=20) as r:
            path.write_bytes(r.read())
    return path.read_text()


def icon_uri(name, theme):
    svg = load_icon(name)
    if name.startswith("si-"):
        fill = SI_COLOURS.get(name, THEMES[theme]["text"])
        svg = svg.replace("<svg ", f'<svg fill="{fill}" ', 1)
    svg = re.sub(r"<title>.*?</title>", "", svg)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def stack(theme):
    per_row, cell, size = 14, 68, 34
    rows = -(-len(STACK) // per_row)
    h = BAR + 30 + 22 + rows * 76 + 14
    out = [frame(theme, WIDTH, h, "kuswa@github: ~/stack")]
    out.append(f'<text x="{PAD + 4}" y="{BAR + 34}" class="dot" font-size="12" letter-spacing="2">LANGUAGES &amp; TOOLS</text>')
    grid_w = per_row * cell
    x0 = (WIDTH - grid_w) / 2
    for i, (label, name) in enumerate(STACK):
        r, col = divmod(i, per_row)
        cx = x0 + col * cell + cell / 2
        y = BAR + 52 + r * 76
        out.append(f'<image x="{cx - size / 2:.1f}" y="{y}" width="{size}" height="{size}" href="{icon_uri(name, theme)}"/>')
        out.append(f'<text x="{cx:.1f}" y="{y + size + 18}" font-size="10.5" text-anchor="middle" class="dot">{t(label)}</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def main():
    ASSETS.mkdir(exist_ok=True)
    s = stats()
    for theme in THEMES:
        (ASSETS / f"hero-{theme}.svg").write_text(hero(theme, s), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(stack(theme), encoding="utf-8")
        (ASSETS / f"featured-{theme}.svg").write_text(featured(theme, s), encoding="utf-8")
    print("built", sorted(p.name for p in ASSETS.glob("*.svg")), s)


if __name__ == "__main__":
    main()
