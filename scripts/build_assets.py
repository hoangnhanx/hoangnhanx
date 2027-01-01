"""Generate the Blue Team dashboard panels in assets/ (desktop + phone layouts).

Edit the content in the CONTENT section, then run:
    python scripts/build_assets.py

Standard library only. GitHub statistics are fetched live from the public
GitHub API and the public contributions calendar, then cached in
assets/data.json so the script still works offline.
"""
import base64
import json
import math
import os
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "hoangnhanx"

# ------------------------------------------------------------------ palette
BG = "#080F1E"
CARD = "#101C30"
SURF = "#16243A"
PRIMARY = "#2563EB"
ACCENT = "#38BDF8"
CYAN = "#22D3EE"
SUCCESS = "#22C55E"
TEXT = "#F1F5F9"
BODY = "#CBD5E1"
MUTED = "#94A3B8"
BORDER = "#233B5D"

FONT = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

# ------------------------------------------------------------------ content
NAME = "Nguyễn Hoàng Nhân"
ROLE_MAIN = "Information Security Student"
ROLE_TEAM = "Blue Team"
TAGLINE = "Learning. Building. Detecting. Defending."
SPECIALTIES = [
    ("radar", "Detection Engineering"),
    ("alert", "Incident Response"),
    ("flask", "Security Labs"),
]

ABOUT = [
    "I'm an Information Security student interested in building practical security "
    "skills and understanding how to detect, investigate, and respond to cyber threats.",
    "My current focus is on Blue Team operations, Detection Engineering, and "
    "Incident Response.",
]
ABOUT_META = [
    ("pin", "Based in", "Ho Chi Minh City, Vietnam"),
    ("book", "Learning philosophy", "Learning by building practical security labs."),
]

LEVELS = {
    "learning": ("Learning", CYAN),
    "practicing": ("Practicing", ACCENT),
    "proficient": ("Proficient", SUCCESS),
}
SKILLS = [
    ("Operating Systems", [("Linux", "practicing"), ("Windows", "learning")]),
    ("Programming", [("Python", "practicing"), ("Bash", "learning")]),
    ("Networking", [("TCP/IP", "learning"), ("DNS", "learning"), ("HTTP/HTTPS", "learning")]),
    ("Security Tools", [("Wireshark", "learning"), ("Nmap", "learning")]),
    ("Security Concepts", [("SIEM", "learning"), ("Log Analysis", "learning"),
                           ("Threat Detection", "learning")]),
    ("Development Tools", [("Git", "practicing"), ("GitHub", "practicing"), ("Docker", "learning")]),
]

FOCUS = [
    ("shield", "Blue Team", "Defensive security and threat detection."),
    ("radar", "Detection Engineering", "Log analysis and detection logic."),
    ("alert", "Incident Response", "Security incident investigation."),
    ("globe", "Network Security", "Network fundamentals and traffic analysis."),
    ("flask", "Security Labs", "Hands-on security practice."),
]

PROJECTS = [
    ("Security Lab Notes",
     "Documented notes from security fundamentals and hands-on lab practice.",
     "Planned"),
    ("Network Analysis Lab",
     "Packet capture and traffic analysis practice with Wireshark and Nmap.",
     "Planned"),
    ("Linux Security Practice",
     "Command-line practice covering Linux permissions, logs and hardening.",
     "Planned"),
    ("Detection Engineering Lab",
     "Log analysis and detection logic experiments mapped to attacker behavior.",
     "Planned"),
]
PROJECTS_NOTE = "No project repositories have been published yet."
PUBLISHED_PROJECTS = 0  # update when a project repository with a public link exists

LABS = [
    "Security fundamentals",
    "Linux command-line practice",
    "Network traffic analysis",
    "Security monitoring",
    "Log analysis",
    "Blue Team workflows",
    "Incident response fundamentals",
]
PLATFORMS = ["TryHackMe", "GitHub", "Personal Security Labs"]

CONTACT = [
    ("github", "GitHub", "github.com/hoangnhanx", True),
    ("linkedin", "LinkedIn", "Coming soon", False),
    ("mail", "Email", "Coming soon", False),
]
MOTTO_1 = "Learning to detect."
MOTTO_2 = "Practicing to defend."

STATUS_COLORS = {"Planned": CYAN, "In progress": ACCENT, "Complete": SUCCESS}

# ------------------------------------------------------------------ icons
ICONS = {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
    "cpu": ('<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>'
            '<path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>'),
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3M8 15h8"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "repo": '<path d="M6 3h13v18H7a2 2 0 0 1-2-2V5a2 2 0 0 1 1-2zM5 18a2 2 0 0 1 2-2h12M9 7h6"/>',
    "users": ('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.5 2.9-6 6.5-6s6.5 2.5 6.5 6"/>'
              '<path d="M16 4.7a3.5 3.5 0 0 1 0 6.6M18.5 14.3c1.9.8 3 2.9 3 5.7"/>'),
    "user-check": ('<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6.5 7-6.5 1.3 0 2.5.3 3.5.8"/>'
                   '<path d="M16 18l2.5 2.5L23 16"/>'),
    "shield": '<path d="M12 3l7.5 3v5.5c0 4.8-3.2 8.3-7.5 10.2C7.7 19.8 4.5 16.3 4.5 11.5V6z"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><path d="M12 12l6-6"/>',
    "alert": '<path d="M12 3.5l9.5 16.5H2.5z"/><path d="M12 10v4.5M12 17.5v.01"/>',
    "globe": ('<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/>'
              '<path d="M12 3c2.5 2.4 4 5.6 4 9s-1.5 6.6-4 9c-2.5-2.4-4-5.6-4-9s1.5-6.6 4-9z"/>'),
    "pin": '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "book": ('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/>'
             '<path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/>',
    "linkedin": ('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5v6M8 7.5v.01"/>'
                 '<path d="M12 16.5v-6M12 13.2c0-1.5 1-2.7 2.3-2.7s2.2 1.2 2.2 2.7v3.3"/>'),
}
BRAND = {
    "github": ("M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56 "
               "0-.27-.01-1.17-.02-2.12-3.2.7-3.88-1.36-3.88-1.36-.52-1.33-1.28-1.68-1.28-1.68"
               "-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96"
               ".1-.75.4-1.25.72-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.18-3.09"
               "-.12-.29-.51-1.46.11-3.05 0 0 .96-.31 3.15 1.18a10.9 10.9 0 0 1 5.74 0c2.19-1.49 "
               "3.15-1.18 3.15-1.18.62 1.59.23 2.76.11 3.05.73.81 1.18 1.83 1.18 3.09 0 4.41-2.69 "
               "5.38-5.25 5.67.41.35.77 1.05.77 2.12 0 1.53-.01 2.76-.01 3.14 0 .31.21.67.8.56"
               "A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"),
}

