"""Generate the README panels in assets/ (wide and phone layouts).

Edit the text below, then run:  python scripts/build_assets.py
Standard library only.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------------------------------------------------------------- content
NAME = "Nguyễn Hoàng Nhân"
ROLE = "Information Security | Blue Team"
TAGLINE = "Learning by building practical security labs."

OVERVIEW = [
    ("pin", "blue", "Based in", "Ho Chi Minh City, Vietnam"),
    ("flask", "mint", "How I learn", "Building practical security labs"),
    ("calendar", "amber", "On GitHub since", "January 2027"),
]

DOMAINS = [
    ("shield", "blue", "Blue Team", "Core focus",
     "Defending systems and keeping them resilient."),
    ("radar", "lavender", "Detection Engineering", "Core focus",
     "Turning attacker behavior into reliable alerts."),
    ("bolt", "amber", "Incident Response", "Core focus",
     "Containing threats and restoring normal service."),
    ("flask", "mint", "Security Labs", "Core focus",
     "Testing ideas safely in hands-on environments."),
    ("monitor", "cyan", "Security Monitoring", "Supporting area",
     "Watching logs and events for early warning signs."),
    ("search", "rose", "Threat Hunting", "Supporting area",
     "Looking for activity that alerts did not catch."),
]

SKILLS = [
    ("data", "blue", "Collect", ["Log sources", "Event parsing", "Network data"]),
    ("radar", "lavender", "Detect", ["Detection rules", "ATT&CK mapping", "Alert tuning"]),
    ("search", "cyan", "Investigate", ["Alert triage", "Correlation", "Timelines"]),
    ("bolt", "amber", "Respond", ["Containment", "Eradication", "Recovery"]),
    ("trend", "mint", "Improve", ["Lessons learned", "Coverage gaps", "Playbooks"]),
]

ROADMAP = [
    ("2027", "blue", "Foundations", "Networking, operating systems and log analysis labs"),
    ("2028", "cyan", "Monitoring", "Alert triage and security monitoring workflows"),
    ("2029", "lavender", "Detection", "Writing, testing and tuning detection rules"),
    ("2030", "amber", "Response", "Incident handling, evidence and playbooks"),
    ("2031", "rose", "Hunting", "Threat hunting and response automation"),
    ("2032", "mint", "Specialization", "Deeper blue team expertise and knowledge sharing"),
]

# ---------------------------------------------------------------- style
INK, MUTED, OCEAN = "#15345A", "#45617F", "#087FBB"
# name: (tint, border, strong)
COLORS = {
    "blue": ("#DCEEFF", "#B5D8F7", "#087FBB"),
    "cyan": ("#D8F5FA", "#A9E2ED", "#0B87A3"),
    "mint": ("#DDF5EB", "#AEE3CD", "#14805D"),
    "lavender": ("#EDE7FF", "#CFC2FA", "#6A4FC4"),
    "amber": ("#FFF0DB", "#F8D5A3", "#AD610A"),
    "rose": ("#FFE8EE", "#F7C3D1", "#B83C63"),
}
ICONS = {
    "shield": '<path d="M12 3l7 3v5c0 4.600-3 8-7 10-4-2-7-5.400-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.500"/><path d="M12 12l6-6"/>',
    "bolt": '<path d="M13 3L5 13h6l-1 8 8-10h-6z"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3M8 15h8"/>',
    "monitor": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M6 11h3l2-3 2 5 2-2h3"/>',
    "search": '<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/>',
    "pin": '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.500"/>',
    "calendar": '<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    "data": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.700 3.100 3 7 3s7-1.300 7-3V6M5 12c0 1.700 3.100 3 7 3s7-1.300 7-3"/>',
    "trend": '<path d="M4 17l5-5 4 4 7-8M15 8h5v5"/>',
    "repo": '<path d="M6 3h13v18H7a2 2 0 0 1-2-2V5a2 2 0 0 1 1-2zM5 18a2 2 0 0 1 2-2h12M9 7h6"/>',
}


# Motion is decorative: every panel is complete without it, and it switches
# off for visitors who prefer reduced motion.
MOTION = """
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes ping{0%{transform:scale(.45);opacity:.9}100%{transform:scale(1);opacity:0}}
@keyframes bob{50%{transform:translateY(-6px)}}
@keyframes drift{50%{transform:translate(-36px,22px)}}
@keyframes twinkle{50%{opacity:.25}}
@keyframes nudge{50%{transform:translateX(3px)}}
@keyframes drop{50%{transform:translateY(3px)}}
@keyframes lit{0%,24%,100%{opacity:0}8%,14%{opacity:1}}
@keyframes wave{to{transform:translateX(-50%)}}
.spin{animation:spin 9s linear infinite}
.ping{animation:ping 4s ease-out infinite;opacity:0}
.bob{animation:bob 5s ease-in-out infinite}
.drift{animation:drift 14s ease-in-out infinite}
.twinkle{animation:twinkle 3.6s ease-in-out infinite}
.nudge{animation:nudge 1.6s ease-in-out infinite}
.drop{animation:drop 1.6s ease-in-out infinite}
.lit{animation:lit 10s ease-in-out infinite;opacity:0}
.wave{animation:wave 16s linear infinite;transform-box:fill-box}
.wave.slow{animation-duration:26s}
.travel{animation:travel 9s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def moving(kind, body, delay=0.0):
    return f'<g class="{kind}" style="animation-delay:{-delay:.1f}s">{body}</g>'


def text(x, y, value, size=14, fill=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')


def wrap(value, width, size):
    """Greedy wrap using a slightly generous average glyph width."""
    limit, lines = width / (size * 0.53), [""]
    for word in value.split():
        joined = f"{lines[-1]} {word}".strip()
        if len(joined) <= limit:
            lines[-1] = joined
        else:
            lines.append(word)
    return lines


def para(x, y, value, width, size=14, fill=MUTED, anchor="start", leading=1.45):
    return "".join(text(x, round(y + i * size * leading, 1), line, size, fill, anchor=anchor)
                   for i, line in enumerate(wrap(value, width, size)))


def rect(x, y, w, h, r=16, fill="#FFFFFF", stroke="#CFE3F6", extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" {extra}/>')


def icon(name, x, y, size, color):
    return (f'<g transform="translate({x} {y}) scale({size / 24:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round">{ICONS[name]}</g>')


def badge(name, color, x, y, size=44, fill=None):
    tint, border, strong = COLORS[color]
    pad = size * 0.23
    return (rect(x, y, size, size, 12, fill or tint, border)
            + icon(name, x + pad, y + pad, size - 2 * pad, strong))


def save(name, w, h, title, body):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, quote=True)}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#DCEEFF"/><stop offset=".55" stop-color="#F0F7FF"/><stop offset="1" stop-color="#E3F4F3"/></linearGradient>
<linearGradient id="ocean" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#21B4D6"/><stop offset="1" stop-color="#087FBB"/></linearGradient>
<radialGradient id="lav"><stop offset="0" stop-color="#D9CEFF"/><stop offset="1" stop-color="#EDE7FF" stop-opacity="0"/></radialGradient>
<radialGradient id="min"><stop offset="0" stop-color="#BDEBD8"/><stop offset="1" stop-color="#DDF5EB" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#15345A" flood-opacity=".09"/></filter>
{"".join(f'<linearGradient id="g-{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".5" stop-color="{t}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for k, (t, b, _) in COLORS.items())}
<linearGradient id="sweep" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#21B4D6" stop-opacity=".5"/><stop offset="1" stop-color="#21B4D6" stop-opacity="0"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#087FBB" fill-opacity=".16"/></pattern>
<style>{MOTION}</style>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="24"/></clipPath>
</defs>
<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
{body}
</g><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="none" stroke="#BEDAF3"/></svg>
'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


SHADOW = 'filter="url(#soft)"'


# ---------------------------------------------------------------- panels
def emblem(cx, cy, s):
    """Shield inside radar rings, with the four focus areas in orbit."""
    out = [f'<g transform="translate({cx} {cy}) scale({s})">']
    for r, op in ((138, .45), (104, .65), (70, .9)):
        out.append(f'<circle r="{r}" fill="#FFFFFF" fill-opacity="{op * .5:.2f}" '
                   f'stroke="#8CC8EA" stroke-opacity="{op}"/>')
    out.append('<path class="spin" d="M0 0L0 -138A138 138 0 0 1 138 0Z" fill="url(#sweep)"/>')
    out += [moving("ping", '<circle r="138" fill="none" stroke="#21B4D6" stroke-width="2"/>', d)
            for d in (0, 2)]
    out.append('<path d="M-138 0H138M0 -138V138" stroke="#8CC8EA" stroke-opacity=".4"/>')
    out.append(f'<path d="M0 -56L46 -38V-4C46 28 26 48 0 60C-26 48 -46 28 -46 -4V-38Z" '
               f'fill="url(#ocean)" stroke="#FFFFFF" stroke-width="5" {SHADOW}/>')
    out.append('<path d="M-19 2L-5 16L21 -13" fill="none" stroke="#FFFFFF" stroke-width="8" '
               'stroke-linecap="round" stroke-linejoin="round"/>')
    for i, (name, color, x, y) in enumerate((("radar", "lavender", 74, -74), ("bolt", "amber", 74, 74),
                              ("flask", "mint", -74, 74), ("monitor", "cyan", -74, -74))):
        out.append(moving("bob", badge(name, color, x - 23, y - 23, 46), i * 1.25))
    return "".join(out) + "</g>"


def hero(m):
    w, h = (400, 480) if m else (880, 340)
    blobs = (f'<g class="drift"><circle cx="{w}" cy="0" r="280" fill="url(#lav)"/></g>'
             f'<g class="drift" style="animation-delay:-7s"><circle cx="{w * .45}" cy="{h}" r="250" fill="url(#min)"/></g>'
             f'<rect width="{w}" height="{h}" fill="url(#dots)"/>')
    # A small network in the empty corners, with nodes that twinkle.
    nodes = ([(18, 300), (60, 268), (28, 226), (352, 262), (384, 300), (372, 222)] if m else
             [(40, 48), (108, 28), (168, 62), (252, 34), (338, 58), (424, 26), (492, 64)])
    links = "M" + "L".join(f"{x} {y}" for x, y in (nodes[:3] if m else nodes))
    if m:
        links += "M" + "L".join(f"{x} {y}" for x, y in nodes[3:])
    blobs += f'<path d="{links}" fill="none" stroke="#21B4D6" stroke-opacity=".4" stroke-width="1.5"/>'
    for i, (x, y) in enumerate(nodes):
        strong = list(COLORS.values())[i % 5][2]
        blobs += moving("twinkle", f'<circle cx="{x}" cy="{y}" r="5" fill="{strong}" stroke="#FFFFFF" stroke-width="2"/>', i * .7)
    if m:
        body = blobs + emblem(200, 165, .95)
        body += text(200, 356, NAME, 32, weight=700, anchor="middle")
        body += text(200, 392, ROLE, 18, "#06699C", 600, "middle")
        body += text(200, 428, TAGLINE, 15, MUTED, anchor="middle")
    else:
        body = blobs + emblem(700, 170, .98)
        body += text(48, 140, NAME, 46, weight=700)
        body += text(48, 182, ROLE, 23, "#06699C", 600)
        body += text(48, 216, TAGLINE, 17, MUTED)
        x = 48
        for name, color, label, bw in (("radar", "lavender", "Detection Engineering", 206),
                                       ("bolt", "amber", "Incident Response", 178)):
            tint, border, strong = COLORS[color]
            body += rect(x, 244, bw, 40, 20, tint, border)
            body += icon(name, x + 14, 254, 20, strong) + text(x + 42, 269, label, 14.5, weight=600)
            x += bw + 12
    return w, h, f"{NAME}, {ROLE}", body


def overview(m):
    w, h = (400, 530) if m else (880, 290)
    cw, ch = (360, 228) if m else (396, 242)
    x0 = 20 if m else 24
    body = rect(x0, x0, cw, ch, 18, "url(#ocean)", "none", SHADOW)
    body += f'<g transform="translate({x0 + cw - 40} {x0 + 40})" fill="none" stroke="#FFFFFF" stroke-width="1.5">'
    body += "".join(moving("ping", '<circle r="38"/>', d) for d in (0, 1.3, 2.6)) + "</g>"
    body += icon("shield", x0 + cw - 52, x0 + 28, 24, "#FFFFFF")
    body += text(x0 + 24, x0 + 48, "Current focus", 22, "#FFFFFF", 700)
    y = x0 + ch - 138
    for name, color, label in (("radar", "lavender", "Detection Engineering"),
                               ("bolt", "amber", "Incident Response")):
        body += rect(x0 + 20, y, cw - 40, 52, 14, "#F8FBFF", "none")
        body += badge(name, color, x0 + 29, y + 8, 36)
        body += text(x0 + 78, y + 32, label, 17, weight=600)
        y += 62
    x, y, rw = (20, 264, 360) if m else (440, 24, 416)
    for name, color, label, value in OVERVIEW:
        body += rect(x, y, rw, 72 if not m else 74, 16, "#FFFFFF", "#CFE3F6", SHADOW)
        body += badge(name, color, x + 14, y + 14)
        body += text(x + 74, y + 31, label, 13.5, MUTED)
        body += text(x + 74, y + 53, value, 17, weight=600)
        y += 85
    return w, h, "Profile overview", body


def domains(m):
    cols, cw, ch, gap, x0 = (1, 360, 112, 12, 20) if m else (3, 267, 176, 15, 24)
    rows = len(DOMAINS) // cols
    w = 400 if m else 880
    h = 2 * x0 + rows * ch + (rows - 1) * gap
    body = ""
    for i, (name, color, title, tag, desc) in enumerate(DOMAINS):
        x, y = x0 + (i % cols) * (cw + gap), x0 + (i // cols) * (ch + gap)
        tint, border, strong = COLORS[color]
        body += rect(x, y, cw, ch, 18, f"url(#g-{color})", border, SHADOW)
        mark = 44 if m else 54
        body += f'<g opacity=".22">{icon(name, x + cw - mark - 8, y + ch - mark - 8, mark, strong)}</g>'
        if m:
            body += moving("bob", badge(name, color, x + 16, y + 20, 46, "#FFFFFF"), i * .8)
            body += text(x + 78, y + 34, title, 17.5, weight=700)
            body += para(x + 78, y + 57, desc, 268, 14)
            body += text(x + 78, y + 98, tag, 12.5, strong, 600)
        else:
            body += moving("bob", badge(name, color, x + 18, y + 20, 46, "#FFFFFF"), i * .8)
            body += text(x + cw - 18, y + 46, tag, 13, strong, 600, "end")
            body += text(x + 18, y + 95, title, 19, weight=700)
            body += para(x + 18, y + 122, desc, cw - 36, 14.5)
    return w, h, "Security domains", body


def skills(m):
    body = ""
    if m:
        w, x, y = 400, 20, 20
        for i, (name, color, title, items) in enumerate(SKILLS):
            tint, border, strong = COLORS[color]
            body += rect(x, y, 360, 104, 18, "#FFFFFF", border, SHADOW)
            body += moving("lit", rect(x, y, 360, 104, 18, "none", strong, 'stroke-width="3"'), 10 - i * 2)
            body += badge(name, color, x + 14, y + 12, 40)
            body += text(x + 68, y + 39, title, 18, weight=700)
            cx = x + 12
            for item in items:
                body += rect(cx, y + 62, 108, 30, 10, tint, "none")
                body += text(cx + 54, y + 82, item, 12.5, INK, 600, "middle")
                cx += 114
            if i < len(SKILLS) - 1:
                body += f'<path class="drop" d="M194 {y + 108}l6 6 6-6" fill="none" stroke="{OCEAN}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
            y += 120
        return w, y + 4, "Technical skills by workflow stage", body
    w, h, cw, gap, arrows = 880, 290, 152, 18, ""
    for i, (name, color, title, items) in enumerate(SKILLS):
        x = 24 + i * (cw + gap)
        tint, border, strong = COLORS[color]
        body += rect(x, 24, cw, 242, 18, "#FFFFFF", border, SHADOW)
        body += f'<path d="M{x + .5} 112V42a17.500 17.500 0 0 1 17.500-17.500H{x + cw - 18}a17.500 17.500 0 0 1 17.500 17.500V112Z" fill="url(#g-{color})"/>'
        body += moving("lit", rect(x, 24, cw, 242, 18, "none", strong, 'stroke-width="3"'), 10 - i * 2)
        body += badge(name, color, x + cw / 2 - 20, 36, 40, "#FFFFFF")
        body += text(x + cw / 2, 101, title, 17, weight=700, anchor="middle")
        for j, item in enumerate(items):
            body += rect(x + 12, 126 + j * 44, cw - 24, 34, 10, tint, "none")
            body += text(x + cw / 2, 148 + j * 44, item, 14, INK, 600, "middle")
        if i < len(SKILLS) - 1:
            ax = x + cw + gap / 2
            arrows += f'<circle cx="{ax}" cy="68" r="12" fill="#FFFFFF" stroke="#B5D8F7"/>'
            arrows += f'<path class="nudge" d="M{ax - 2.5} 63l5 5-5 5" fill="none" stroke="{OCEAN}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    return w, h, "Technical skills by workflow stage", body + arrows


def roadmap(m):
    stops = "".join(f'<stop offset="{i / 5:.1f}" stop-color="{COLORS[r[1]][2]}"/>'
                    for i, r in enumerate(ROADMAP))
    if m:
        w, h = 400, 20 + 6 * 96 + 8
        body = f'<defs><linearGradient id="line" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient></defs>'
        body += f'<rect x="48" y="58" width="4" height="{5 * 96}" fill="url(#line)"/>'
        body += '<style>@keyframes travel{to{transform:translateY(480px)}}</style>'
        body += '<g class="travel"><circle cx="50" cy="58" r="8" fill="#FFFFFF" stroke="#21B4D6" stroke-width="4"/></g>'
        body += f'<g transform="translate(50 60)">{moving("ping", '<circle r="44" fill="#21B4D6" fill-opacity=".45"/>')}</g>'
        for i, (year, color, title, desc) in enumerate(ROADMAP):
            y, (tint, border, strong) = 20 + i * 96, COLORS[color]
            body += rect(92, y, 288, 84, 16, "#FFFFFF", border, SHADOW)
            body += rect(20, y + 24, 60, 32, 16, strong, "#FFFFFF", 'stroke-width="3"')
            body += text(50, y + 45, year, 15, "#FFFFFF", 700, "middle")
            body += text(108, y + 28, title, 17, weight=700)
            body += para(108, y + 50, desc, 258, 13.5)
        return w, h, "Career roadmap 2027 to 2032", body
    w, h, cw, gap = 880, 250, 128, 12.8
    body = f'<defs><linearGradient id="line" gradientUnits="userSpaceOnUse" x1="88" y1="0" x2="792" y2="0">{stops}</linearGradient></defs>'
    body += '<rect x="88" y="46" width="704" height="4" fill="url(#line)"/>'
    body += '<style>@keyframes travel{to{transform:translateX(704px)}}</style>'
    body += '<g class="travel"><circle cx="88" cy="48" r="8" fill="#FFFFFF" stroke="#21B4D6" stroke-width="4"/></g>'
    body += f'<g transform="translate(88 48)">{moving("ping", '<circle r="58" fill="#21B4D6" fill-opacity=".45"/>')}</g>'
    for i, (year, color, title, desc) in enumerate(ROADMAP):
        x, (tint, border, strong) = round(24 + i * (cw + gap), 1), COLORS[color]
        mid = x + cw / 2
        body += rect(mid - 36, 29, 72, 38, 19, strong, "#FFFFFF", 'stroke-width="3"')
        body += text(mid, 54, year, 17, "#FFFFFF", 700, "middle")
        body += f'<path d="M{mid} 67V90" stroke="{strong}" stroke-width="2"/>'
        body += rect(x, 90, cw, 136, 16, f"url(#g-{color})", border, SHADOW)
        body += text(x + 13, 119, title, 15.5, weight=700)
        body += para(x + 13, 144, desc, cw - 20, 13.5)
    return w, h, "Career roadmap 2027 to 2032", body


def projects(m):
    w, h = (400, 312) if m else (880, 178)
    x0, cw, ch = (20, 360, 130) if m else (24, 408, 130)
    body = rect(x0, x0, cw, ch, 18, "#FFFFFF", "#B5D8F7", SHADOW)
    body += badge("repo", "blue", x0 + 20, x0 + 20, 48)
    body += text(x0 + 84, x0 + 42, "hoangnhanx", 20, weight=700)
    body += text(x0 + 84, x0 + 64, "Public repository", 13.5, MUTED)
    body += text(x0 + 20, x0 + 102, "Personal GitHub Profile", 15.5)
    x, y, cw2 = (20, 162, 360) if m else (448, 24, 408)
    body += rect(x, y, cw2, ch, 18, COLORS["mint"][0], "#7FCBAE", 'stroke-dasharray="6 6"')
    body += badge("flask", "mint", x + 20, y + 20, 48, "#FFFFFF")
    body += text(x + 84, y + 50, "Security labs", 20, weight=700)
    body += text(x + 20, y + 102, "No lab repositories published yet.", 15.5)
    return w, h, "Featured projects", body


def footer(m):
    w, h = (400, 170) if m else (880, 150)
    def wave(top, amp, color, opacity, cls):
        q = w / 4
        d = f"M0 {top}" + "".join(
            f"q{q / 2} {-amp} {q} 0t{q} 0" for _ in range(4)) + f"V{h}H0Z"
        return f'<path class="{cls}" d="{d}" fill="{color}" fill-opacity="{opacity}"/>'

    body = (f'<circle cx="0" cy="{h}" r="220" fill="url(#min)"/><circle cx="{w}" cy="0" r="220" fill="url(#lav)"/>'
            + wave(h - 32, 22, "#6A4FC4", .14, "wave slow") + wave(h - 24, 18, "#21B4D6", .28, "wave")
            + wave(h - 14, 12, "#087FBB", .32, "wave slow"))
    body += icon("shield", w / 2 - 15, 16, 30, OCEAN)
    body += text(w / 2, 74, "Detect. Respond. Keep learning.", 21 if m else 24, weight=700, anchor="middle")
    body += text(w / 2, 98, NAME, 15, MUTED, anchor="middle")
    return w, h, "Detect. Respond. Keep learning.", body


HEADINGS = {"overview": ("pin", "blue"), "domains": ("shield", "lavender"), "skills": ("data", "cyan"),
            "roadmap": ("calendar", "amber"), "projects": ("repo", "mint"), "stats": ("trend", "rose")}


def heading_icon(name, color):
    _, _, strong = COLORS[color]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">'
            f'<rect width="36" height="36" rx="10" fill="{strong}"/>{icon(name, 7, 7, 22, "#FFFFFF")}</svg>\n')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for make in (hero, overview, domains, skills, roadmap, projects, footer):
        save(make.__name__, *make(False))
        save(f"{make.__name__}-mobile", *make(True))
    for key, (name, color) in HEADINGS.items():
        (OUT / f"icon-{key}.svg").write_text(heading_icon(name, color), encoding="utf-8", newline="\n")
    print(f"Wrote {len(list(OUT.glob('*.svg')))} images to {OUT}")
