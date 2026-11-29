"""Builds the themed profile cards (dark + light) for the GitHub profile README.

Run locally:  python build.py
In CI:        runs daily via .github/workflows/build.yml and refreshes live stats.
Stdlib only, no dependencies.
"""
import base64
import json
import os
import re
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
USER = "Kuswaa"
FEATURED = "clash-timers"

THEMES = {
    "dark": dict(
        panel="#161b22", border="#30363d", bar="#1c2128",
        text="#e6edf3", muted="#9198a1", faint="#6e7681", key="#d2a8ff", value="#a5d6ff",
        head="#7ee787", accent="#ffa657", lang="#a97bff",
        topic_bg="#152238", topic_line="#1f4280", topic_fg="#58a6ff",
        lights=("#ff5f57", "#febc2e", "#28c840"),
    ),
    "light": dict(
        panel="#ffffff", border="#d0d7de", bar="#f6f8fa",
        text="#1f2328", muted="#59636e", faint="#818b98", key="#8250df", value="#0a3069",
        head="#1a7f37", accent="#bc4c00", lang="#8250df",
        topic_bg="#ddf4ff", topic_line="#b6e3ff", topic_fg="#0969da",
        lights=("#ff5f57", "#febc2e", "#28c840"),
    ),
}

FONT = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
WIDTH = 985
PAD = 36
BAR = 36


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
    s = {"stars": 56, "forks": 12, "license": "MIT",
         "topics": ["android", "clash-of-clans", "kotlin", "widget"]}
    try:
        r = gh(f"/repos/{USER}/{FEATURED}")
        s.update(stars=r["stargazers_count"], forks=r["forks_count"],
                 topics=r.get("topics") or s["topics"],
                 license=(r.get("license") or {}).get("spdx_id") or s["license"])
    except Exception as e:  # keep last-known values if the API is unreachable
        print("stats fallback:", e)
    return s


# ---------------------------------------------------------------- svg helpers
def t(s):
    return escape(s, quote=False)