# Dotted world map (equirectangular, lon -180..180, lat 82..-58): 120 x 52 dots.
WORLD = """
............................##.######.#################....................##..............##...........................
......................#....#...###..#################...........##.#....................................................
.....................####.#.#####.......#############..........................##.........########........##.#..........
..................##.####.###.###.........###########........................##....#...################....#............
......#######...###..#####.##...#####.....##########...............###............##.############################....#..
##...############################.#.###...#######................#########..########.###################################
......###########################.####.....###.......##.........###.###################################################.
.....########################.....##.......###................####.###############################################.###..
......###.....##############......###.#.......................#.##..########################################..##.#......
................###############...#####...................#....##..#######################################......##......
.................################.#######................#.#...############################################.....#.......
.................#######################..................##.###############################################............
..................####################..##................##################################################............
...................#####################....................####.#####.#.#################################..............
...................#################.....................####...#.###.....###############################..#............
...................################......................###.....###.###############################.##.................
...................################......................###....#..#.###############################..#...#.............
....................###############.......................######........############################..#.###.............
.....................############........................########..#....############################...#................
.......................#####....#........................###################.########################...................
......................######...........................################.#####..#####################....................
........................###............................#################.######...#################.#...................
.........................###..#.......................##################.#######...######..#####........................
.........................###.##.....#..................#################..#####.....####...####.#.......................
...........................#.#........................###################.###........##....#.###....#...................
..............................##......................#####################..........##.......##........................
...............................#...##..#...............######################........##.......##........................
..................................######................#####################........................#..................
..................................########...............###..##############.................#....##....................
..................................#########....................############...................#..##.....................
.................................##########....................###########...................##.###.....................
.................................#############.................##########.....................#..##.#...###...#.........
.................................###############................#########.................................#####.........
..................................##############................#########........................#.........#............
..................................##############.................########..................................#............
...................................############.................##########..#..........................##..#............
...................................############.................#########..##........................#####.#............
.....................................##########.................########...#.........................########...........
.....................................#########...................#######..##......................############.....#....
....................................########.....................#######...#......................#############.........
....................................########.....................######...........................#############.........
....................................#######.......................####............................#############.........
....................................#######.......................####.............................###...######.........
....................................#####.................................................................####..........
...................................######..................................................................##.........#.
...................................####...............................................................................#.
....................................##...............................................................................#..
...................................###..............................................................................#...
...................................###..................................................................................
...................................##...#...............................................................................
....................................#...................................................................................
........................................................................................................................
""".split()


# ------------------------------------------------------------------ helpers
def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def text(x, y, value, size=16, fill=BODY, weight=400, anchor="start", ls=None, opacity=None):
    extra = ""
    if ls:
        extra += f' letter-spacing="{ls}"'
    if opacity is not None:
        extra += f' opacity="{opacity}"'
    return (f'<text x="{num(x)}" y="{num(y)}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(value)}</text>')


def rect(x, y, w, h, r=14, fill=CARD, stroke=BORDER, extra=""):
    st = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
            f'rx="{r}" fill="{fill}"{st} {extra}/>')


def line(x1, y1, x2, y2, color=BORDER, width=1, opacity=None, dash=None):
    extra = f' stroke-opacity="{opacity}"' if opacity is not None else ""
    if dash:
        extra += f' stroke-dasharray="{dash}"'
    return (f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" '
            f'stroke="{color}" stroke-width="{width}"{extra}/>')


def icon(name, x, y, size, color=ACCENT, sw=1.8):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({size / 24:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'{ICONS[name]}</g>')


def brand(name, x, y, size, color=ACCENT):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({size / 24:.4f})" fill="{color}">'
            f'<path d="{BRAND[name]}"/></g>')


NARROW = set("ilI.,:;'|!`")
WIDE = set("mwMW@")


def text_width(value, size, weight=400):
    w = 0.0
    for ch in value:
        if ch == " ":
            w += 0.27
        elif ch in NARROW:
            w += 0.29
        elif ch in WIDE:
            w += 0.86
        elif ch.isupper():
            w += 0.64
        elif ch.isdigit():
            w += 0.57
        else:
            w += 0.52
    return w * size * (1.04 if weight >= 600 else 1.0)


def wrap(value, width, size, weight=400):
    limit = width / (size * (1.04 if weight >= 600 else 1.0))
    lines, current = [], ""
    for word in value.split():
        joined = f"{current} {word}".strip()
        if text_width(joined, size) <= width or not current:
            current = joined
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paragraph(x, y, value, width, size=16, fill=BODY, weight=400, leading=1.55, anchor="start"):
    lines = wrap(value, width, size, weight)
    out = "".join(text(x, round(y + i * size * leading, 1), l, size, fill, weight, anchor)
                  for i, l in enumerate(lines))
    return len(lines), out


def pill(x, y, label, icon_name=None, color=TEXT, bg=SURF, stroke=BORDER, size=14,
         height=34, icon_color=ACCENT, weight=600, pad=14):
    icon_size = round(size * 1.15) if icon_name else 0
    gap = 8 if icon_name else 0
    w = pad + icon_size + gap + text_width(label, size, weight) + pad + 2
    out = rect(x, y, w, height, height / 2, bg, stroke)
    cx = x + pad
    if icon_name:
        out += icon(icon_name, cx, y + (height - icon_size) / 2, icon_size, icon_color, 1.9)
        cx += icon_size + gap
    out += text(cx, y + height / 2 + size * 0.36, label, size, color, weight)
    return w, out


