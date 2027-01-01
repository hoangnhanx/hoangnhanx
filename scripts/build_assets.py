"""Build the animated SVG panels (and, when Chrome is available, the GIF assets).

Usage:
    python scripts/build_assets.py            # panels + GIFs
    python scripts/build_assets.py --skip-gifs

Standard library only for the SVG panels. GitHub statistics are fetched from
the public GitHub API and cached in assets/data.json so the script still works
offline. GIF generation renders SVG frames with headless Chrome and assembles
them with Pillow (scripts/build_gifs.py).
"""
import base64
import json
import math
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

from brand_icons import BRAND

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "hoangnhanx"

# ------------------------------------------------------------------ palette
BG = "#070B16"
BG2 = "#0B1424"
CARD = "#101D32"
SURF = "#162640"
PRIMARY = "#2563EB"
ELECTRIC = "#38BDF8"
CYAN = "#22D3EE"
LIGHT = "#7DD3FC"
TEXT = "#F1F5F9"
TEXT2 = "#CBD5E1"
MUTED = "#94A3B8"
SUCCESS = "#22C55E"
WARN = "#F59E0B"
CRIT = "#EF4444"
BORDER = "#1B3252"

FONT = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "Consolas, 'SF Mono', 'Cascadia Mono', Menlo, 'DejaVu Sans Mono', monospace"

# ------------------------------------------------------------------ content
NAME = "Nguyễn Hoàng Nhân"
ROLE_MAIN = "Information Security Student"
ROLE_TEAM = "Blue Team"
MOTTO = "Learning. Building. Detecting. Defending."
PHILOSOPHY = "Learning by building practical security labs."
SPECIALTIES = [
    ("radar", "Detection Engineering"),
    ("alert", "Incident Response"),
    ("flask", "Security Labs"),
]

OVERVIEW = [
    ("shield", "SECURITY FOCUS", "Blue Team Operations",
     "Defensive security and threat detection across the Blue Team workflow."),
    ("radar", "CURRENT LEARNING", "Detection Engineering",
     "Security monitoring, log analysis and incident response."),
    ("flask", "HANDS-ON LABS", "TryHackMe & Personal Labs",
     "Linux fundamentals, network traffic analysis and log analysis."),
    ("folder", "GITHUB PROJECTS", "1 Public Repository",
     "Profile repository only. Lab repositories are not published yet."),
]

ABOUT = [
    "I'm an Information Security student passionate about understanding how systems work, "
    "identifying security weaknesses, and building practical defensive security skills.",
    "My current focus is Blue Team operations, Detection Engineering, Security Monitoring, "
    "and Incident Response.",
    "I believe in learning through hands-on practice, documenting technical knowledge, and "
    "continuously improving my cybersecurity skills.",
]

DOMAINS = [
    ("shield", "BLUE TEAM", "Defensive security and threat detection."),
    ("monitor", "SOC & SECURITY MONITORING", "Monitoring logs, events, and suspicious activity."),
    ("radar", "DETECTION ENGINEERING", "Building and improving detection logic."),
    ("alert", "INCIDENT RESPONSE", "Investigating and responding to security incidents."),
    ("globe", "NETWORK SECURITY", "Understanding protocols and network traffic."),
    ("search", "THREAT HUNTING", "Exploring suspicious behavior and potential threats."),
]

# (category, [(icon kind, icon name, label)])
ARSENAL = [
    ("Operating Systems", [("brand", "linux", "Linux"), ("brand", "windows", "Windows")]),
    ("Programming", [("brand", "python", "Python"), ("brand", "gnubash", "Bash")]),
    ("Networking", [("line", "network", "TCP/IP"), ("line", "server", "DNS"),
                    ("line", "lock", "HTTP/HTTPS")]),
    ("Security Tools", [("brand", "wireshark", "Wireshark"), ("line", "radar", "Nmap")]),
    ("Security Technologies", [("line", "layers", "SIEM"), ("line", "log", "Log Analysis"),
                               ("line", "shield-alert", "Threat Detection")]),
    ("Development", [("brand", "git", "Git"), ("brand", "github", "GitHub"),
                     ("brand", "docker", "Docker")]),
]

PROJECTS = [
    ("Security Lab Notes",
     "Documented notes from security fundamentals and hands-on lab practice.",
     ["Markdown", "Security Notes"], "PLANNED"),
    ("Network Analysis Lab",
     "Packet capture and traffic analysis practice with Wireshark and Nmap.",
     ["Wireshark", "Nmap", "TCP/IP"], "PLANNED"),
    ("Linux Security Practice",
     "Command-line practice covering Linux permissions, logs and hardening.",
     ["Linux", "Bash", "Hardening"], "PLANNED"),
    ("Detection Engineering Lab",
     "Log analysis and detection logic experiments mapped to attacker behavior.",
     ["SIEM", "Log Analysis", "Detection Logic"], "PLANNED"),
    ("Python Security Tools",
     "Small defensive automation scripts built while learning Python.",
     ["Python", "Automation"], "PLANNED"),
]
PROJECTS_NOTE = ("Only the profile repository is public today. Each project card will link to its "
                 "repository once it is published.")

JOURNEY = [
    ("TryHackMe", "Hands-on rooms and guided security exercises."),
    ("Linux fundamentals", "Command line, permissions and system logs."),
    ("Network traffic analysis", "Reading packets and protocols with Wireshark."),
    ("Security monitoring", "Watching logs and events for suspicious activity."),
    ("Log analysis", "Parsing events and building investigation notes."),
    ("Blue Team workflows", "Triage, documentation and response basics."),
    ("Incident response fundamentals", "Investigation steps and response lifecycle."),
]

CONTACT = [
    ("github", "GitHub", "github.com/hoangnhanx", True),
    ("linkedin", "LinkedIn", "Placeholder — coming soon", False),
    ("mail", "Email", "Placeholder — coming soon", False),
]
MOTTO_1 = "Learning to detect."
MOTTO_2 = "Practicing to defend."

