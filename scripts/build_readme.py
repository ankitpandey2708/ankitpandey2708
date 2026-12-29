#!/usr/bin/env python3
"""Write the profile README from profile.json, GitHub's repo list and the public contribution calendar.

Also draws the last month's contribution graph (activity/graph-{light,dark}-<hash>.svg). The file name carries a hash of
its content, because GitHub caches pictures for minutes: a changed picture gets a new address and shows at once.
Every read happens before anything is written; if a source gives nothing, the run stops and nothing changes.

    python3 scripts/build_readme.py [branch]     (branch the picture links point at; default main)
"""

import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
import unicodedata
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = sys.argv[1] if len(sys.argv) > 1 else "main"
config = json.load(open(os.path.join(ROOT, "profile.json"), encoding="utf-8"))
PROFILE = config["profile"]
# Headings in order; repos with no group topic go under the ungrouped heading, last, with no tag needed
GROUPS = config["groups"] + [h for h in [config["ungrouped"]["heading"]] if h not in config["groups"]]
# A group's GitHub topic is its heading made topic-safe: "AI & agents" -> ai-agents, "Developer tools" -> developer-tools
GROUP_OF_TOPIC = {re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-"): g for g in config["groups"]}
USER = PROFILE["github_accounts"][0]
RAW = f"https://github.com/{USER}/{USER}/raw/{BRANCH}/"
STARS_FROM = 1  # a project shows its star count once it has this many



def stop(message):
    print(f"::error::{message}")
    sys.exit(1)


def get(url, api=False):
    headers = {"User-Agent": "profile-readme"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8")


def md(text):
    """Text safe inside a markdown list line or link."""
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", text)


# ---------- contributions ----------
def calendar(login):
    """{date: count} for the last year, read from the account's public profile calendar."""
    page = get(f"https://github.com/users/{login}/contributions")
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page))
    days = {}
    for date, cell in re.findall(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"', page):
        m = re.match(r"([\d,]+) contribution", tips.get(cell, ""))
        days[date] = int(m.group(1).replace(",", "")) if m else 0
    if not days:
        stop(f"no contribution calendar found for {login}; nothing changed")
    # If GitHub changes its markup, counts could silently read 0: check them against the page's own total.
    stated = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    if not stated:
        stop(f"{login}: no yearly total on the calendar page; nothing changed")
    said, added = int(stated.group(1).replace(",", "")), sum(days.values())
    if abs(said - added) > max(10, said // 100):
        stop(f"{login}: day counts add up to {added:,}, page says {said:,}; nothing changed")
    return days


GRAPH = {  # the banner's orange on GitHub's own page colours, so the graph sits in either theme
    "light": {"bg": "#ffffff", "border": "#d1d9e0", "title": "#1f2328", "text": "#59636e", "grid": "#1f2328"},
    "dark": {"bg": "#0d1117", "border": "#3d444d", "title": "#f0f6fc", "text": "#9198a1", "grid": "#f0f6fc"},
}
ORANGE = "#D77757"


def line_graph(totals, title, theme, days=31):
    """The last `days` days as a line with a filled area, laid out like github-readme-activity-graph."""
    t = GRAPH[theme]
    bg, accent, text = t["bg"], ORANGE, t["text"]
    dates = sorted(totals)[-days:]
    counts = [totals[d] for d in dates]
    W, H, left, right, top, bottom = 1200, 420, 70, 30, 70, 60
    pw, ph = W - left - right, H - top - bottom
    peak = max(counts) or 1
    # five gridlines on a round step: 1, 2, 5, 10, 20, 25, 50, 100...
    step = int(next(n * 10 ** e for e in range(7) for n in (1, 2, 2.5, 5) if n * 10 ** e * 5 >= peak and (n * 10 ** e) % 1 == 0))
    ymax = step * 5
    xs = [left + i * pw / (len(counts) - 1) for i in range(len(counts))]
    ys = [top + ph - n * ph / ymax for n in counts]
    font = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{820 * H / W:.0f}" viewBox="0 0 {W} {H}">',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="8" fill="{bg}" stroke="{t["border"]}"/>',
           f'<text x="{W / 2}" y="40" text-anchor="middle" {font} font-size="22" font-weight="600" fill="{t["title"]}">{title}</text>']
    for i in range(6):
        y = top + ph - i * ph / 5
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{W - right}" y2="{y:.1f}" stroke="{t["grid"]}" stroke-opacity=".08"/>')
        out.append(f'<text x="{left - 12}" y="{y + 5:.1f}" text-anchor="end" {font} font-size="14" fill="{text}">{i * step}</text>')
    for x, d in zip(xs, dates):
        out.append(f'<text x="{x:.1f}" y="{H - bottom + 26}" text-anchor="middle" {font} font-size="14" fill="{text}">'
                   f'{dt.date.fromisoformat(d).day}</text>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    out.append(f'<polygon points="{left},{top + ph} {pts} {xs[-1]:.1f},{top + ph}" fill="{accent}" fill-opacity=".22"/>')
    out.append(f'<polyline points="{pts}" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linejoin="round"/>')
    for x, y, n, d in zip(xs, ys, counts, dates):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{accent}" stroke="{bg}" stroke-width="2"><title>{n} on {d}</title></circle>')
    out.append(f'<text x="{W / 2}" y="{H - 8}" text-anchor="middle" {font} font-size="14" fill="{text}" '
               f'fill-opacity=".7">Days</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def streaks(totals):
    """(current, longest, longest_start, longest_end) in days, from the year's calendar.

    As the streak-stats cards count: today with no contribution yet doesn't break the current streak."""
    dates = sorted(totals)
    runs, start, length = [], None, 0
    for date in dates:
        if totals[date]:
            start = start or date
            length += 1
        else:
            if length:
                runs.append((length, start, prev))
            start, length = None, 0
        prev = date
    if length:
        runs.append((length, start, dates[-1]))
    longest = max(runs, default=(0, None, None))
    if totals[dates[-1]]:
        current = length
    else:  # today is still empty: the streak that ended yesterday is still alive
        current = runs[-1][0] if runs and runs[-1][2] == dates[-2] else 0
    return current, *longest


def span(a, b):
    a, b = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    day = lambda d: f"{d.day} {d:%b %Y}"
    return day(a) if a == b else f"{day(a)} – {day(b)}"


# ---------- projects ----------
def split_emoji(text):
    """("💰", "rest") when the description starts with an emoji and a space, else (None, text)."""
    first, _, rest = text.partition(" ")
    if first and rest and unicodedata.category(first[0]) == "So":
        return first, rest
    return None, text


def projects():
    repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=pushed", api=True))
    out = []
    for r in repos:
        topics = r.get("topics") or []
        if r["private"] or r["fork"] or r["archived"] or r["name"] == USER:
            continue
        emoji, line = split_emoji(" ".join((r.get("description") or "").split()).rstrip("."))
        if not line:
            print(f"::notice::{r['name']} has no GitHub description, so it isn't shown")
            continue
        group = next((GROUP_OF_TOPIC[t] for t in topics if t in GROUP_OF_TOPIC), config["ungrouped"]["heading"])
        out.append({
            "title": r["name"],
            "emoji": emoji or config["ungrouped"]["emoji"],
            "group": group,
            "line": line,
            "url": r["html_url"],
            "home": (r.get("homepage") or "").strip(),
            "stars": r["stargazers_count"],
        })
    if not out:
        stop("no project to show; nothing changed")
    return out


def project_line(p):
    s = f'- {p["emoji"]} [**{md(p["title"])}**]({p["url"]} "Open {p["title"]} on GitHub")'
    if p["stars"] >= STARS_FROM:
        s += f' ({p["stars"]} star{"s" if p["stars"] != 1 else ""})'
    s += f' - {md(p["line"])}'
    if p["home"]:
        label = "npm" if "npmjs.com" in p["home"] else "live"
        s += f' · [{label}]({p["home"]} "Open {p["title"]}")'
    return s


# ---------- read everything, then write ----------
NAME = json.loads(get(f"https://api.github.com/users/{USER}", api=True)).get("name") or USER  # GitHub display name
shown = projects()
totals = {}
for login in PROFILE["github_accounts"]:
    for date, n in calendar(login).items():
        totals[date] = totals.get(date, 0) + n
total = sum(totals.values())
current, longest, l_start, l_end = streaks(totals)
plural = lambda n: f"{n} day{'s' if n != 1 else ''}"
streak_line = f"🔥 Current streak: **{plural(current)}** · 🏆 Longest streak: **{plural(longest)}**"
if longest:
    streak_line += f" ({span(l_start, l_end)})"

os.makedirs(os.path.join(ROOT, "activity"), exist_ok=True)
files = {}
for theme in GRAPH:
    svg = line_graph(totals, "Contributions per day · last 31 days", theme)
    files[f"graph-{theme}"] = f"activity/graph-{theme}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}.svg"
    with open(os.path.join(ROOT, files[f"graph-{theme}"]), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
keep = {os.path.normpath(os.path.join(ROOT, f)) for f in files.values()}
for old in glob.glob(os.path.join(ROOT, "activity", "*.svg")):
    if os.path.normpath(old) not in keep:
        os.remove(old)

lines = [
    "<!-- Written by scripts/build_readme.py every week. Edit profile.json or the script, not this file. -->",
    "",
    f'<picture><source media="(max-width: 1279px)" srcset="{RAW}banner/phone.svg">'
    f'<img alt="{NAME}" src="{RAW}banner/desk.svg"></picture>',
    "",
    f"**{PROFILE['role']}**",
    "",
    streak_line,
    "",
    f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RAW}{files["graph-dark"]}">'
    f'<img alt="Contributions per day, last 31 days" src="{RAW}{files["graph-light"]}"></picture>',
    "",
    "## Projects",
]
for group in GROUPS:
    rows = [p for p in shown if p["group"] == group]
    if rows:
        lines += ["", f"### {group}", ""] + [project_line(p) for p in rows]
lines += [
    "",
    "## Open source",
    "",
    '<a href="https://github.com/ankitpandey2708/opensource"><img src="https://ankitpandey2708.github.io/opensource/insights-card.svg" '
    'alt="ForkLift: my pull requests across GitHub"></a>',
]

with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print(f"wrote README.md: {len(shown)} projects, {total:,} contributions")
