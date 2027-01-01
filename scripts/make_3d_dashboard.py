import json
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "dashboard-3d.gif"
CFG = json.loads((ROOT / "profile.config.json").read_text(encoding="utf-8"))
SECTIONS = {s["id"]: s for s in CFG["sections"]}
W, H, FRAMES = 1200, 1580, 18
RNG = Random(19)

BG = (5, 10, 24)
NAVY = (8, 18, 38)
CARD = (13, 29, 55)
CARD2 = (17, 40, 72)
BLUE = (37, 99, 235)
ELECTRIC = (56, 189, 248)
CYAN = (34, 211, 238)
LIGHT = (125, 211, 252)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)
GREEN = (34, 197, 94)


def font(size, bold=False, mono=False):
    paths = []
    if mono:
        paths += [r"C:\Windows\Fonts\consola.ttf"]
    paths += [r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


TITLE, H2, H3 = font(42, True), font(23, True), font(17, True)
BODY, SMALL, MONO = font(16), font(12), font(13, mono=True)


def overlay_gradient(im, box, top, bottom):
    x1, y1, x2, y2 = box
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    px = layer.load()
    height = max(1, y2-y1)
    for y in range(y1, y2):
        k = (y-y1) / height
        color = tuple(int(top[i] + (bottom[i]-top[i])*k) for i in range(3))
        for x in range(x1, x2):
            px[x, y] = (*color, 245)
    im.alpha_composite(layer)


def glow(im, x, y, color, radius=5, alpha=150):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r in range(radius*8, radius, -4):
        a = max(1, int(alpha * (1-r/(radius*8))))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(*color, a))
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius*2)))
    ImageDraw.Draw(im).ellipse((x-radius, y-radius, x+radius, y+radius), fill=(*color, 255))


def panel(im, box, title, subtitle=""):
    x1, y1, x2, y2 = box
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x1+5, y1+8, x2+5, y2+8), radius=18, fill=(0, 0, 0, 170))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, radius=18, fill=(*CARD, 245), outline=(*BLUE, 220), width=2)
    d.line((x1+20, y1+58, x2-20, y1+58), fill=(26, 67, 112, 230), width=1)
    d.rounded_rectangle((x1+20, y1+20, x1+25, y1+47), radius=2, fill=(*ELECTRIC, 255))
    d.text((x1+38, y1+18), title, fill=TEXT, font=H2)
    if subtitle:
        d.text((x2-24, y1+25), subtitle, fill=MUTED, font=SMALL, anchor="ra")


def background(t):
    im = Image.new("RGBA", (W, H), (*BG, 255))
    overlay_gradient(im, (0, 0, W, H), (5, 10, 24), (5, 22, 45))
    d = ImageDraw.Draw(im)
    for x in range(20, W, 48):
        d.line((x, 0, x, H), fill=(20, 54, 91, 60), width=1)
    for y in range(0, H, 48):
        d.line((0, y, W, y), fill=(20, 54, 91, 60), width=1)
    for i in range(75):
        x = (RNG.random()*W + t*(10+i%7)) % W
        y = (RNG.random()*H + sin(t*2*pi+i)*7) % H
        d.ellipse((x, y, x+2, y+2), fill=(56, 189, 248, 50+(i%4)*22))
    return im


def hero(im, t):
    d = ImageDraw.Draw(im)
    panel(im, (24, 24, 1176, 430), "CYBERSECURITY COMMAND CENTER", "LIVE PROFILE")
    identity = CFG["identity"]
    d.text((62, 102), identity["name"], fill=TEXT, font=TITLE)
    d.text((65, 165), f'{identity["role"]}  |  {identity["specialization"]}', fill=ELECTRIC, font=H3)
    d.text((65, 203), identity["motto"].title(), fill=(203, 213, 225), font=BODY)
    signals = SECTIONS["heroSignals"]["items"]
    for i, text in enumerate(signals[:3]):
        y = 260+i*32
        d.ellipse((66, y+5, 74, y+13), fill=CYAN if i == int(t*3)%3 else (37, 99, 235))
        d.text((88, y), text, fill=TEXT if i == int(t*3)%3 else MUTED, font=BODY)
    # Network with moving packets.
    nodes = [(480, 105), (590, 205), (700, 125), (815, 220), (922, 135)]
    for a, b in zip(nodes, nodes[1:]):
        d.line((*a, *b), fill=(27, 91, 145), width=2)
    for i, (x, y) in enumerate(nodes):
        glow(im, x, y, CYAN, 4 + int(2*sin(t*2*pi+i)), 80)
    p = (t*1.4) % 1
    seg = min(int(p*4), 3)
    q = p*4-seg
    x = int(nodes[seg][0] + (nodes[seg+1][0]-nodes[seg][0])*q)
    y = int(nodes[seg][1] + (nodes[seg+1][1]-nodes[seg][1])*q)
    glow(im, x, y, (125, 211, 252), 5, 180)
    # 3D shield with luminous edge, facets, orbit and scan line.
    cx, cy = 1035, 225
    d.ellipse((895, 75, 1175, 375), outline=(24, 91, 148, 200), width=2)
    d.arc((885, 65, 1185, 385), int(t*360), int(t*360)+115, fill=CYAN, width=4)
    outer = [(cx, 82), (cx+107, 132), (cx+84, 292), (cx, 370), (cx-84, 292), (cx-107, 132)]
    inner = [(cx, 105), (cx+78, 145), (cx+61, 276), (cx, 338), (cx-61, 276), (cx-78, 145)]
    d.polygon(outer, fill=(12, 42, 101), outline=ELECTRIC)
    d.polygon(inner, fill=(26, 76, 176), outline=(37, 99, 235))
    d.line((cx, 105, cx, 338), fill=(125, 211, 252), width=1)
    d.line((cx-77, 145, cx+77, 145), fill=(56, 189, 248), width=2)
    d.line((cx-61, 276, cx, 338, cx+61, 276), fill=(56, 189, 248), width=2)
    d.arc((cx-25, cy-53, cx+25, cy+10), 180, 360, fill=CYAN, width=10)
    d.rounded_rectangle((cx-34, cy-8, cx+34, cy+60), radius=10, fill=CYAN, outline=LIGHT, width=2)
    d.ellipse((cx-5, cy+16, cx+5, cy+34), fill=BG)
    d.rectangle((cx-2, cy+27, cx+2, cy+40), fill=BG)
    scan = 118 + int((sin(t*2*pi)+1)*125)
    d.line((920, scan, 1150, scan), fill=LIGHT, width=2)
    d.text((65, 381), "SYSTEM STATUS: ACTIVE    MONITORING: ENABLED    THREAT DETECTION: READY", fill=GREEN, font=MONO)