def save(name, w, h, title, body, defs=""):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, quote=True)}" font-family="{FONT}">
<defs>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<radialGradient id="gAccent"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".22"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<radialGradient id="gBlue"><stop offset="0" stop-color="{PRIMARY}" stop-opacity=".45"/><stop offset="1" stop-color="{PRIMARY}" stop-opacity="0"/></radialGradient>
<linearGradient id="shieldFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PRIMARY}"/><stop offset="1" stop-color="{SURF}"/></linearGradient>
<linearGradient id="barFill" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PRIMARY}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.2" fill="{ACCENT}" fill-opacity=".10"/></pattern>
<style>
@keyframes pulse{{0%{{r:84;opacity:.55}}100%{{r:150;opacity:0}}}}
.pulse{{animation:pulse 4.8s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none;opacity:0}}}}
</style>
{defs}
</defs>
<g clip-path="url(#clip)">
{body}
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="17.5" fill="none" stroke="{BORDER}"/>
</svg>
'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ data
def _get(url, timeout=30):
    headers = {"User-Agent": "hoangnhanx-profile-dashboard", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


def parse_contributions(html):
    cells = {}
    for m in re.finditer(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', html):
        tag = m.group(0)
        cid = re.search(r'id="([^"]+)"', tag)
        day = re.search(r'data-date="([^"]+)"', tag)
        level = re.search(r'data-level="(\d+)"', tag)
        if cid and day and level:
            cells[cid.group(1)] = [day.group(1), int(level.group(1)), 0]
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        cid, tip = m.group(1), m.group(2)
        if cid in cells:
            hit = re.match(r"(\d[\d,]*) contribution", tip)
            cells[cid][2] = int(hit.group(1).replace(",", "")) if hit else 0
    return sorted(cells.values())


def streaks(days):
    counts = {date.fromisoformat(d): n for d, _, n in days}
    current, cursor = 0, max(counts)
    while counts.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    previous = None
    for day in sorted(counts):
        if counts[day] > 0:
            run = run + 1 if previous == day - timedelta(days=1) else 1
            longest = max(longest, run)
            previous = day
        else:
            run, previous = 0, None
    return current, longest


def fetch_live():
    user = json.loads(_get(f"https://api.github.com/users/{USER}"))
    repos = json.loads(_get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated"))
    bytes_by_language = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        for lang, size in json.loads(_get(repo["languages_url"])).items():
            bytes_by_language[lang] = bytes_by_language.get(lang, 0) + size
    total_bytes = sum(bytes_by_language.values()) or 1
    languages = [[k, round(v * 100 / total_bytes, 1)]
                 for k, v in sorted(bytes_by_language.items(), key=lambda kv: -kv[1])]
    days = parse_contributions(_get(f"https://github.com/users/{USER}/contributions"))
    current, longest = streaks(days)
    return {
        "refreshed": datetime.now(timezone.utc).date().isoformat(),
        "repositories": user["public_repos"],
        "followers": user["followers"],
        "following": user["following"],
        "contributions": sum(n for _, _, n in days),
        "current_streak": current,
        "longest_streak": longest,
        "languages": languages,
        "days": days,
    }


def collect():
    cache = OUT / "data.json"
    try:
        data = fetch_live()
    except Exception as exc:  # offline / rate limited: keep the last good data
        if not cache.exists():
            raise
        print(f"Live GitHub fetch failed ({exc}); using cached assets/data.json")
        return json.loads(cache.read_text(encoding="utf-8"))
    lines = ["{"]
    for key in ("refreshed", "repositories", "followers", "following",
                "contributions", "current_streak", "longest_streak", "languages"):
        lines.append(f'  "{key}": {json.dumps(data[key], ensure_ascii=False)},')
    lines.append('  "days": [')
    lines.append(",\n".join("    " + json.dumps(d, ensure_ascii=False) for d in data["days"]))
    lines.append("  ]")
    lines.append("}")
    cache.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return data


# ------------------------------------------------------------------ hero
def world_map(x, y, width, opacity=0.13, color=ACCENT, dot=2.4):
    cols, rows = len(WORLD[0]), len(WORLD)
    sx = width / cols
    sy = sx * ((140 / rows) / (360 / cols))
    parts = []
    for r, row in enumerate(WORLD):
        for c, ch in enumerate(row):
            if ch == "#":
                parts.append(f"M{num(x + (c + .5) * sx)} {num(y + (r + .5) * sy)}h.01")
    return (f'<path d="{"".join(parts)}" fill="none" stroke="{color}" stroke-width="{dot}" '
            f'stroke-linecap="round" opacity="{opacity}"/>')


def network(nodes, edges, color=ACCENT, opacity=0.30):
    out = []
    for a, b in edges:
        out.append(line(*nodes[a], *nodes[b], color, 1, opacity))
    for i, (x, y) in enumerate(nodes):
        fill = CYAN if i % 3 == 0 else ACCENT
        out.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{fill}" opacity="{min(0.8, opacity + 0.3)}"/>')
    return "".join(out)


def shield_emblem(cx, cy, s=1.0, animate=True):
    a = ACCENT
    out = [f'<g transform="translate({num(cx)} {num(cy)}) scale({s})">']
    out.append(f'<circle r="140" fill="none" stroke="{a}" stroke-opacity=".16"/>')
    out.append(f'<circle r="108" fill="none" stroke="{a}" stroke-opacity=".10"/>')
    for i in range(24):
        ang = math.radians(i * 15)
        r1, r2 = (132, 140) if i % 2 == 0 else (136, 140)
        out.append(line(round(r1 * math.cos(ang), 1), round(r1 * math.sin(ang), 1),
                        round(r2 * math.cos(ang), 1), round(r2 * math.sin(ang), 1),
                        a, 1.4, 0.35))
    if animate:
        out.append(f'<circle class="pulse" r="84" fill="none" stroke="{a}" stroke-width="1.6"/>')
    out.append(f'<circle r="96" fill="url(#gBlue)" opacity=".85"/>')
    out.append(f'<path d="M0 -108L86 -77V-8C86 48 50 88 0 112C-50 88 -86 48 -86 -8V-77Z" '
               f'fill="url(#shieldFill)" stroke="{a}" stroke-width="2.5"/>')
    out.append(f'<path d="M0 -88L69 -64V-8C69 38 40 71 0 90C-40 71 -69 38 -69 -8V-64Z" '
               f'fill="none" stroke="{a}" stroke-opacity=".30" stroke-width="1.4"/>')
    out.append(f'<path d="M-22 -6V-24a22 22 0 0 1 44 0v18" fill="none" stroke="{CYAN}" '
               f'stroke-width="9" stroke-linecap="round"/>')
    out.append(f'<rect x="-34" y="-10" width="68" height="52" rx="11" fill="{CYAN}"/>')
    out.append(f'<circle cx="0" cy="10" r="6" fill="{BG}"/><rect x="-3" y="12" width="6" height="15" rx="3" fill="{BG}"/>')
    out.append("</g>")
    return "".join(out)


def avatar(cx, cy, r, ring=True):
    png = base64.b64encode((OUT / "avatar.png").read_bytes()).decode("ascii")
    out = ""
    if ring:
        out += f'<circle cx="{cx}" cy="{cy}" r="{r + 11}" fill="none" stroke="{PRIMARY}" stroke-opacity=".45" stroke-width="1.4"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="{r + 1.5}" fill="{SURF}" stroke="{ACCENT}" stroke-width="2.5"/>'
    out += (f'<image x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" '
            f'href="data:image/png;base64,{png}" xlink:href="data:image/png;base64,{png}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)"/>')
    return out


def avatar_defs(cx, cy, r):
    return f'<clipPath id="avatarClip"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'


def hero_desktop():
    w, h = 1200, 440
    b = rect(0, 0, w, h, 0, BG, None)
    b += rect(0, 0, w, h, 0, "url(#dots)", None)
    b += world_map(610, 86, 600, opacity=0.11)
    b += network([(30, 58), (92, 30), (156, 66), (228, 34), (300, 62), (372, 28)],
                 [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 2), (3, 5)])
    b += network([(52, 404), (118, 378), (188, 408), (262, 384), (336, 410), (412, 380)],
                 [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 3), (2, 4)])
    b += f'<circle cx="118" cy="220" r="150" fill="url(#gAccent)" opacity=".7"/>'
    b += f'<circle cx="1030" cy="220" r="250" fill="url(#gBlue)" opacity=".55"/>'
    # avatar
    b += avatar(118, 220, 64)
    # text block
    x = 226
    b += text(x, 172, NAME, 46, TEXT, 700, ls="-0.5")
    main = text(x, 214, ROLE_MAIN, 24, ACCENT, 600)
    sep_w = text_width(" | ", 24, 600)
    main += text(x + text_width(ROLE_MAIN, 24, 600) + 2, 214, "|", 24, BORDER, 500)
    main += text(x + text_width(ROLE_MAIN, 24, 600) + sep_w + 2, 214, ROLE_TEAM, 24, CYAN, 600)
    b += main
    b += text(x, 250, TAGLINE, 18.5, BODY, 500, ls=".2")
    bx = x
    for ic, label in SPECIALTIES:
        bw, bs = pill(bx, 276, label, ic, TEXT, SURF, BORDER, 15.5, 40, ACCENT)
        b += bs
        bx += bw + 12
    b += shield_emblem(1030, 220, 1.0)
    return w, h, f"{NAME} — {ROLE_MAIN}, {ROLE_TEAM}. {TAGLINE}", b, avatar_defs(118, 220, 64)


def hero_mobile():
    w, h = 400, 600
    b = rect(0, 0, w, h, 0, BG, None)
    b += rect(0, 0, w, h, 0, "url(#dots)", None)
    b += world_map(40, 352, 320, opacity=0.10, dot=2.0)
    b += network([(24, 40), (62, 22), (338, 36), (372, 60), (30, 128), (372, 132)],
                 [(0, 1), (0, 4), (2, 3), (3, 5)])
    b += f'<circle cx="200" cy="92" r="130" fill="url(#gAccent)" opacity=".65"/>'
    b += avatar(200, 92, 54)
    b += text(200, 194, NAME, 32, TEXT, 700, "middle", ls="-0.3")
    # centered coloured role line
    main_w = text_width(ROLE_MAIN, 17.5, 600)
    team_w = text_width(ROLE_TEAM, 17.5, 600)
    sep_w = text_width(" | ", 17.5, 600)
    total = main_w + sep_w + team_w
    rx = 200 - total / 2
    b += text(rx, 224, ROLE_MAIN, 17.5, ACCENT, 600)
    b += text(rx + main_w + sep_w / 2, 224, "|", 17.5, BORDER, 500, "middle")
    b += text(rx + main_w + sep_w, 224, ROLE_TEAM, 17.5, CYAN, 600)
    b += text(200, 252, TAGLINE, 14.5, BODY, 500, "middle")
    # badges: two centered rows
    width0, s0 = pill(0, 0, SPECIALTIES[0][1], SPECIALTIES[0][0], TEXT, SURF, BORDER, 13.5, 34, ACCENT, pad=12)
    width1, s1 = pill(0, 0, SPECIALTIES[1][1], SPECIALTIES[1][0], TEXT, SURF, BORDER, 13.5, 34, ACCENT, pad=12)
    width2, s2 = pill(0, 0, SPECIALTIES[2][1], SPECIALTIES[2][0], TEXT, SURF, BORDER, 13.5, 34, ACCENT, pad=12)
    gap = 8
    row_w = width0 + gap + width1
    b += f'<g transform="translate({num(200 - row_w / 2)} 272)">{s0}</g>'
    b += f'<g transform="translate({num(200 - row_w / 2 + width0 + gap)} 272)">{s1}</g>'
    b += f'<g transform="translate({num(200 - width2 / 2)} 314)">{s2}</g>'
    b += shield_emblem(200, 468, 0.84)
    return w, h, f"{NAME} — {ROLE_MAIN}, {ROLE_TEAM}. {TAGLINE}", b, avatar_defs(200, 92, 54)


# ------------------------------------------------------------------ stats strip
def stat_group(cx, top, icon_name, value, label, size=46):
    out = icon(icon_name, cx - 12, top, 24, ACCENT, 1.8)
    out += text(cx, top + 84, value, size, TEXT, 700, "middle")
    out += text(cx, top + 112, label, 12.5, MUTED, 600, "middle", ls="1.2")
    return out


def stats_desktop(d):
    w, h = 1200, 170
    b = rect(0, 0, w, h, 0, CARD, None)
    groups = [
        ("repo", str(d["repositories"]), "PUBLIC REPOSITORIES"),
        ("users", str(d["followers"]), "FOLLOWERS"),
        ("user-check", str(d["following"]), "FOLLOWING"),
        ("activity", str(d["contributions"]), "CONTRIBUTIONS · LAST YEAR"),
    ]
    for i, (ic, value, label) in enumerate(groups):
        cx = 150 + i * 300
        b += stat_group(cx, 26, ic, value, label)
        if i:
            b += line(i * 300, 30, i * 300, 138, BORDER, 1, 0.9)
    b += f'<circle cx="972" cy="152" r="3" fill="{SUCCESS}"/>'
    b += text(982, 156, f"Live GitHub data · synced {d['refreshed']}", 11.5, MUTED, 400, opacity=0.85)
    return w, h, ("GitHub statistics: {0} public repositories, {1} followers, {2} following, "
                  "{3} contributions in the last year.").format(d["repositories"], d["followers"],
                                                               d["following"], d["contributions"]), b, ""


def stats_mobile(d):
    w, h = 400, 288
    b = rect(0, 0, w, h, 0, CARD, None)
    groups = [
        ("repo", str(d["repositories"]), "REPOSITORIES"),
        ("users", str(d["followers"]), "FOLLOWERS"),
        ("user-check", str(d["following"]), "FOLLOWING"),
        ("activity", str(d["contributions"]), "CONTRIBUTIONS"),
    ]
    for i, (ic, value, label) in enumerate(groups):
        cx = 100 + (i % 2) * 200
        top = 18 + (i // 2) * 140
        b += stat_group(cx, top, ic, value, label, size=38)
        if i == 1:
            b += line(200, 22, 200, 262, BORDER, 1, 0.9)
    b += line(28, 148, 372, 148, BORDER, 1, 0.9)
    return w, h, ("GitHub statistics: {0} public repositories, {1} followers, {2} following, "
                  "{3} contributions in the last year.").format(d["repositories"], d["followers"],
                                                               d["following"], d["contributions"]), b, ""


# ------------------------------------------------------------------ cards
def card_frame(x, y, w, h, title, icon_name, tag=None, tag_color=MUTED):
    out = rect(x, y, w, h, 14, CARD, BORDER)
    out += icon(icon_name, x + 20, y + 15, 22, ACCENT, 1.9)
    out += text(x + 52, y + 34, title, 20, TEXT, 700)
    if tag:
        out += text(x + w - 20, y + 33, tag, 12, tag_color, 600, "end", ls="1.0")
    return out


def about_card(x, y, w, min_h=None):
    pad = 22
    size, lh = 16, 16 * 1.55
    inner = w - 2 * pad
    y_cur = y + 58
    lines1 = len(wrap(ABOUT[0], inner, size))
    lines2 = len(wrap(ABOUT[1], inner, size))
    text_h = lines1 * lh + 12 + lines2 * lh
    meta_top = y_cur + text_h + 20
    natural = meta_top + 24 + len(ABOUT_META) * 46 - 14 + 18 - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "About Me", "user")
    n1, s = paragraph(x + pad, y_cur + size, ABOUT[0], inner, size, BODY, 400, 1.55)
    out += s
    y2 = y_cur + size + lines1 * lh + 12
    _, s = paragraph(x + pad, y2, ABOUT[1], inner, size, BODY, 400, 1.55)
    out += s
    out += line(x + pad, meta_top, x + w - pad, meta_top, BORDER, 1, 0.8)
    my = meta_top + 20
    for ic, label, value in ABOUT_META:
        out += icon(ic, x + pad, my + 3, 18, ACCENT, 1.8)
        out += text(x + pad + 28, my + 13, label.upper(), 11.5, MUTED, 600, ls=".9")
        out += text(x + pad + 28, my + 33, value, 14.5, BODY, 500)
        my += 46
    return h, out


def skill_chip(x, y, label, level, size=14.5, height=30):
    color = LEVELS[level][1]
    w = 7 + 6 + 6 + text_width(label, size, 500) + 9 + 2
    out = rect(x, y, w, height, 8, SURF, BORDER)
    out += f'<circle cx="{num(x + 10)}" cy="{num(y + height / 2)}" r="3.2" fill="{color}"/>'
    out += text(x + 19, y + height / 2 + size * 0.36, label, size, TEXT, 500)
    return w, out


def skills_block(x, y, w, title, items):
    out = text(x, y + 14, title, 14.5, MUTED, 600)
    cy = y + 24
    cx = x
    for label, level in items:
        cw, cs = skill_chip(cx, cy, label, level)
        if cx + cw > x + w + 1 and cx > x:
            cx = x
            cy += 38
            cw, cs = skill_chip(cx, cy, label, level)
        out += cs
        cx += cw + 6
    return cy + 30 - y, out


def legend(x_right, y, size=12.5):
    """Right-aligned skill level legend. Returns (width, svg)."""
    items = list(LEVELS.values())
    widths = [8 + 6 + text_width(name, size, 500) for name, _ in items]
    gap = 16
    total = sum(widths) + gap * (len(items) - 1)
    x = x_right - total
    out = ""
    for (name, color), wd in zip(items, widths):
        out += f'<circle cx="{num(x + 4)}" cy="{num(y - 4.5)}" r="3.6" fill="{color}"/>'
        out += text(x + 13, y, name, size, MUTED, 500)
        x += wd + gap
    return total, out


def skills_card(x, y, w, min_h=None, mobile=False):
    pad = 22
    inner = w - 2 * pad
    top = y + 58
    if mobile:
        lg_w, lg = legend(x + w - pad, y + 60)
        content_top = y + 82
    else:
        content_top = top
        lg = None
    cols = 2
    col_gap = 16
    col_w = (inner - col_gap) / 2
    col1 = SKILLS[:3]
    col2 = SKILLS[3:]
    heights = []
    blocks = []
    for col_i, col in enumerate((col1, col2)):
        bx = x + pad + col_i * (col_w + col_gap)
        by = content_top
        for title, items in col:
            bh, _ = skills_block(0, 0, col_w, title, items)
            blocks.append((col_i, by, title, items, bh))
            by += bh + 14
        heights.append(by - 14)
    content_bottom = max(heights)
    natural = content_bottom + 20 - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "Technical Skills", "cpu")
    if mobile:
        out += lg
    else:
        out += legend(x + w - pad, y + 33)[1]
    for col_i, by, title, items, bh in blocks:
        bx = x + pad + col_i * (col_w + col_gap)
        _, bs = skills_block(bx, by, col_w, title, items)
        out += bs
    return h, out