# ------------------------------------------------------------------ icons (outline, 24x24)
ICONS = {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
    "shield": '<path d="M12 3l7.5 3v5.5c0 4.8-3.2 8.3-7.5 10.2C7.7 19.8 4.5 16.3 4.5 11.5V6z"/>',
    "shield-alert": ('<path d="M12 3l7.5 3v5.5c0 4.8-3.2 8.3-7.5 10.2C7.7 19.8 4.5 16.3 4.5 11.5V6z"/>'
                     '<path d="M12 8v5M12 16v.01"/>'),
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><path d="M12 12l6-6"/>',
    "monitor": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M6 12h3l2-4 2 7 2-3h3"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "alert": '<path d="M12 3.5l9.5 16.5H2.5z"/><path d="M12 10v4.5M12 17.5v.01"/>',
    "globe": ('<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/>'
              '<path d="M12 3c2.5 2.4 4 5.6 4 9s-1.5 6.6-4 9c-2.5-2.4-4-5.6-4-9s1.5-6.6 4-9z"/>'),
    "network": ('<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/>'
                '<path d="M10.8 7.2L6.2 15.8M13.2 7.2l4.6 8.6M7.5 18h9"/>'),
    "server": ('<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/>'
               '<path d="M7 7.5h.01M7 16.5h.01M11 7.5h6M11 16.5h6"/>'),
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5M3 17l9 5 9-5"/>',
    "log": ('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>'
            '<path d="M14 3v6h6M8 13h8M8 17h5"/>'),
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3M8 15h8"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "pin": '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "book": ('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/>'
             '<path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/>',
    "linkedin": ('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5v6M8 7.5v.01"/>'
                 '<path d="M12 16.5v-6M12 13.2c0-1.5 1-2.7 2.3-2.7s2.2 1.2 2.2 2.7v3.3"/>'),
    "repo": '<path d="M6 3h13v18H7a2 2 0 0 1-2-2V5a2 2 0 0 1 1-2zM5 18a2 2 0 0 1 2-2h12M9 7h6"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "user-check": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M16 11l2 2 4-4"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.01"/>',
    "cpu": ('<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>'
            '<path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>'),
}

# ------------------------------------------------------------------ helpers
def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def text(x, y, value, size=16, fill=TEXT2, weight=400, anchor="start", ls=None, opacity=None, family=None):
    extra = ""
    if ls:
        extra += f' letter-spacing="{ls}"'
    if opacity is not None:
        extra += f' opacity="{opacity}"'
    if family:
        extra += f' font-family="{family}"'
    return (f'<text x="{num(x)}" y="{num(y)}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(value)}</text>')


def rect(x, y, w, h, r=14, fill=CARD, stroke=BORDER, extra=""):
    st = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
            f'rx="{r}" fill="{fill}"{st} {extra}/>')


def line(x1, y1, x2, y2, color=BORDER, width=1, opacity=None, dash=None, extra=""):
    o = f' stroke-opacity="{opacity}"' if opacity is not None else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" '
            f'stroke="{color}" stroke-width="{width}"{o}{d} {extra}/>')


def icon(name, x, y, size, color=ELECTRIC, sw=1.8):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({size / 24:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'{ICONS[name]}</g>')


def brand(name, x, y, size, color=ELECTRIC):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({size / 24:.4f})" fill="{color}">'
            f'<path d="{BRAND[name]}"/></g>')


NARROW = set("ilI.,:;'|!`")


def text_width(value, size, weight=400):
    w = 0.0
    for ch in value:
        if ch == " ":
            w += 0.27
        elif ch in NARROW:
            w += 0.29
        elif ch in "mwMW@":
            w += 0.86
        elif ch.isupper():
            w += 0.64
        elif ch.isdigit():
            w += 0.57
        else:
            w += 0.52
    return w * size * (1.04 if weight >= 600 else 1.0)


def wrap(value, width, size, weight=400):
    lines, current = [], ""
    for word in value.split():
        joined = f"{current} {word}".strip()
        if text_width(joined, size, weight) <= width or not current:
            current = joined
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paragraph(x, y, value, width, size=16, fill=TEXT2, weight=400, leading=1.6, anchor="start"):
    lines = wrap(value, width, size, weight)
    out = "".join(text(x, round(y + i * size * leading, 1), l, size, fill, weight, anchor)
                  for i, l in enumerate(lines))
    return len(lines), out


def pill(x, y, label, icon_name=None, color=TEXT, bg=SURF, stroke=BORDER, size=14,
         height=34, icon_color=ELECTRIC, weight=600, pad=14, icon_sw=1.9):
    ic = round(size * 1.15) if icon_name else 0
    gap = 8 if icon_name else 0
    w = pad + ic + gap + text_width(label, size, weight) + pad + 2
    out = rect(x, y, w, height, height / 2, bg, stroke)
    cx = x + pad
    if icon_name:
        out += icon(icon_name, cx, y + (height - ic) / 2, ic, icon_color, icon_sw)
        cx += ic + gap
    out += text(cx, y + height / 2 + size * 0.36, label, size, color, weight)
    return w, out


# ------------------------------------------------------------------ shared SVG defs
COMMON_DEFS = f"""
<radialGradient id="gElectric"><stop offset="0" stop-color="{ELECTRIC}" stop-opacity=".30"/><stop offset="1" stop-color="{ELECTRIC}" stop-opacity="0"/></radialGradient>
<radialGradient id="gBlue"><stop offset="0" stop-color="{PRIMARY}" stop-opacity=".55"/><stop offset="1" stop-color="{PRIMARY}" stop-opacity="0"/></radialGradient>
<radialGradient id="gCyan"><stop offset="0" stop-color="{CYAN}" stop-opacity=".28"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="shieldFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PRIMARY}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<linearGradient id="barFill" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PRIMARY}"/><stop offset="1" stop-color="{ELECTRIC}"/></linearGradient>
<linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ELECTRIC}" stop-opacity="0"/><stop offset=".5" stop-color="{ELECTRIC}" stop-opacity=".65"/><stop offset="1" stop-color="{ELECTRIC}" stop-opacity="0"/></linearGradient>
<linearGradient id="beamGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{LIGHT}" stop-opacity="0"/><stop offset="1" stop-color="{LIGHT}" stop-opacity=".9"/></linearGradient>
<linearGradient id="fadeDownE" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ELECTRIC}" stop-opacity=".26"/><stop offset="1" stop-color="{ELECTRIC}" stop-opacity="0"/></linearGradient>
<linearGradient id="fadeDownC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".30"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.2" fill="{ELECTRIC}" fill-opacity=".09"/></pattern>
<pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="{ELECTRIC}" stroke-opacity=".05" stroke-width="1"/></pattern>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="0" stdDeviation="9" flood-color="{ELECTRIC}" flood-opacity=".45"/></filter>
<filter id="glowSoft" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="{CYAN}" flood-opacity=".35"/></filter>
""".strip()