def frame(theme, w, h, title=""):
    c = THEMES[theme]
    l1, l2, l3 = c["lights"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="15">
<style>
text {{ fill: {c["text"]}; white-space: pre; }}
.muted {{ fill: {c["muted"]}; }}
.faint {{ fill: {c["faint"]}; }}
.key {{ fill: {c["key"]}; }}
.value {{ fill: {c["value"]}; }}
.head {{ fill: {c["head"]}; font-weight: 700; }}
.accent {{ fill: {c["accent"]}; }}
.lang {{ fill: {c["lang"]}; }}
.topic {{ fill: {c["topic_fg"]}; }}
.label {{ fill: {c["muted"]}; font-size: 12px; letter-spacing: 2px; }}
</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{c["panel"]}" stroke="{c["border"]}"/>
<path d="M0.5 {BAR} V12.5 a12 12 0 0 1 12 -12 H{w - 12.5} a12 12 0 0 1 12 12 V{BAR} Z" fill="{c["bar"]}" stroke="{c["border"]}"/>
<circle cx="22" cy="{BAR / 2}" r="6" fill="{l1}"/><circle cx="42" cy="{BAR / 2}" r="6" fill="{l2}"/><circle cx="62" cy="{BAR / 2}" r="6" fill="{l3}"/>
'''


def pill(x, y, label, theme, kind="plain", icon=""):
    """Rounded tag. kind: 'topic' (blue, GitHub-style), 'lang' (dot), 'plain'. Returns (svg, width)."""
    c = THEMES[theme]
    size, cw, hgt = 13, 7.8, 28
    text = (f"{icon} " if icon else "") + label
    text_w = len(text) * cw
    w = text_w + 28
    if kind == "topic":
        bg, line, inner = c["topic_bg"], c["topic_line"], f'<tspan class="topic">{t(label)}</tspan>'
    else:
        ic = f'<tspan class="{"lang" if kind == "lang" else "muted"}">{t(icon)} </tspan>' if icon else ""
        bg, line, inner = c["bar"], c["border"], f'{ic}<tspan class="muted">{t(label)}</tspan>'
    svg = (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{hgt}" rx="{hgt / 2}" fill="{bg}" stroke="{line}"/>'
           f'<text x="{x + 14:.0f}" y="{y + 18.5}" font-size="{size}" textLength="{text_w:.0f}" lengthAdjust="spacing">{inner}</text>')
    return svg, w


# ---------------------------------------------------------------- cards
ABOUT = [
    [("I build software across the stack: ", ""), ("web frontends", "key"), (", ", ""),
     ("backend services", "key"), (" and ", ""), ("Android apps", "key")],
    [("I work on ", ""), ("design systems", "key"), (" and ", ""),
     ("package management / monorepo tooling", "key")],
    [("Bachelor's in ", ""), ("Computer Science", "key"), ("  (2023 - 2027, ongoing)", "muted")],
]


def about(theme):
    c = THEMES[theme]
    h = 304
    out = [frame(theme, WIDTH, h, "kuswa@github: ~/about")]
    x, y = PAD, BAR + 46
    out.append(f'<text x="{x}" y="{y}" class="label">HELLO, I\'M</text>')
    y += 42
    out.append(f'<text x="{x}" y="{y}" font-size="34" font-weight="700">Kuswa Tul Kaabah</text>')
    y += 32
    roles = ["Software Engineer", "Full Stack", "Apps", "Design Systems", "Package Tooling"]
    sep = '<tspan class="faint">  /  </tspan>'
    out.append(f'<text x="{x}" y="{y}" font-size="15"><tspan class="head">{roles[0]}</tspan>{sep}'
               + sep.join(f'<tspan class="value">{r}</tspan>' for r in roles[1:]) + '</text>')
    y += 24
    out.append(f'<line x1="{x}" y1="{y}" x2="{WIDTH - PAD}" y2="{y}" stroke="{c["border"]}"/>')
    y += 8
    for parts in ABOUT:
        y += 28
        spans = "".join(f'<tspan class="{cls}">{t(s)}</tspan>' if cls else t(s) for s, cls in parts)
        out.append(f'<text x="{x}" y="{y}"><tspan class="accent">&#x203A; </tspan>{spans}</text>')
    out.append(f'<text x="{WIDTH - PAD}" y="{BAR + 46}" text-anchor="end" class="muted" font-size="13">'
               f'<tspan class="accent">&#x2316;</tspan> Bahawalpur, Pakistan</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def featured(theme, s):
    c = THEMES[theme]
    h = 262
    out = [frame(theme, WIDTH, h, f"kuswa@github: ~/{FEATURED}")]
    split = WIDTH - 250                      # divider position
    x, y = PAD, BAR + 46
    out.append(f'<text x="{x}" y="{y}" class="label">FEATURED PROJECT</text>')
    y += 40
    out.append(f'<text x="{x}" y="{y}" font-size="28" font-weight="700" class="head">{FEATURED}</text>')
    px = x + len(FEATURED) * 28 * 0.6 + 16
    out.append(f'<rect x="{px:.0f}" y="{y - 19}" width="60" height="22" rx="11" fill="none" stroke="{c["border"]}"/>'
               f'<text x="{px + 30:.0f}" y="{y - 3.5}" font-size="12" text-anchor="middle" class="muted">Public</text>')
    y += 34
    out.append(f'<text x="{x}" y="{y}">Android home screen widget for Clash of Clans builder, lab and pet timers.</text>')
    y += 24
    dot = '<tspan class="faint">  ·  </tspan>'
    out.append(f'<text x="{x}" y="{y}" class="muted" font-size="14">Works offline{dot}No internet permission{dot}Unofficial fan project</text>')
    y += 26
    cx = x
    tags = [("Kotlin", "lang", "●"), (f'{s["license"]} License', "plain", "⚖")] + [(tp, "topic", "") for tp in s["topics"]]
    for label, kind, icon in tags:
        svg, w = pill(cx, y, label, theme, kind, icon)
        if cx + w > split - 24:
            break
        out.append(svg)
        cx += w + 10

    # stats column, centred in the area right of the divider
    top, bottom = BAR + 24, h - 24
    out.append(f'<line x1="{split}" y1="{top}" x2="{split}" y2="{bottom}" stroke="{c["border"]}"/>')
    col_l, col_r = split, WIDTH
    centres = [col_l + (col_r - col_l) * f for f in (0.30, 0.70)]
    mid = (top + bottom) / 2
    for cxs, (icon, num, label) in zip(centres, [("★", s["stars"], "stars"), ("⑂", s["forks"], "forks")]):
        out.append(f'<text x="{cxs:.0f}" y="{mid + 2}" font-size="40" font-weight="700" text-anchor="middle" class="value">{num:,}</text>')
        out.append(f'<text x="{cxs:.0f}" y="{mid + 28}" font-size="13" text-anchor="middle"><tspan class="accent">{icon}</tspan>'
                   f'<tspan class="muted"> {label}</tspan></text>')
    out.append(f'<text x="{(col_l + col_r) / 2:.0f}" y="{bottom - 10}" font-size="12.5" text-anchor="middle" class="faint">open on GitHub &#x2192;</text>')
    out.append("</svg>\n")
    return "\n".join(out)


STACK = [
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
        url = (ICON_SRC["si"].format(n=name[3:]) if name.startswith("si-")
               else ICON_SRC["devicon"].format(d=name.split("-")[0], n=name))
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
    h = BAR + 30 + 22 + rows * 78 + 18
    out = [frame(theme, WIDTH, h, "kuswa@github: ~/stack")]
    out.append(f'<text x="{PAD}" y="{BAR + 36}" class="label">LANGUAGES &amp; TOOLS</text>')
    x0 = (WIDTH - per_row * cell) / 2
    for i, (label, name) in enumerate(STACK):
        r, col = divmod(i, per_row)
        cx = x0 + col * cell + cell / 2
        y = BAR + 56 + r * 78
        out.append(f'<image x="{cx - size / 2:.1f}" y="{y}" width="{size}" height="{size}" href="{icon_uri(name, theme)}"/>')
        out.append(f'<text x="{cx:.1f}" y="{y + size + 19}" font-size="11" text-anchor="middle" class="muted">{t(label)}</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def main():
    ASSETS.mkdir(exist_ok=True)
    s = stats()
    for theme in THEMES:
        (ASSETS / f"about-{theme}.svg").write_text(about(theme), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(stack(theme), encoding="utf-8")
        (ASSETS / f"featured-{theme}.svg").write_text(featured(theme, s), encoding="utf-8")
    print("built", sorted(p.name for p in ASSETS.glob("*.svg")), s)


if __name__ == "__main__":
    main()