def focus_card(x, y, w, min_h=None, mobile=False):
    pad = 20
    inner = w - 2 * pad
    if mobile:
        row_h, gap = 64, 8
        content_top = y + 56
        natural = content_top + len(FOCUS) * row_h + (len(FOCUS) - 1) * gap + pad - y
        h = max(natural, min_h or 0)
        out = card_frame(x, y, w, h, "Focus Areas", "target")
        cy = content_top
        for ic, title, desc in FOCUS:
            out += rect(x + pad, cy, inner, row_h, 12, SURF, BORDER)
            out += rect(x + pad + 12, cy + 14, 36, 36, 9, BG, BORDER)
            out += icon(ic, x + pad + 21, cy + 23, 18, ACCENT, 1.9)
            out += text(x + pad + 60, cy + 27, title, 15.5, TEXT, 700)
            out += text(x + pad + 60, cy + 46, desc, 13.5, MUTED, 400)
            cy += row_h + gap
        return h, out
    gap = 10
    tile_w = (inner - 4 * gap) / 5
    content_top = y + 58
    text_pad = 12
    tw = tile_w - 2 * text_pad
    title_size, desc_size = 15.5, 13.5
    rows = []
    for ic, title, desc in FOCUS:
        t_lines = wrap(title, tw, title_size, 700)
        d_lines = wrap(desc, tw, desc_size)
        rows.append((ic, title, desc, len(t_lines), len(d_lines)))
    title_first = 74
    title_lh = 19
    desc_lh = 18.5
    max_bottom = 0
    for ic, title, desc, tl, dl in rows:
        desc_first = title_first + (tl - 1) * title_lh + 21
        bottom = desc_first + (dl - 1) * desc_lh + 6 + 14
        max_bottom = max(max_bottom, bottom)
    tile_h = max_bottom
    natural = content_top + tile_h + pad - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "Focus Areas", "target")
    for i, (ic, title, desc, tl, dl) in enumerate(rows):
        tx = x + pad + i * (tile_w + gap)
        ty = content_top
        out += rect(tx, ty, tile_w, tile_h, 12, SURF, BORDER)
        out += rect(tx + text_pad, ty + 12, 32, 32, 8, BG, BORDER)
        out += icon(ic, tx + text_pad + 7, ty + 19, 18, ACCENT, 1.9)
        t_lines = wrap(title, tw, title_size, 700)
        for j, l in enumerate(t_lines):
            out += text(tx + text_pad, ty + title_first + j * title_lh, l, title_size, TEXT, 700)
        desc_first = title_first + (tl - 1) * title_lh + 21
        d_lines = wrap(desc, tw, desc_size)
        for j, l in enumerate(d_lines):
            out += text(tx + text_pad, ty + desc_first + j * desc_lh, l, desc_size, MUTED, 400)
    return h, out