COMMON_CSS = f"""
@keyframes pulse{{0%,100%{{opacity:.30}}50%{{opacity:1}}}}
@keyframes glow{{0%,100%{{opacity:.35}}50%{{opacity:.9}}}}
@keyframes flow{{to{{stroke-dashoffset:-36}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes beam{{0%{{transform:translateX(-140px);opacity:0}}10%{{opacity:1}}90%{{opacity:1}}100%{{transform:translateX(1340px);opacity:0}}}}
@keyframes travel{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:1}}94%{{opacity:1}}100%{{transform:translateX(1008px);opacity:0}}}}
@keyframes scanx{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateX(1152px);opacity:0}}}}
@keyframes floaty{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
.pulse{{animation:pulse 3.6s ease-in-out infinite}}
.glow{{animation:glow 4.2s ease-in-out infinite}}
.blink{{animation:blink 1.1s steps(1) infinite}}
.flow{{animation:flow 2.4s linear infinite}}
.beam{{animation:beam 6s linear infinite}}
.travel{{animation:travel 7s linear infinite}}
.scanx{{animation:scanx 8s linear infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def save_svg(name, w, h, title, body, defs="", bg=BG, radius=18, border=True, css=True, clip=True):
    clip_def = f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>' if clip else ""
    bg_rect = f'<rect width="{w}" height="{h}" rx="{radius}" fill="{bg}"/>' if bg else ""
    edge = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{radius - .5}" fill="none" '
            f'stroke="{BORDER}"/>') if border else ""
    style = f"<style>{COMMON_CSS}</style>" if css else ""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, quote=True)}" font-family="{FONT}">
<defs>
{clip_def}
{COMMON_DEFS}
{defs}
{style}
</defs>
{'<g clip-path="url(#clip)">' if clip else '<g>'}
{bg_rect}
{body}
</g>
{edge}
</svg>
'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def header(x, y, w, index, title, tag=None, icon_name=None):
    out = rect(x, y, 4, 24, 2, ELECTRIC, None)
    tx = x + 16
    if icon_name:
        out += icon(icon_name, tx, y + 2, 20, ELECTRIC, 1.9)
        tx += 30
    out += text(tx, y + 19, title, 22, TEXT, 700)
    if tag is None:
        tag = f"SECTION {index}"
    out += text(x + w - 24, y + 18, tag, 11.5, MUTED, 600, "end", ls="1.3", opacity=0.9)
    return out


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


# ------------------------------------------------------------------ panels
def icon_badge(x, y, size, icon_name, accent=ELECTRIC, bg=SURF, kind="line", stroke=BORDER):
    out = rect(x, y, size, size, round(size * 0.25), bg, stroke)
    pad = round(size * 0.22)
    if kind == "brand":
        out += brand(icon_name, x + pad, y + pad, size - 2 * pad, accent)
    else:
        out += icon(icon_name, x + pad, y + pad, size - 2 * pad, accent, 1.9)
    return out


def overview_panel():
    w = 1200
    gap = 14
    tile_w = (w - 40 - 3 * gap) / 4
    top = 72
    pad = 16
    # measure description lines
    prepared = []
    max_lines = 1
    for ic, label, title, desc in OVERVIEW:
        lines = wrap(desc, tile_w - 2 * pad, 14.5)
        max_lines = max(max_lines, len(lines))
        prepared.append((ic, label, title, lines))
    desc_top = 106
    tile_h = desc_top + (max_lines - 1) * 19.5 + 6 + 18
    h = top + tile_h + 22
    body = header(20, 20, w, "02", "Security Overview", "PROFILE SNAPSHOT", "layers")
    for i, (ic, label, title, lines) in enumerate(prepared):
        x = 20 + i * (tile_w + gap)
        y = top
        body += rect(x, y, tile_w, tile_h, 14, CARD, BORDER)
        body += icon_badge(x + pad, y + pad, 36, ic)
        body += text(x + pad + 48, y + 38, label, 11.5, MUTED, 600, ls="1.1")
        body += text(x + pad, y + 82, title, 17.5, TEXT, 700)
        for j, l in enumerate(lines):
            body += text(x + pad, y + desc_top + j * 19.5, l, 14.5, TEXT2, 400)
        body += f'<circle cx="{num(x + tile_w - 20)}" cy="{num(y + 22)}" r="3" fill="{ELECTRIC}" class="pulse" style="animation-delay:{i * .45:.2f}s"/>'
    title = ("Security overview: security focus — Blue Team operations; current learning — detection "
             "engineering, security monitoring, log analysis and incident response; hands-on labs — "
             "TryHackMe and personal labs; GitHub projects — one public repository, lab repositories "
             "not published yet.")
    save_svg("overview", w, h, title, body)
    return w, h


def about_panel():
    w = 1200
    top = 72
    left_w = 812
    body = header(24, 20, w, "03", "About Me", "WHO I AM", "user")
    size, lh = 16.5, 16.5 * 1.62
    y = top + 8
    max_y = y
    for para in ABOUT:
        lines = wrap(para, left_w, size)
        for i, l in enumerate(lines):
            body += text(24, round(y + i * lh, 1), l, size, TEXT2, 400)
        y += len(lines) * lh + 8
        max_y = y
    # side card
    cx, cw = 884, 292
    cy = top
    rows = [("pin", "BASED IN", "Ho Chi Minh City, Vietnam"),
            ("book", "LEARNING PHILOSOPHY", PHILOSOPHY),
            ("target", "CURRENT FOCUS", "Blue Team operations and Detection Engineering")]
    card_h = 58
    packed = []
    for ic, label, value in rows:
        lines = wrap(value, cw - 32 - 30, 14)
        packed.append((ic, label, lines))
        card_h += 22 + len(lines) * 19 + 12
    card_h += 2
    body += rect(cx, cy, cw, card_h, 14, CARD, BORDER)
    body += rect(cx, cy, 4, 26, 2, ELECTRIC, None)
    body += text(cx + 18, cy + 26, "PROFILE", 12, ELECTRIC, 700, ls="1.4")
    ry = cy + 52
    for i, (ic, label, lines) in enumerate(packed):
        body += icon(ic, cx + 18, ry - 2, 18, ELECTRIC, 1.8)
        body += text(cx + 44, ry + 11, label, 10.5, MUTED, 600, ls="1.1")
        for j, l in enumerate(lines):
            body += text(cx + 44, ry + 31 + j * 19, l, 14, TEXT, 500)
        ry += 22 + len(lines) * 19 + 12
    h = round(max(max_y, card_h + top) + 18)
    save_svg("about", w, h,
             "About Me: " + " ".join(ABOUT) + " Based in Ho Chi Minh City, Vietnam. Learning "
             "philosophy: Learning by building practical security labs.", body)
    return w, h


def domains_panel():
    w = 1200
    gap = 16
    tile_w = (w - 40 - 2 * gap) / 3
    tile_h = 142
    top = 72
    h = top + 2 * tile_h + gap + 22
    body = header(20, 20, w, "04", "Security Domains", "06 DOMAINS", "shield")
    for i, (ic, title, desc) in enumerate(DOMAINS):
        x = 20 + (i % 3) * (tile_w + gap)
        y = top + (i // 3) * (tile_h + gap)
        body += rect(x, y, tile_w, tile_h, 14, CARD, BORDER)
        body += f'<rect x="{num(x + 1)}" y="{num(y + 18)}" width="3" height="22" rx="1.5" fill="{ELECTRIC}" opacity=".9"/>'
        body += icon_badge(x + 18, y + 18, 40, ic)
        body += text(x + 70, y + 43, title, 16, TEXT, 700, ls=".5")
        body += f'<circle cx="{num(x + tile_w - 22)}" cy="{num(y + 24)}" r="3.2" fill="{CYAN}" class="pulse" style="animation-delay:{i * .4:.2f}s"/>'
        for j, l in enumerate(wrap(desc, tile_w - 40, 14.5)):
            body += text(x + 20, y + 92 + j * 20.5, l, 14.5, TEXT2, 400)
    save_svg("domains", w, h,
             "Security Domains: " + "; ".join(f"{t.title()} — {d}" for _, t, d in DOMAINS), body)
    return w, h


def chip(x, y, kind, name, label, height=32, size=14.5):
    color = ELECTRIC
    tw = text_width(label, size, 500)
    w = 12 + 15 + 7 + tw + 12 + 2
    out = rect(x, y, w, height, height / 2, SURF, BORDER)
    if kind == "brand":
        out += brand(name, x + 12, y + (height - 15) / 2, 15, color)
    else:
        out += icon(name, x + 12, y + (height - 15) / 2, 15, color, 2.0)
    out += text(x + 34, y + height / 2 + size * 0.36, label, size, TEXT, 500)
    return w, out


def arsenal_panel():
    w = 1200
    gap = 16
    tile_w = (w - 40 - 2 * gap) / 3
    top = 72
    pad = 20
    inner = tile_w - 2 * pad
    # plan chips
    tiles = []
    rows_max = 1
    for cat, items in ARSENAL:
        placed = []
        cx = pad
        row = 0
        for kind, name, label in items:
            cw = 12 + 15 + 7 + text_width(label, 14.5, 500) + 12 + 2
            if cx + cw > pad + inner + 1 and cx > pad:
                cx = pad
                row += 1
            placed.append((cx, row, kind, name, label))
            cx += cw + 8
        rows_max = max(rows_max, row + 1)
        tiles.append(placed)
    chips_top = 48
    tile_h = chips_top + rows_max * 32 + (rows_max - 1) * 8 + 20
    h = top + 2 * tile_h + gap + 22
    body = header(20, 20, w, "05", "Technical Arsenal", "TOOLS & TECHNOLOGIES", "cpu")
    for i, ((cat, items), placed) in enumerate(zip(ARSENAL, tiles)):
        x = 20 + (i % 3) * (tile_w + gap)
        y = top + (i // 3) * (tile_h + gap)
        body += rect(x, y, tile_w, tile_h, 14, CARD, BORDER)
        body += text(x + pad, y + 30, cat.upper(), 12, MUTED, 600, ls="1.2")
        for cx, row, kind, name, label in placed:
            wd, cs = chip(x + cx, y + chips_top + row * 40, kind, name, label)
            body += cs
    save_svg("arsenal", w, h,
             "Technical arsenal: Operating Systems — Linux, Windows; Programming — Python, Bash; "
             "Networking — TCP/IP, DNS, HTTP/HTTPS; Security Tools — Wireshark, Nmap; Security "
             "Technologies — SIEM, Log Analysis, Threat Detection; Development — Git, GitHub, Docker.",
             body)
    return w, h


def projects_panel():
    w = 1200
    gap = 16
    tile_w = (w - 40 - 2 * gap) / 3
    top = 72
    pad = 18
    inner = tile_w - 2 * pad
    prepared = []
    max_lines = 2
    for name, desc, tags, status in PROJECTS:
        lines = wrap(desc, inner, 14)
        max_lines = max(max_lines, len(lines))
        prepared.append((name, lines, tags, status))
    desc_top = 60
    desc_lh = 19.5
    tags_y = desc_top + (max_lines - 1) * desc_lh + 16
    foot_y = tags_y + 24 + 18
    tile_h = foot_y + 26 + 16
    h = top + 2 * tile_h + gap + 22
    body = header(20, 20, w, "06", "Security Labs & Projects", "05 PLANNED LABS", "flask")
    for i, (name, lines, tags, status) in enumerate(prepared):
        x = 20 + (i % 3) * (tile_w + gap)
        y = top + (i // 3) * (tile_h + gap)
        body += rect(x, y, tile_w, tile_h, 14, CARD, BORDER)
        body += icon_badge(x + pad, y + pad, 34, "flask")
        body += text(x + pad + 46, y + 40, name, 17, TEXT, 700)
        for j, l in enumerate(lines):
            body += text(x + pad, y + desc_top + j * desc_lh, l, 14, TEXT2, 400)
        tx = x + pad
        for tag in tags:
            tw = text_width(tag, 12.5, 600)
            cw = 10 + tw + 10 + 2
            body += rect(tx, y + tags_y, cw, 24, 7, SURF, BORDER)
            body += text(tx + 11, y + tags_y + 16, tag, 12.5, LIGHT, 600)
            tx += cw + 6
        # footer: status pill + repository state
        color = LIGHT
        pw = 12 + 6 + 7 + text_width(status, 11.5, 700) + 12 + 2
        body += rect(x + pad, y + foot_y, pw, 26, 13, SURF, BORDER)
        body += f'<circle cx="{num(x + pad + 15)}" cy="{num(y + foot_y + 13)}" r="3.2" fill="{color}" class="pulse" style="animation-delay:{i * .4:.2f}s"/>'
        body += text(x + pad + 25, y + foot_y + 17, status, 11.5, color, 700, ls=".8")
        rx = x + tile_w - pad
        note = "Repository · not published yet"
        body += text(rx - 20, y + foot_y + 17, note, 12.5, MUTED, 500, "end")
        body += icon("repo", rx - 20 - text_width(note, 12.5, 500) - 4, y + foot_y + 3, 16, MUTED, 1.8)
    # sixth cell: repository status note
    x = 20 + 2 * (tile_w + gap)
    y = top + (tile_h + gap)
    body += rect(x, y, tile_w, tile_h, 14, SURF, BORDER, 'stroke-dasharray="6 6"')
    body += icon_badge(x + pad, y + pad, 34, "info", CYAN, BG)
    body += text(x + pad + 46, y + 40, "Repository Status", 17, TEXT, 700)
    for j, l in enumerate(wrap(PROJECTS_NOTE, inner, 14.5)):
        body += text(x + pad, y + 78 + j * 21, l, 14.5, TEXT2, 400)
    body += brand("github", x + pad, y + tile_h - 44, 18, ELECTRIC)
    body += text(x + pad + 26, y + tile_h - 30, f"github.com/{USER}", 14.5, ELECTRIC, 600)
    save_svg("projects", w, h,
             "Security Labs and Projects: " + "; ".join(
                 f"{n} ({', '.join(t)}), status {s.title()}, repository not published yet"
                 for n, _, t, s in PROJECTS) + ". " + PROJECTS_NOTE, body)
    return w, h


def journey_panel():
    w = 1200
    top = 72
    n = len(JOURNEY)
    cx0, cx1 = 96, 1104
    step = (cx1 - cx0) / (n - 1)
    line_y = 118
    body = header(20, 20, w, "07", "Learning Journey", "LEARNING PATH", "book")
    body += f'<line x1="{cx0}" y1="{line_y}" x2="{cx1}" y2="{line_y}" stroke="url(#lineGrad)" stroke-width="2"/>'
    body += f'<line x1="{cx0}" y1="{line_y}" x2="{cx1}" y2="{line_y}" stroke="{ELECTRIC}" stroke-width="2" stroke-opacity=".28" stroke-dasharray="3 9" class="flow"/>'
    body += f'<circle cx="{cx0}" cy="{line_y}" r="3.6" fill="{LIGHT}" class="travel"/>'
    titles_bottom = 0
    packed = []
    for i, (title, desc) in enumerate(JOURNEY):
        cx = cx0 + i * step
        t_lines = wrap(title, 150, 15.5, 700)
        d_lines = wrap(desc, 152, 13)
        packed.append((cx, t_lines, d_lines))
        titles_bottom = max(titles_bottom, 142 + (len(t_lines) - 1) * 19 + 22 + (len(d_lines) - 1) * 18 + 6)
    for i, (cx, t_lines, d_lines) in enumerate(packed):
        body += text(cx, 94, f"{i + 1:02d}", 12, ELECTRIC, 700, "middle", ls="1.2", family=MONO)
        body += f'<circle cx="{num(cx)}" cy="{line_y}" r="14" fill="url(#gElectric)" class="glow" style="animation-delay:{i * .35:.2f}s"/>'
        body += f'<circle cx="{num(cx)}" cy="{line_y}" r="8" fill="{BG}" stroke="{ELECTRIC}" stroke-width="2.2"/>'
        body += f'<circle cx="{num(cx)}" cy="{line_y}" r="3.4" fill="{CYAN}" class="pulse" style="animation-delay:{i * .35:.2f}s"/>'
        ty = 142
        for j, l in enumerate(t_lines):
            body += text(cx, ty + j * 19, l, 15.5, TEXT, 700, "middle")
        dy = ty + (len(t_lines) - 1) * 19 + 22
        for j, l in enumerate(d_lines):
            body += text(cx, dy + j * 18, l, 13, TEXT2, 400, "middle")
    h = round(titles_bottom + 20)
    save_svg("journey", w, h,
             "Learning Journey: " + ", ".join(t for t, _ in JOURNEY) + ".", body)
    return w, h


LEVEL_FILLS = [(SURF, 1), (PRIMARY, 0.45), (PRIMARY, 0.78), (ELECTRIC, 0.9), (CYAN, 1)]


def analytics_panel(d):
    w = 1200
    top = 72
    body = header(20, 20, w, "08", "GitHub Analytics", f"LIVE DATA · SYNCED {d['refreshed']}", "activity")
    # stat cards
    gap = 14
    sw = (w - 40 - 3 * gap) / 4
    sh = 88
    stats = [("repo", "PUBLIC REPOSITORIES", str(d["repositories"])),
             ("users", "FOLLOWERS", str(d["followers"])),
             ("user-check", "FOLLOWING", str(d["following"])),
             ("activity", "CONTRIBUTIONS · LAST YEAR", str(d["contributions"]))]
    for i, (ic, label, value) in enumerate(stats):
        x = 20 + i * (sw + gap)
        y = top
        body += rect(x, y, sw, sh, 14, CARD, BORDER)
        body += text(x + 18, y + 28, label, 11.5, MUTED, 600, ls="1.1")
        body += text(x + 18, y + 66, value, 32, TEXT, 700)
        body += icon(ic, x + sw - 40, y + 16, 22, ELECTRIC, 1.8)
    # heatmap card
    row_y = top + sh + 16
    lw, rw = 698, 446
    ch = 184
    lx, rx = 20, 20 + lw + 16
    body += rect(lx, row_y, lw, ch, 14, CARD, BORDER)
    body += text(lx + 20, row_y + 28, "Contribution Graph", 14, TEXT, 600)
    body += text(lx + lw - 20, row_y + 28, "LAST 12 MONTHS", 11, MUTED, 600, "end", ls="1.1")
    days = d["days"]
    first = date.fromisoformat(days[0][0])
    first_sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks = (date.fromisoformat(days[-1][0]) - first_sunday).days // 7 + 1
    label_w = 30
    avail = lw - 40 - label_w
    gap_cell = 3.2
    pitch = (avail + gap_cell) / weeks
    cell = max(4.0, pitch - gap_cell)
    grid_x = lx + 20 + label_w
    grid_y = row_y + 58
    grid_w = weeks * pitch - (pitch - cell)
    grid_h = 7 * pitch - (pitch - cell)
    for day, level, _count in days:
        dt = date.fromisoformat(day)
        col = (dt - first_sunday).days // 7
        row = (dt.weekday() + 1) % 7
        color, op = LEVEL_FILLS[min(level, 4)]
        extra = f' stroke="{CYAN}" stroke-opacity=".6" stroke-width="1"' if level == 4 else ""
        body += (f'<rect x="{num(grid_x + col * pitch)}" y="{num(grid_y + row * pitch)}" '
                 f'width="{num(cell)}" height="{num(cell)}" rx="{num(cell * 0.22)}" '
                 f'fill="{color}" fill-opacity="{op}"{extra}/>')
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seen, last_label = set(), -10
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
        body += text(grid_x + col * pitch, grid_y - 10, months[dt.month - 1], 11.5, MUTED, 500)
        last_label = col
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += text(grid_x - 8, grid_y + row * pitch + cell * 0.86, name, 11.5, MUTED, 400, "end")
    # legend
    ly = grid_y + grid_h + 22
    small = 10
    legend_w = text_width("Less", small) + 8 + 5 * (small + 3) - 3 + 8 + text_width("More", small)
    px = grid_x + grid_w - legend_w
    body += text(px, ly + small - 1, "Less", small, MUTED)
    px += text_width("Less", small) + 8
    for i, (color, op) in enumerate(LEVEL_FILLS):
        body += (f'<rect x="{num(px + i * (small + 3))}" y="{num(ly - 1)}" width="{small}" '
                 f'height="{small}" rx="2" fill="{color}" fill-opacity="{op}"/>')
    px += 5 * (small + 3) - 3 + 8
    body += text(px, ly + small - 1, "More", small, MUTED)
    # right card: streaks + top languages
    body += rect(rx, row_y, rw, ch, 14, CARD, BORDER)
    body += text(rx + 20, row_y + 28, "Activity Summary", 14, TEXT, 600)
    half = (rw - 40 - 12) / 2
    streak = [("CURRENT STREAK", f"{d['current_streak']} {'day' if d['current_streak'] == 1 else 'days'}"),
              ("LONGEST STREAK", f"{d['longest_streak']} {'day' if d['longest_streak'] == 1 else 'days'}")]
    for i, (label, value) in enumerate(streak):
        sx = rx + 20 + i * (half + 12)
        body += rect(sx, row_y + 42, half, 58, 10, SURF, BORDER)
        body += text(sx + 14, row_y + 62, label, 10.5, MUTED, 600, ls=".9")
        body += text(sx + 14, row_y + 88, value, 19, TEXT, 700)
    body += text(rx + 20, row_y + 126, "TOP LANGUAGES", 11.5, MUTED, 600, ls="1.1")
    bar_y = row_y + 136
    body += rect(rx + 20, bar_y, rw - 40, 10, 5, SURF, None)
    langs = d["languages"] or [["No data", 100.0]]
    palette = [ELECTRIC, PRIMARY, CYAN, SUCCESS, MUTED]
    bx = rx + 20
    for i, (lang, pct) in enumerate(langs):
        seg = (rw - 40) * pct / 100
        if seg > 0:
            body += (f'<rect x="{num(bx)}" y="{bar_y}" width="{num(max(seg - (1 if i < len(langs) - 1 else 0), 1))}" '
                     f'height="10" rx="5" fill="{palette[i % len(palette)]}"/>')
        bx += seg
    lx2 = rx + 20
    for i, (lang, pct) in enumerate(langs[:3]):
        color = palette[i % len(palette)]
        body += f'<circle cx="{num(lx2 + 4)}" cy="{num(row_y + 168)}" r="4" fill="{color}"/>'
        body += text(lx2 + 14, row_y + 172, lang, 14, TEXT, 600)
        lx2 += 14 + text_width(lang, 14, 600) + 8
        body += text(lx2, row_y + 172, f"{pct:g}%", 13.5, MUTED, 500)
        lx2 += text_width(f"{pct:g}%", 13.5, 500) + 20
    note_y = row_y + ch + 22
    body += text(24, note_y, f"Statistics synced from the public GitHub API on {d['refreshed']}. "
                 "Run scripts/build_assets.py (or the Update dashboard workflow) to refresh.", 11.5, MUTED, 400, opacity=0.85)
    h = note_y + 10
    save_svg("analytics", w, h,
             f"GitHub Analytics: {d['repositories']} public repositories, {d['followers']} followers, "
             f"{d['following']} following, {d['contributions']} contributions in the last year, "
             f"current streak {d['current_streak']} day, longest streak {d['longest_streak']} day, "
             "top languages: " + ", ".join(f"{k} {v:g}%" for k, v in langs) + ".", body)
    return w, h


def contact_panel():
    w = 1200
    h = 196
    body = header(20, 20, w, "09", "Contact", "LET'S CONNECT", "mail")
    x = 24
    for ic, label, value, live in CONTACT:
        y = 84
        body += rect(x, y, 40, 40, 10, SURF, BORDER)
        if ic == "github":
            body += brand("github", x + 10, y + 10, 20, ELECTRIC)
        else:
            body += icon(ic, x + 10, y + 10, 20, ELECTRIC, 1.8)
        body += text(x + 54, y + 14, label.upper(), 11, MUTED, 600, ls="1.1")
        body += text(x + 54, y + 35, value, 15, TEXT if live else MUTED, 600 if live else 500)
        x += 54 + max(text_width(value, 15, 600), text_width(label.upper(), 11, 600)) + 34
    body += line(716, 74, 716, h - 26, BORDER, 1, 0.9)
    body += text(1176, 106, MOTTO_1, 22, TEXT, 700, "end", ls=".2")
    body += text(1176, 138, MOTTO_2, 22, ELECTRIC, 700, "end", ls=".2")
    body += f'<rect x="{1176 - 46}" y="152" width="46" height="3" rx="1.5" fill="{CYAN}"/>'
    save_svg("contact", w, h,
             "Contact: GitHub github.com/hoangnhanx. LinkedIn and Email placeholders coming soon. "
             "Closing statement: Learning to detect. Practicing to defend.", body)
    return w, h


# ------------------------------------------------------------------ standalone animated SVG components
def divider_svg():
    w, h = 1200, 34
    defs = f"""
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{LIGHT}" stop-opacity="0"/><stop offset=".7" stop-color="{LIGHT}" stop-opacity=".9"/><stop offset="1" stop-color="{CYAN}" stop-opacity="1"/></linearGradient>
"""
    css = f"""
