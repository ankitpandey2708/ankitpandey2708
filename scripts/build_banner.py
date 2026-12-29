#!/usr/bin/env python3
"""Draw the profile's top row: the name as a FIGlet "ANSI Shadow" banner in orange, as SVG.

Full blocks become merged rectangles and the box-drawing shadow becomes thin double lines, so the letters look the
same on every computer (no font needed). The banner never changes, so it is drawn once and committed (banner/);
the scheduled job doesn't need pyfiglet.

    pip install pyfiglet && python3 scripts/build_banner.py
"""

import json
import os
import urllib.request

import pyfiglet

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORANGE = "#D77757"
FONT = "ansi_shadow"


def art(text):
    lines = [l.rstrip() for l in pyfiglet.figlet_format(text, font=FONT, width=1000).split("\n")]
    return [l for l in lines if l.strip()]


def shapes(lines, y0, cw, ch):
    out = []
    o, th = cw * 0.22, max(0.5, cw * 0.14)  # offset of the two shadow lines from the cell centre, and their thickness

    def rect(x, y, w, h):
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"/>')

    def hl(y, a, b):
        rect(min(a, b), y - th / 2, abs(b - a), th)

    def vl(x, a, b):
        rect(x - th / 2, min(a, b), th, abs(b - a))

    for r, line in enumerate(lines):
        y = y0 + r * ch
        c = 0
        while c < len(line):
            if line[c] == "█":  # a run of blocks is one shape, so there are no seams between cells
                s = c
                while c < len(line) and line[c] == "█":
                    c += 1
                rect(s * cw, y, (c - s) * cw + 0.3, ch + 0.3)
                continue
            x, k = c * cw, line[c]
            cx, cy = x + cw / 2, y + ch / 2
            if k == "═":
                hl(cy - o, x, x + cw); hl(cy + o, x, x + cw)
            elif k == "║":
                vl(cx - o, y, y + ch); vl(cx + o, y, y + ch)
            elif k == "╔":
                hl(cy - o, cx - o, x + cw); vl(cx - o, cy - o, y + ch); hl(cy + o, cx + o, x + cw); vl(cx + o, cy + o, y + ch)
            elif k == "╗":
                hl(cy - o, x, cx + o); vl(cx + o, cy - o, y + ch); hl(cy + o, x, cx - o); vl(cx - o, cy + o, y + ch)
            elif k == "╚":
                hl(cy + o, cx - o, x + cw); vl(cx - o, y, cy + o); hl(cy - o, cx + o, x + cw); vl(cx + o, y, cy - o)
            elif k == "╝":
                hl(cy + o, x, cx + o); vl(cx + o, y, cy + o); hl(cy - o, x, cx - o); vl(cx - o, y, cy - o)
            c += 1
    return "".join(out)


def banner(blocks, width):
    cols = max(len(l) for b in blocks for l in b)
    cw = width / cols
    ch = cw * 2
    gap = ch * 0.6
    body, y = [], 0
    for b in blocks:
        body.append(shapes(b, y, cw, ch))
        y += len(b) * ch + gap
    h = y - gap
    style = ("<style>@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
             ".in{animation:rise .55s cubic-bezier(.2,.7,.2,1) both}"
             "@media (prefers-reduced-motion:reduce){.in{animation:none}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h:.0f}" viewBox="0 0 {width} {h:.2f}">'
            f'{style}<g class="in" fill="{ORANGE}">{"".join(body)}</g></svg>\n')


if __name__ == "__main__":
    login = json.load(open(os.path.join(ROOT, "profile.json"), encoding="utf-8"))["profile"]["github_accounts"][0]
    headers = {"User-Agent": "profile-banner", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(f"https://api.github.com/users/{login}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        name = (json.loads(r.read()).get("name") or login).upper()  # the GitHub display name
    first, _, rest = name.partition(" ")
    os.makedirs(os.path.join(ROOT, "banner"), exist_ok=True)
    for file, blocks, width in (("desk.svg", [art(name)], 820), ("phone.svg", [art(first), art(rest)], 320)):
        with open(os.path.join(ROOT, "banner", file), "w", encoding="utf-8", newline="\n") as f:
            f.write(banner(blocks, width))
    print("drew banner/desk.svg and banner/phone.svg")