def projects_card(x, y, w, min_h=None, mobile=False):
    pad = 20
    inner = w - 2 * pad
    cols = 1 if mobile else 2
    gap = 10 if mobile else 12
    tile_w = (inner - (cols - 1) * gap) / cols
    content_top = y + 56
    text_pad = 16
    tw = tile_w - 2 * text_pad
    name_size, desc_size, desc_lh = 17, 14, 19.5
    prepared = []
    for name, desc, status in PROJECTS:
        d_lines = wrap(desc, tw, desc_size)
        prepared.append((name, d_lines, status))
    max_lines = max(len(d) for _, d, _ in prepared)
    desc_first = 56
    pill_h = 24
    tile_h = desc_first + (max_lines - 1) * desc_lh + 8 + pill_h + 14
    rows = (len(PROJECTS) + cols - 1) // cols
    grid_h = rows * tile_h + (rows - 1) * gap
    note_y = content_top + grid_h + 24
    natural = note_y + 6 + pad - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "Featured Projects", "folder",
                     tag=f"{PUBLISHED_PROJECTS} OF {len(PROJECTS)} PUBLISHED" if not mobile else None)
    for i, (name, d_lines, status) in enumerate(prepared):
        tx = x + pad + (i % cols) * (tile_w + gap)
        ty = content_top + (i // cols) * (tile_h + gap)
        out += rect(tx, ty, tile_w, tile_h, 12, SURF, BORDER)
        out += text(tx + text_pad, ty + 31, name, name_size, TEXT, 700)
        for j, l in enumerate(d_lines):
            out += text(tx + text_pad, ty + desc_first + j * desc_lh, l, desc_size, MUTED, 400)
        color = STATUS_COLORS.get(status, CYAN)
        pw = 12 + 6 + 7 + text_width(status, 12.5, 600) + 12 + 2
        py = ty + tile_h - 14 - pill_h
        out += rect(tx + text_pad, py, pw, pill_h, 12, BG, BORDER)
        out += f'<circle cx="{num(tx + text_pad + 15)}" cy="{num(py + 12)}" r="3.2" fill="{color}"/>'
        out += text(tx + text_pad + 25, py + 16.5, status, 12.5, color, 600)
    out += text(x + pad, note_y, PROJECTS_NOTE, 13, MUTED, 400, opacity=0.9)
    return h, out


# ------------------------------------------------------------------ row 3
def row3(m, d):
    if m:
        w = 400
        pad, gap = 12, 14
        cw = w - 2 * pad
        cards = [about_card, skills_card, focus_card, projects_card]
        heights = []
        for c in cards:
            # natural height (min_h=None, mobile kw)
            try:
                nat = c(0, 0, cw, mobile=True)[0]
            except TypeError:
                nat = c(0, 0, cw)[0]
            heights.append(nat)
        h = pad * 2 + sum(heights) + gap * (len(cards) - 1)
        b = rect(0, 0, w, h, 0, BG, None)
        cy = pad
        for c, nat in zip(cards, heights):
            try:
                ch, cs = c(pad, cy, cw, mobile=True)
            except TypeError:
                ch, cs = c(pad, cy, cw)
            b += cs
            cy += ch + gap
    else:
        w = 1200
        pad, gap = 20, 16
        lw, rw = 502, 638
        rx = pad + lw + 20
        left = [about_card, skills_card]
        right = [focus_card, projects_card]

        def natural(stack):
            return [c(0, 0, lw if stack is left else rw)[0] for c in stack]

        nl = [round(v) for v in natural(left)]
        nr = [round(v) for v in natural(right)]
        tl = sum(nl) + gap * (len(left) - 1)
        tr = sum(nr) + gap * (len(right) - 1)
        total = max(tl, tr)
        h = pad * 2 + total
        b = rect(0, 0, w, h, 0, BG, None)
        for stack, xs, ws, ns, tv in ((left, pad, lw, nl, tl), (right, rx, rw, nr, tr)):
            cy = pad
            extra = total - tv
            shares = [extra // len(stack)] * len(stack)
            for i in range(extra % len(stack)):
                shares[-1 - i] += 1
            for i, (c, nat) in enumerate(zip(stack, ns)):
                ch, cs = c(xs, cy, ws, nat + shares[i])
                b += cs
                cy += ch + gap
    title = ("Main dashboard grid: About Me and Technical Skills on the left; Focus Areas and "
             "Featured Projects on the right.")
    return w, h, title, b, ""


# ------------------------------------------------------------------ row 4
def labs_card(x, y, w, min_h=None, mobile=False):
    pad = 22
    inner = w - 2 * pad
    content_top = y + 62
    row_h = 34
    items_h = len(LABS) * row_h
    div_y = content_top + items_h + 8
    label_y = div_y + 26
    chip_y = label_y + 12
    chip_h = 34
    placed = []
    cx = x + pad
    row_y = chip_y
    for name in PLATFORMS:
        cw = 14 + 8 + 8 + text_width(name, 14, 600) + 14 + 2
        if cx + cw > x + w - pad + 1 and cx > x + pad:
            cx = x + pad
            row_y += chip_h + 8
        placed.append((cx, row_y, cw, name))
        cx += cw + 10
    natural = row_y + chip_h + 20 - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "Labs & Hands-on Practice", "flask")
    cy = content_top
    for item in LABS:
        out += icon("check", x + pad, cy + 5, 20, ACCENT, 1.8)
        out += text(x + pad + 32, cy + 22, item, 15.5, BODY, 400)
        cy += row_h
    out += line(x + pad, div_y, x + w - pad, div_y, BORDER, 1, 0.8)
    out += text(x + pad, label_y, "LEARNING PLATFORMS", 12, MUTED, 600, ls="1.2")
    for cx, row_y, cw, name in placed:
        out += rect(cx, row_y, cw, chip_h, chip_h / 2, SURF, BORDER)
        out += f'<circle cx="{num(cx + 17)}" cy="{num(row_y + chip_h / 2)}" r="3.2" fill="{CYAN}"/>'
        out += text(cx + 26, row_y + chip_h / 2 + 14 * 0.36, name, 14, TEXT, 600)
    return h, out


LEVEL_FILLS = [
    (SURF, 1),
    (PRIMARY, 0.40),
    (PRIMARY, 0.72),
    (ACCENT, 0.92),
    (CYAN, 1),
]


def activity_card(x, y, w, min_h=None, mobile=False, d=None):
    pad = 22 if not mobile else 18
    inner = w - 2 * pad
    out_body = ""
    # --- contribution graph geometry
    days = d["days"]
    first = date.fromisoformat(days[0][0])
    first_sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks = (date.fromisoformat(days[-1][0]) - first_sunday).days // 7 + 1
    label_w = 22 if mobile else 30
    cell = 4.4 if mobile else 7.6
    gap = 1.6 if mobile else 3.0
    pitch = cell + gap
    max_pitch = (inner - label_w + gap) / weeks
    if pitch > max_pitch:
        pitch = max_pitch
        cell = max(2.4, pitch - gap)
    grid_x = x + pad + label_w
    grid_y = y + (72 if mobile else 76)
    grid_w = weeks * pitch - gap
    grid_h = 7 * pitch - gap
    out_body = ""
    for day, level, _count in days:
        dt = date.fromisoformat(day)
        col = (dt - first_sunday).days // 7
        row = (dt.weekday() + 1) % 7
        color, op = LEVEL_FILLS[min(level, 4)]
        extra = ""
        if level == 4:
            extra = f' stroke="{CYAN}" stroke-opacity=".55" stroke-width="1"'
        out_body += (f'<rect x="{num(grid_x + col * pitch)}" y="{num(grid_y + row * pitch)}" '
                     f'width="{num(cell)}" height="{num(cell)}" rx="{num(cell * 0.22)}" '
                     f'fill="{color}" fill-opacity="{op}"{extra}/>')
    # month labels
    last_label = -10
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seen = set()
    for col in range(weeks):
        dt = first_sunday + timedelta(days=col * 7)
        key = (dt.year, dt.month)
        if key in seen:
            continue
        seen.add(key)
        if col - last_label < 3 and col != 0:
            continue
        if col == 0 and dt.month == 12 and first.month == 1:
            continue
        out_body += text(grid_x + col * pitch, grid_y - (8 if mobile else 10),
                         month_names[dt.month - 1], 9.5 if mobile else 11.5, MUTED, 500)
        last_label = col
    # weekday labels
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        if mobile:
            if row == 3:
                out_body += text(grid_x - 5, grid_y + row * pitch + cell * 0.85, name, 9, MUTED, 400, "end")
        else:
            out_body += text(grid_x - 8, grid_y + row * pitch + cell * 0.86, name, 11.5, MUTED, 400, "end")
    # legend: Less -> More (right aligned under graph)
    ly = grid_y + grid_h + (16 if mobile else 20)
    small = 8 if mobile else 10
    legend_items = 5
    lg_w = text_width("Less", small, 400) + 8 + legend_items * (small + 3) - 3 + 8 + text_width("More", small, 400)
    lx = grid_x + grid_w - lg_w
    out_body += text(lx, ly + small - 1, "Less", small, MUTED, 400)
    lx += text_width("Less", small, 400) + 8
    for i, (color, op) in enumerate(LEVEL_FILLS):
        out_body += (f'<rect x="{num(lx + i * (small + 3))}" y="{num(ly - 1)}" width="{small}" '
                     f'height="{small}" rx="2" fill="{color}" fill-opacity="{op}"/>')
    lx += legend_items * (small + 3) - 3 + 8
    out_body += text(lx, ly + small - 1, "More", small, MUTED, 400)

    # --- summary strip
    sy = ly + small + (12 if mobile else 18)
    stats = [("CONTRIBUTIONS", f"{d['contributions']}"),
             ("CURRENT STREAK", f"{d['current_streak']} {'day' if d['current_streak'] == 1 else 'days'}"),
             ("LONGEST STREAK", f"{d['longest_streak']} {'day' if d['longest_streak'] == 1 else 'days'}")]
    sgap = 8 if mobile else 12
    sw = (inner - 2 * sgap) / 3
    sh = 54 if mobile else 68
    for i, (label, value) in enumerate(stats):
        sx = x + pad + i * (sw + sgap)
        out_body += rect(sx, sy, sw, sh, 10, SURF, BORDER)
        out_body += text(sx + sw / 2, sy + (19 if mobile else 24), label, 9.5 if mobile else 11, MUTED, 600, "middle", ls=".8")
        out_body += text(sx + sw / 2, sy + (41 if mobile else 52), value, 19 if mobile else 22, TEXT, 700, "middle")
    # --- top languages
    ty = sy + sh + (14 if mobile else 20)
    div_y = ty
    out_body += line(x + pad, div_y, x + w - pad, div_y, BORDER, 1, 0.8)
    out_body += text(x + pad, div_y + 22, "TOP LANGUAGES", 11 if mobile else 12, MUTED, 600, ls="1.2")
    bar_y = div_y + 32
    bar_h = 9 if mobile else 10
    out_body += rect(x + pad, bar_y, inner, bar_h, bar_h / 2, SURF, None)
    langs = d["languages"] or [["No data", 100.0]]
    palette = [ACCENT, PRIMARY, CYAN, SUCCESS, MUTED]
    bx = x + pad
    for i, (lang, pct) in enumerate(langs):
        seg = inner * pct / 100
        if seg > 0:
            out_body += (f'<rect x="{num(bx)}" y="{bar_y}" width="{num(max(seg - (1 if i < len(langs) - 1 else 0), 1))}" '
                         f'height="{bar_h}" rx="{bar_h / 2}" fill="{palette[i % len(palette)]}"/>')
        bx += seg
    ly2 = bar_y + bar_h + (18 if mobile else 22)
    lx = x + pad
    for i, (lang, pct) in enumerate(langs[:4]):
        color = palette[i % len(palette)]
        out_body += f'<circle cx="{num(lx + 4)}" cy="{num(ly2 - 4.5)}" r="4" fill="{color}"/>'
        out_body += text(lx + 14, ly2, lang, 14, TEXT, 600)
        lx += 14 + text_width(lang, 14, 600) + 8
        out_body += text(lx, ly2, f"{pct:g}%", 13.5, MUTED, 500)
        lx += text_width(f"{pct:g}%", 13.5, 500) + 22
    natural = (ly2 + 6 + 20) - y
    h = max(natural, min_h or 0)
    out = card_frame(x, y, w, h, "GitHub Activity", "activity")
    return h, out + out_body


def row4(m, d):
    if m:
        w = 400
        pad, gap = 12, 14
        cw = w - 2 * pad
        h1, _ = labs_card(0, 0, cw, mobile=True)
        h2, _ = activity_card(0, 0, cw, mobile=True, d=d)
        h = pad * 2 + h1 + gap + h2
        b = rect(0, 0, w, h, 0, BG, None)
        _, s1 = labs_card(pad, pad, cw, mobile=True)
        _, s2 = activity_card(pad, pad + h1 + gap, cw, mobile=True, d=d)
        b += s1 + s2
    else:
        w = 1200
        pad, gap = 20, 16
        lw, rw = 502, 638
        rx = pad + lw + 20
        h1, _ = labs_card(0, 0, lw)
        h2, _ = activity_card(0, 0, rw, d=d)
        total = max(h1, h2)
        h = pad * 2 + total
        b = rect(0, 0, w, h, 0, BG, None)
        _, s1 = labs_card(pad, pad, lw, min_h=total)
        _, s2 = activity_card(rx, pad, rw, min_h=total, d=d)
        b += s1 + s2
    title = ("Practical experience: Labs and hands-on practice with TryHackMe, GitHub and personal "
             "security labs, plus GitHub activity with contribution graph and top languages.")
    return w, h, title, b, ""


# ------------------------------------------------------------------ footer
def contact_item(x, y, icon_name, label, value, live, mobile=False):
    out = ""
    if mobile:
        out += rect(x, y, 38, 38, 10, SURF, BORDER)
        if icon_name == "github":
            out += brand("github", x + 9, y + 9, 20, ACCENT)
        else:
            out += icon(icon_name, x + 9, y + 9, 20, ACCENT, 1.8)
        out += text(x + 52, y + 14, label.upper(), 11, MUTED, 600, ls="1")
        out += text(x + 52, y + 33, value, 15, TEXT if live else MUTED, 600 if live else 500)
        return out
    out += rect(x, y, 40, 40, 10, SURF, BORDER)
    if icon_name == "github":
        out += brand("github", x + 10, y + 10, 20, ACCENT)
    else:
        out += icon(icon_name, x + 10, y + 10, 20, ACCENT, 1.8)
    out += text(x + 54, y + 15, label.upper(), 11, MUTED, 600, ls="1")
    out += text(x + 54, y + 35, value, 15.5, TEXT if live else MUTED, 600 if live else 500)
    return out


def footer_desktop():
    w, h = 1200, 148
    b = rect(0, 0, w, h, 0, CARD, None)
    b += f'<circle cx="18" cy="{h}" r="170" fill="url(#gBlue)" opacity=".38"/>'
    x = 30
    for ic, label, value, live in CONTACT:
        b += contact_item(x, 54, ic, label, value, live)
        x += 54 + max(text_width(value, 15.5, 600), text_width(label.upper(), 11, 600, )) + 34
    b += line(700, 28, 700, h - 28, BORDER, 1, 0.9)
    b += text(1172, 64, MOTTO_1, 21, TEXT, 700, "end", ls=".2")
    b += text(1172, 96, MOTTO_2, 21, ACCENT, 700, "end", ls=".2")
    b += f'<rect x="{1172 - 44}" y="108" width="44" height="3" rx="1.5" fill="{CYAN}"/>'
    return w, h, (f"Contact footer: GitHub github.com/hoangnhanx. LinkedIn and Email coming soon. "
                  f"Motto: {MOTTO_1} {MOTTO_2}"), b, ""


def footer_mobile():
    w = 400
    pad = 20
    b = ""
    y = pad
    for ic, label, value, live in CONTACT:
        b += contact_item(pad, y, ic, label, value, live, mobile=True)
        y += 50
    div_y = y + 6
    b += line(pad, div_y, w - pad, div_y, BORDER, 1, 0.8)
    b += text(w / 2, div_y + 34, MOTTO_1, 19, TEXT, 700, "middle")
    b += text(w / 2, div_y + 60, MOTTO_2, 19, ACCENT, 700, "middle")
    b += f'<rect x="{w / 2 - 22}" y="{div_y + 72}" width="44" height="3" rx="1.5" fill="{CYAN}"/>'
    h = div_y + 72 + 3 + pad
    full = rect(0, 0, w, h, 0, CARD, None) + f'<circle cx="380" cy="0" r="140" fill="url(#gBlue)" opacity=".35"/>' + b
    return w, h, (f"Contact footer: GitHub github.com/hoangnhanx. LinkedIn and Email coming soon. "
                  f"Motto: {MOTTO_1} {MOTTO_2}"), full, ""


# ------------------------------------------------------------------ build
def main():
    OUT.mkdir(exist_ok=True)
    d = collect()
    panels = [
        ("hero", hero_desktop, hero_mobile),
        ("stats", lambda: stats_desktop(d), lambda: stats_mobile(d)),
        ("main-grid", lambda: row3(False, d), lambda: row3(True, d)),
        ("practice", lambda: row4(False, d), lambda: row4(True, d)),
        ("footer", footer_desktop, footer_mobile),
    ]
    written = 0
    for name, desktop, mobile in panels:
        for suffix, make in (("", desktop), ("-mobile", mobile)):
            w, h, title, body, defs = make()
            save(f"{name}{suffix}", w, h, title, body, defs)
            written += 1
    print(f"Wrote {written} panels to {OUT} using data synced {d['refreshed']}")


if __name__ == "__main__":
    main()