def overview(im, t):
    d = ImageDraw.Draw(im)
    data = SECTIONS["overview"]
    panel(im, (24, 458, 1176, 685), data["title"], "PROFILE SNAPSHOT")
    for i, item in enumerate(data["items"][:4]):
        x = 50 + i*282
        d.rounded_rectangle((x, 530, x+255, 655), radius=14, fill=(*CARD2, 230), outline=(27, 82, 132, 230), width=1)
        color = GREEN if i == 3 else CYAN
        d.ellipse((x+18, 550, x+27, 559), fill=color)
        d.text((x+40, 547), item["label"], fill=MUTED, font=SMALL)
        d.text((x+18, 585), item["value"], fill=TEXT, font=H3)
        d.text((x+18, 625), item.get("status", "ONLINE"), fill=color, font=SMALL)


def domains(im, t):
    d = ImageDraw.Draw(im)
    data = SECTIONS["domains"]
    panel(im, (24, 713, 1176, 1005), data["title"], "LIVE SIGNALS")
    for i, label in enumerate(data["items"][:5]):
        x = 50+i*220
        d.rounded_rectangle((x, 790, x+195, 955), radius=14, fill=(*CARD2, 230), outline=(27, 82, 132, 230), width=1)
        d.ellipse((x+20, 815, x+40, 835), outline=CYAN, width=2)
        d.text((x+20, 862), label, fill=TEXT, font=H3)
        d.text((x+20, 900), "MONITORING", fill=MUTED, font=SMALL)
        d.line((x+20, 930, x+172, 930), fill=(24, 82, 132), width=3)
        scan = x+20+int(((t+i*.16)%1)*145)
        d.ellipse((scan, 925, scan+10, 935), fill=CYAN)


def lower(im, t):
    d = ImageDraw.Draw(im)
    arsenal = SECTIONS["arsenal"]
    projects = SECTIONS["projects"]
    panel(im, (24, 1033, 590, 1390), arsenal["title"], "BUILDING")
    for i, item in enumerate(arsenal["items"][:6]):
        y = 1100+i*40
        d.text((52, y), item["label"], fill=TEXT, font=BODY)
        d.rounded_rectangle((285, y+5, 550, y+19), radius=7, fill=(9, 22, 42), outline=(27, 82, 132))
        width = int(250*item.get("level", 60)/100)
        d.rounded_rectangle((285, y+5, 285+width, y+19), radius=7, fill=CYAN if i<3 else BLUE)
    panel(im, (610, 1033, 1176, 1390), "SECURITY TELEMETRY", "ILLUSTRATIVE")
    chart = [(645, 1295), (680, 1275), (715, 1288), (750, 1210), (785, 1235), (820, 1160), (855, 1185), (890, 1130), (925, 1150), (960, 1095), (995, 1115), (1030, 1075), (1065, 1090), (1110, 1058)]
    d.line(chart, fill=ELECTRIC, width=3)
    for i, (x, y) in enumerate(chart):
        yy = y+int(sin(t*2*pi+i)*5)
        glow(im, x, yy, CYAN, 4, 90)
    d.text((645, 1340), "NETWORK ACTIVITY", fill=TEXT, font=H3)
    d.text((645, 1368), "PACKETS 1.8K    EVENTS 42    SIGNAL STABLE", fill=GREEN, font=SMALL)
    panel(im, (24, 1418, 1176, 1555), projects["title"], "ROADMAP")
    for i, value in enumerate(projects["items"][:3]):
        d.text((52, 1475+i*24), ">  " + value, fill=TEXT, font=BODY)
    for i, value in enumerate(projects.get("journey", [])[:3]):
        d.text((670, 1475+i*24), value, fill=CYAN, font=SMALL)
    d.text((52, 1534), CFG["identity"]["github"], fill=ELECTRIC, font=MONO)


def make(i):
    t = i/FRAMES
    im = background(t)
    hero(im, t)
    overview(im, t)
    domains(im, t)
    lower(im, t)
    scan_y = int((t*H) % H)
    ImageDraw.Draw(im).line((24, scan_y, 1176, scan_y), fill=(56, 189, 248, 70), width=2)
    return im.convert("RGB")


frames = [make(i) for i in range(FRAMES)]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
print(OUT)