@keyframes beam{{0%{{transform:translateX(-140px);opacity:0}}12%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX(1340px);opacity:0}}}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
@keyframes ring{{0%{{transform:scale(.6);opacity:.7}}100%{{transform:scale(2.2);opacity:0}}}}
.beam{{animation:beam 6s linear infinite}}
.dot{{animation:pulse 3.2s ease-in-out infinite}}
.ring{{animation:ring 3.2s ease-out infinite;transform-origin:600px 17px}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    body = f'''<style>{css}</style>
{defs}
<line x1="24" y1="17" x2="1176" y2="17" stroke="url(#lineGrad)" stroke-width="1.2"/>
<line x1="470" y1="17" x2="582" y2="17" stroke="{ELECTRIC}" stroke-width="1.2" stroke-opacity=".35" stroke-dasharray="2 6"/>
<line x1="618" y1="17" x2="730" y2="17" stroke="{ELECTRIC}" stroke-width="1.2" stroke-opacity=".35" stroke-dasharray="2 6"/>
<rect x="0" y="16" width="120" height="2" rx="1" fill="url(#beam)" class="beam"/>
<circle cx="600" cy="17" r="15" fill="none" stroke="{ELECTRIC}" stroke-width="1" class="ring"/>
<rect x="590" y="7" width="20" height="20" rx="4" transform="rotate(45 600 17)" fill="{BG}" stroke="{ELECTRIC}" stroke-width="1.6"/>
<circle cx="600" cy="17" r="3" fill="{CYAN}" class="dot"/>
<circle cx="450" cy="17" r="1.6" fill="{ELECTRIC}" opacity=".7"/><circle cx="750" cy="17" r="1.6" fill="{ELECTRIC}" opacity=".7"/>
<circle cx="300" cy="17" r="1.3" fill="{ELECTRIC}" opacity=".45"/><circle cx="900" cy="17" r="1.3" fill="{ELECTRIC}" opacity=".45"/>
'''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Section divider" font-family="{FONT}">
<defs>{COMMON_DEFS}</defs>
{body}
</svg>
'''
    (OUT / "section-divider.svg").write_text(svg, encoding="utf-8", newline="\n")


def terminal_svg():
    w, h = 1200, 112
    lines = [
        (28, 60, "[ SYSTEM STATUS: ", "ACTIVE", SUCCESS, " ]"),
        (28, 86, "[ SECURITY MODE: ", "BLUE TEAM", ELECTRIC, " ]"),
        (616, 60, "[ MONITORING: ", "ENABLED", CYAN, " ]"),
        (616, 86, "[ THREAT DETECTION: ", "READY", LIGHT, " ]"),
    ]
    body = f'<path d="M16 0H1184A16 16 0 0 1 1200 16V31H0V16A16 16 0 0 1 16 0Z" fill="{SURF}"/>'
    body += line(0, 31, w, 31, BORDER, 1)
    for i, c in enumerate((CRIT, WARN, SUCCESS)):
        body += f'<circle cx="{22 + i * 18}" cy="15.5" r="4.5" fill="{c}" opacity=".85"/>'
    body += text(80, 19.5, "status — blue-team@hoangnhanx", 12, MUTED, 500, family=MONO)
    body += text(w - 20, 19.5, "DECORATIVE INDICATORS · NOT A LIVE SECURITY SYSTEM", 10.5, MUTED, 600, "end", ls="1.0", opacity=0.85)
    for x, y, pre, val, color, post in lines:
        body += (f'<text x="{x}" y="{y}" font-size="14.5" font-family="{MONO}" fill="{MUTED}" xml:space="preserve">'
                 f'{escape(pre)}<tspan fill="{color}" font-weight="700">{escape(val)}</tspan>{escape(post)}</text>')
    last_x, last_y = 616, 86
    cx = last_x + text_width("[ THREAT DETECTION: READY ]", 14.5) * 1.0 + 6
    body += f'<rect x="{num(cx)}" y="{last_y - 13}" width="8.5" height="16" rx="1" fill="{CYAN}" class="blink"/>'
    save_svg("terminal-status", w, h,
             "Terminal status (decorative): SYSTEM STATUS: ACTIVE. SECURITY MODE: BLUE TEAM. "
             "MONITORING: ENABLED. THREAT DETECTION: READY.", body)


def smooth_path(points):
    """Catmull-Rom through points -> cubic Bezier path string."""
    d = f"M{num(points[0][0])} {num(points[0][1])}"
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} {num(p2[0])} {num(p2[1])}"
    return d


def activity_svg():
    w, h = 1200, 176
    pts = [(24, 124), (110, 112), (180, 120), (260, 84), (340, 98), (420, 122), (500, 106),
           (580, 62), (660, 78), (740, 110), (820, 96), (900, 70), (980, 90), (1060, 112),
           (1120, 94), (1176, 82)]
    curve = smooth_path(pts)
    area = f"{curve} L1176 150 L24 150 Z"
    body = header(20, 14, w, "", "Security Activity Monitor", "ILLUSTRATIVE · NOT LIVE DATA", "activity")
    # grid
    for gy in (70, 100, 130, 150):
        body += line(24, gy, 1176, gy, BORDER, 1, 0.7, "2 7")
    for gx in (24, 264, 504, 744, 984, 1176):
        body += line(gx, 62, gx, 150, BORDER, 1, 0.45)
    body += f'<path d="{area}" fill="url(#fadeDownE)"/>'
    body += f'<path d="{curve}" fill="none" stroke="{ELECTRIC}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    body += f'<path d="{curve}" fill="none" stroke="{LIGHT}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="4 16" class="flow"/>'
    for i, (px, py) in enumerate(((260, 84), (580, 62), (900, 70))):
        body += f'<circle cx="{px}" cy="{py}" r="11" fill="url(#gCyan)" class="pulse" style="animation-delay:{i * .6:.2f}s"/>'
        body += f'<circle cx="{px}" cy="{py}" r="3.6" fill="{CYAN}"/>'
    # moving tracker dot (SMIL) + halo
    body += (f'<circle r="9" fill="{CYAN}" opacity=".22"><animateMotion dur="8s" repeatCount="indefinite" path="{curve}"/></circle>'
             f'<circle r="3.4" fill="{LIGHT}"><animateMotion dur="8s" repeatCount="indefinite" path="{curve}"/></circle>')
    # axis labels
    for i, lab in enumerate(("−60m", "−45m", "−30m", "−15m", "now")):
        ax = 24 + i * (1152 / 4)
        anchor = "start" if i == 0 else ("end" if i == 4 else "middle")
        body += text(ax, 164, lab, 10.5, MUTED, 500, anchor, family=MONO, opacity=0.85)
    save_svg("activity-visualization", w, h,
             "Illustrative security activity visualization: animated blue telemetry line graph with "
             "pulsing nodes. Decorative only — not live GitHub or system data.", body)


def hero_mobile_svg():
    w, h = 420, 580
    body = f'<rect width="{w}" height="{h}" fill="url(#dots)"/>'
    body += f'<circle cx="210" cy="420" r="210" fill="url(#gBlue)" opacity=".5"/>'
    body += f'<circle cx="210" cy="86" r="130" fill="url(#gElectric)" opacity=".45"/>'
    body += text(210, 98, NAME, 33, TEXT, 700, "middle", ls="-.3")
    main_w = text_width(ROLE_MAIN, 17, 600)
    team_w = text_width(ROLE_TEAM, 17, 600)
    sep_w = text_width(" | ", 17, 600)
    rx = 210 - (main_w + sep_w + team_w) / 2
    body += text(rx, 130, ROLE_MAIN, 17, ELECTRIC, 600)
    body += text(rx + main_w + sep_w / 2, 130, "|", 17, BORDER, 500, "middle")
    body += text(rx + main_w + sep_w, 130, ROLE_TEAM, 17, CYAN, 600)
    body += text(210, 160, MOTTO, 14.5, TEXT2, 500, "middle")
    # badges in two centered rows
    widths = []
    for ic, label in SPECIALTIES:
        widths.append(pill(0, 0, label, ic, TEXT, SURF, BORDER, 13.5, 34, ELECTRIC, pad=12)[0])
    gap = 8
    row_w = widths[0] + gap + widths[1]
    bx = 210 - row_w / 2
    _, s0 = pill(bx, 186, SPECIALTIES[0][1], SPECIALTIES[0][0], TEXT, SURF, BORDER, 13.5, 34, ELECTRIC, pad=12)
    _, s1 = pill(bx + widths[0] + gap, 186, SPECIALTIES[1][1], SPECIALTIES[1][0], TEXT, SURF, BORDER, 13.5, 34, ELECTRIC, pad=12)
    _, s2 = pill(210 - widths[2] / 2, 228, SPECIALTIES[2][1], SPECIALTIES[2][0], TEXT, SURF, BORDER, 13.5, 34, ELECTRIC, pad=12)
    body += s0 + s1 + s2
    # static-but-lightly-animated shield (animated SVG fallback for the GIF)
    body += '<g transform="translate(210 420) scale(.95)">'
    body += f'<circle r="140" fill="none" stroke="{ELECTRIC}" stroke-opacity=".18"/>'
    body += f'<circle r="108" fill="none" stroke="{ELECTRIC}" stroke-opacity=".12"/>'
    body += f'<circle r="96" fill="url(#gBlue)" opacity=".8"/>'
    body += f'<circle r="84" fill="none" stroke="{ELECTRIC}" stroke-width="1.6" class="scanring"/>'
    body += f'<path d="{SHIELD_D}" fill="url(#shieldFill)" stroke="{ELECTRIC}" stroke-width="2.5" filter="url(#glow)"/>'
    body += f'<path d="{SHIELD_INNER_D}" fill="none" stroke="{ELECTRIC}" stroke-opacity=".3" stroke-width="1.4"/>'
    body += lock_group()
    body += "</g>"
    css = f"""
@keyframes scanring{{0%{{r:84;opacity:.55}}100%{{r:150;opacity:0}}}}
.scanring{{animation:scanring 4.5s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(NAME + " — " + ROLE_MAIN + ", " + ROLE_TEAM + ". " + MOTTO, quote=True)}" font-family="{FONT}">
<defs>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
{COMMON_DEFS}
<style>{css}</style>
</defs>
<g clip-path="url(#clip)">
<rect width="{w}" height="{h}" fill="{BG}"/>
{body}
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="17.5" fill="none" stroke="{BORDER}"/>
</svg>
'''
    (OUT / "hero-mobile.svg").write_text(svg, encoding="utf-8", newline="\n")


SHIELD_D = "M0 -108L86 -77V-8C86 48 50 88 0 112C-50 88 -86 48 -86 -8V-77Z"
SHIELD_INNER_D = "M0 -88L69 -64V-8C69 38 40 71 0 90C-40 71 -69 38 -69 -8V-64Z"
SHIELD_CLIP_DEF = f'<clipPath id="shieldClip"><path d="{SHIELD_D}"/></clipPath>'


def lock_group():
    return (f'<path d="M-22 -6V-24a22 22 0 0 1 44 0v18" fill="none" stroke="{CYAN}" '
            f'stroke-width="9" stroke-linecap="round"/>'
            f'<rect x="-34" y="-10" width="68" height="52" rx="11" fill="{CYAN}"/>'
            f'<circle cx="0" cy="10" r="6" fill="{BG}"/><rect x="-3" y="12" width="6" height="15" rx="3" fill="{BG}"/>')


# ------------------------------------------------------------------ build
def build_panels():
    OUT.mkdir(exist_ok=True)
    d = collect()
    overview_panel()
    about_panel()
    domains_panel()
    arsenal_panel()
    projects_panel()
    journey_panel()
    analytics_panel(d)
    contact_panel()
    divider_svg()
    terminal_svg()
    activity_svg()
    hero_mobile_svg()
    return d


def main():
    skip_gifs = "--skip-gifs" in sys.argv
    d = build_panels()
    print(f"Wrote 12 SVG assets to {OUT} (data synced {d['refreshed']})")
    if skip_gifs:
        return
    try:
        import build_gifs
    except Exception as exc:  # Pillow missing -> keep the existing GIF files
        print(f"GIF builder unavailable ({exc}); existing GIF assets were kept")
        return
    made = build_gifs.build_all(OUT, d)
    if made:
        print(f"Wrote {made} GIF assets to {OUT}")
    else:
        print("Headless Chrome not found; existing GIF assets were kept")


if __name__ == "__main__":
    main()
