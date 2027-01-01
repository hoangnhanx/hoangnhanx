import json
from math import sin, pi
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "dashboard-v2.gif"
CONFIG = json.loads((ROOT / "profile.config.json").read_text(encoding="utf-8"))
SECTIONS = {section["id"]: section for section in CONFIG["sections"]}


def section(name):
    return SECTIONS.get(name, {"items": []})
S = 3
W, H = 600, 885
FRAMES = 20
RNG = Random(7)

BG = (5, 10, 22)
PANEL = (9, 22, 43)
PANEL2 = (12, 31, 57)
BLUE = (38, 99, 235)
CYAN = (34, 211, 238)
LIGHT = (125, 211, 252)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)
GREEN = (34, 197, 94)


def font(size):
    for path in [r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf"]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def ui_font(size, bold=False):
    paths = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return font(size)


# Crisp UI typography with pixel accents reserved for symbols and telemetry.
F8, F9 = font(8), ui_font(9)
F12, F18, F23 = ui_font(12, True), ui_font(18, True), ui_font(23, True)


def box(d, xy, fill=PANEL, outline=BLUE):
    d.rectangle(xy, fill=fill, outline=outline, width=1)


def txt(d, xy, value, fill=TEXT, ft=F9):
    d.text(xy, value, fill=fill, font=ft)


def pixel_shield(d, t, cx=520, cy=130):
    """Layered pixel shield: chassis, inner armor, circuit traces, scan beam, lock."""
    # Orbit rings and rotating corner markers.
    d.arc((cx-64, cy-86, cx+64, cy+74), 195, 330, fill=(24, 82, 132), width=1)
    d.arc((cx-70, cy-92, cx+70, cy+80), int(t*360), int(t*360)+62, fill=LIGHT, width=2)
    marker = int(t * 360) % 360
    if marker < 90:
        d.rectangle((cx+56, cy-72, cx+61, cy-67), fill=CYAN)
    # Outer chassis with stepped corners.
    outer = [(cx, cy-88), (cx+24, cy-80), (cx+48, cy-69), (cx+48, cy-42),
             (cx+40, cy+37), (cx+24, cy+69), (cx, cy+91), (cx-24, cy+69),
             (cx-40, cy+37), (cx-48, cy-42), (cx-48, cy-69), (cx-24, cy-80)]
    d.polygon(outer, fill=(12, 39, 91), outline=LIGHT)
    # Armor facets.
    inner = [(cx, cy-75), (cx+34, cy-61), (cx+34, cy-38), (cx+29, cy+31),
             (cx+15, cy+57), (cx, cy+73), (cx-15, cy+57), (cx-29, cy+31),
             (cx-34, cy-38), (cx-34, cy-61)]
    d.polygon(inner, fill=(24, 75, 174), outline=(37, 99, 235))
    d.line((cx, cy-74, cx, cy+72), fill=(56, 189, 248), width=1)
    d.line((cx-33, cy-43, cx+33, cy-43), fill=(56, 189, 248), width=1)
    d.line((cx-29, cy+30, cx, cy+72, cx+29, cy+30), fill=(56, 189, 248), width=1)
    # Circuit traces on the armor.
    for side in (-1, 1):
        d.line((cx+side*35, cy-18, cx+side*54, cy-18, cx+side*54, cy+2), fill=(34, 211, 238), width=1)
        d.rectangle((cx+side*57-2, cy, cx+side*57+2, cy+4), fill=CYAN)
    d.line((cx-20, cy+57, cx-20, cy+68, cx-31, cy+68), fill=(34, 211, 238), width=1)
    d.rectangle((cx-34, cy+66, cx-30, cy+70), fill=CYAN)
    # Lock: shackle, body, keyhole and glow pixels.
    d.arc((cx-17, cy-31, cx+17, cy+8), 180, 360, fill=CYAN, width=3)
    d.rectangle((cx-22, cy-4, cx+22, cy+35), fill=CYAN, outline=LIGHT)
    d.rectangle((cx-17, cy+1, cx+17, cy+30), fill=(34, 211, 238))
    d.rectangle((cx-2, cy+10, cx+2, cy+23), fill=BG)
    d.rectangle((cx-5, cy+9, cx+5, cy+14), fill=BG)
    # Animated scan beam and lock pulse.
    beam = cy - 62 + int((sin(t * 2 * pi) + 1) * 62)
    d.line((cx-47, beam, cx+47, beam), fill=LIGHT, width=1)
    d.line((cx-42, beam+2, cx+42, beam+2), fill=(34, 211, 238), width=1)
    if int(t * 8) % 2 == 0:
        d.rectangle((cx-55, cy-2, cx-51, cy+2), fill=CYAN)
        d.rectangle((cx+51, cy-2, cx+55, cy+2), fill=CYAN)


def panel(d, y, h, title, right=""):
    box(d, (10, y, 590, y+h))
    d.rectangle((10, y, 590, y+22), fill=(13, 36, 69), outline=BLUE)
    txt(d, (20, y+6), "◆", CYAN, F9)
    txt(d, (35, y+5), title, TEXT, F12)
    txt(d, (580-len(right)*7, y+7), right, MUTED, F8)


def grid(im):
    d = ImageDraw.Draw(im)
    for x in range(0, W, 16):
        d.line((x, 0, x, H), fill=(10, 29, 50), width=1)
    for y in range(0, H, 16):
        d.line((0, y, W, y), fill=(10, 29, 50), width=1)
    for i in range(50):
        x = RNG.randrange(12, W-12)
        y = RNG.randrange(12, H-12)
        d.rectangle((x, y, x+1, y+1), fill=(24, 83, 128))


def hero(im, t):
    d = ImageDraw.Draw(im)
    panel(d, 10, 220, "CYBERSECURITY COMMAND CENTER", "LIVE")
    identity = CONFIG["identity"]
    txt(d, (28, 55), identity["name"], TEXT, F23)
    txt(d, (30, 87), f'{identity["role"]} // {identity["specialization"]}', CYAN, F12)
    txt(d, (30, 113), identity["motto"], MUTED, F8)
    for i, line in enumerate(section("heroSignals")["items"][:3]):
        txt(d, (30, 145 + i*18), f"> {line}", LIGHT if i == int(t*3)%3 else MUTED, F9)
    # Pixel network and moving packet.
    nodes = [(230, 66), (280, 108), (335, 64), (395, 115), (452, 74)]
    for a, b in zip(nodes, nodes[1:]):
        d.line((*a, *b), fill=(25, 89, 145), width=2)
    for i, (x, y) in enumerate(nodes):
        pulse = 2 + int((sin(t*2*pi+i)+1)/2)
        d.rectangle((x-pulse, y-pulse, x+pulse, y+pulse), fill=CYAN)
    p = (t * (len(nodes)-1)) % (len(nodes)-1)
    j = int(p)
    q = p-j
    x = int(nodes[j][0] + (nodes[j+1][0]-nodes[j][0])*q)
    y = int(nodes[j][1] + (nodes[j+1][1]-nodes[j][1])*q)
    d.rectangle((x-3, y-3, x+3, y+3), fill=LIGHT)
    pixel_shield(d, t)
    txt(d, (30, 198), "[SYSTEM: ACTIVE] [MONITORING: ENABLED] [THREAT DETECTION: READY]", GREEN, F8)


def overview(im, t):
    d = ImageDraw.Draw(im)
    overview = section("overview")
    panel(d, 242, 130, overview.get("title", "SECURITY OVERVIEW"), "SYNCED")
    items = overview.get("items", [])[:4]
    for i, item in enumerate(items):
        a, b = item.get("label", "STATUS"), item.get("value", "ONLINE")
        x = 20 + i*143
        box(d, (x, 278, x+130, 355), PANEL2, (24, 82, 132))
        txt(d, (x+9, 289), "● " + a, GREEN if i == 3 else CYAN, F8)
        txt(d, (x+9, 315), b, TEXT, F9)
        txt(d, (x+9, 338), item.get("status", "ONLINE"), GREEN, F8)


def domains(im, t):
    d = ImageDraw.Draw(im)
    domains = section("domains")
    panel(d, 372, 172, domains.get("title", "SECURITY DOMAINS"), "LIVE SIGNALS")
    labels = domains.get("items", [])[:5]
    for i, label in enumerate(labels):
        x = 20 + i*113
        box(d, (x, 410, x+101, 525), PANEL2, (24, 82, 132))
        txt(d, (x+8, 423), "■", CYAN, F12)
        txt(d, (x+8, 453), label, TEXT, F9)
        txt(d, (x+8, 480), "MONITOR", MUTED, F8)
        d.line((x+8, 505, x+93, 505), fill=(24, 82, 132), width=2)
        scan = x+8 + int(((t+i*.16)%1)*80)
        d.rectangle((scan, 502, scan+5, 508), fill=CYAN)


def lower(im, t):
    d = ImageDraw.Draw(im)
    arsenal = section("arsenal")
    panel(d, 544, 205, arsenal.get("title", "TECHNICAL ARSENAL"), "BUILDING")
    tools = arsenal.get("items", [])[:6]
    for i, value in enumerate(tools):
        y = 578 + i*25
        label, level = value["label"], value.get("level", 60)
        txt(d, (28, y), "◆", CYAN, F8)
        txt(d, (46, y), label, TEXT, F9)
        d.line((220, y+6, 330, y+6), fill=(20, 59, 99), width=1)
        d.rectangle((220, y+3, 220 + level, y+8), fill=(34, 211, 238) if i < 3 else (37, 99, 235))
    # Pixel activity chart and terminal telemetry.
    d.rectangle((350, 574, 575, 725), fill=(7, 17, 34), outline=(24, 82, 132))
    txt(d, (363, 584), "SOC ACTIVITY // 60 MIN", CYAN, F8)
    chart = [(360, 696), (378, 681), (396, 690), (414, 650), (432, 665), (450, 620), (468, 638), (486, 596), (504, 616), (522, 578), (540, 602), (558, 570)]
    d.line(chart, fill=(34, 211, 238), width=2)
    for i, (x, y) in enumerate(chart):
        yy = y + int(sin(t*2*pi + i)*5)
        d.rectangle((x-2, yy-2, x+2, yy+2), fill=LIGHT)
    d.line((360, 704, 558, 704), fill=(24, 82, 132), width=1)
    txt(d, (363, 712), "PACKETS  1.8K   EVENTS  42", MUTED, F8)
    txt(d, (363, 728), "SIGNAL  STABLE", GREEN, F8)
    projects = section("projects")
    panel(d, 759, 116, projects.get("title", "PROJECTS // JOURNEY // CONTACT"), "ROADMAP")
    for i, value in enumerate(projects.get("items", [])[:3]):
        txt(d, (28, 794 + i*22), "> " + value, TEXT, F9)
    for i, value in enumerate(projects.get("journey", [])[:3]):
        txt(d, (370, 794 + i*22), value, CYAN, F8)
    d.rectangle((370, 850, 563, 864), fill=(12, 31, 57), outline=(24, 82, 132))
    txt(d, (378, 853), "STATUS: LEARNING IN PUBLIC", GREEN, F8)
    cursor = "█" if int(t*10)%2 == 0 else " "
    txt(d, (28, 861), f'{CONFIG["identity"]["github"]}  {cursor}', LIGHT, F8)


def make(i):
    t = i / FRAMES
    im = Image.new("RGB", (W, H), BG)
    grid(im)
    hero(im, t)
    overview(im, t)
    domains(im, t)
    lower(im, t)
    # Pixel scanline across the entire dashboard.
    d = ImageDraw.Draw(im)
    y = int((t * H) % H)
    d.line((10, y, 590, y), fill=(56, 189, 248), width=1)
    # Keep pixel geometry crisp while smoothing only the typography edges.
    # Render at 3x so GitHub's downscale keeps the text crisp. Keep the source
    # clean and unblurred so pixel geometry and telemetry edges stay sharp.
    return im.resize((W*S, H*S), Image.Resampling.NEAREST)


frames = [make(i) for i in range(FRAMES)]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=100, loop=0, optimize=True)
print(OUT)
