#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One square picture, drawn entirely with Pillow at 3x and downsampled:
a fat orange cat sits on a coffee-soaked newspaper, one spotless paw
raised like an oath, eyes sliding toward the viewer, while the tipped
mug, the glossy spill and a trail of coffee paw prints tell the truth.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3                      # supersample factor
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (126, 169, 160))
d = ImageDraw.Draw(img, "RGBA")


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ell(cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
              fill=fill, outline=outline, width=int(width * S))


def poly(pts, fill, outline=None, width=1):
    d.polygon([P(x, y) for x, y in pts], fill=fill,
              outline=outline, width=int(width * S))


def line(pts, fill, width=4):
    """Thick polyline with round joints and caps."""
    w = max(1, int(width * S))
    d.line([P(x, y) for x, y in pts], fill=fill, width=w, joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]):
        ell(x, y, r, r, fill)


def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def blob(cx, cy, rx, ry, wobble, seed, fill, outline=None, width=1):
    """Organic closed blob (spills, puddles) from a wobbled ellipse."""
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        k = 1 + wobble * math.sin(3 * a + seed) + wobble * 0.6 * math.sin(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    poly(pts, fill, outline, width)
    return pts


def rot_ell(cx, cy, rx, ry, angle, fill, outline=None, width=1):
    """Rotated ellipse via a small overlay layer."""
    pad = int(max(rx, ry) + width + 4)
    layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(pad - rx, pad - ry, pad + rx, pad + ry),
               fill=fill, outline=outline, width=int(width * S))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int((cx - pad) * S), int((cy - pad) * S)), layer)


def font(size, bold=True):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
             "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for name in names:
            try:
                return ImageFont.truetype(base + name, int(size * S))
            except OSError:
                pass
    try:
        return ImageFont.load_default(size=int(size * S))
    except TypeError:
        return ImageFont.load_default()


INK = (74, 44, 28)          # warm dark-brown outline
ORANGE = (240, 148, 60)
ORANGE_D = (214, 112, 38)
CREAM = (255, 238, 214)
COFFEE = (94, 52, 26)
COFFEE_L = (140, 86, 44)

# ---------------------------------------------------------------- room
# Teal wall with a soft vertical falloff and a warm pool of light.
for y in range(H):
    t = y / H
    col = (int(146 - 34 * t), int(184 - 40 * t), int(172 - 34 * t))
    d.line([(0, y * S), (W * S, y * S)], fill=col)
glow = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([60, -130, 450, 310], fill=(255, 236, 190, 70))
glow = glow.filter(ImageFilter.GaussianBlur(45)).resize((W * S, H * S),
                                                        Image.BICUBIC)
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
          (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# Framed picture on the wall: a tiny fish, pointedly undisturbed.
poly([(96, 92), (300, 92), (300, 268), (96, 268)], (250, 244, 226), INK, 7)
poly([(96, 92), (300, 92), (300, 268), (96, 268)], None, (146, 96, 52), 14)
ell(188, 182, 58, 30, (232, 122, 66), INK, 4)
poly([(238, 182), (278, 152), (278, 212)], (232, 122, 66), INK, 4)
ell(162, 174, 6, 6, INK)
line(bez((140, 196), (160, 206), (182, 206), (200, 196)), INK, 4)
for bx, by, br in ((128, 128, 7), (152, 112, 5), (118, 152, 4)):
    ell(bx, by, br, br, None, (120, 170, 180), 3)

# Hanging plant, top right, for kitchen warmth (kept clear of the cat).
line([(892, 0), (892, 66)], INK, 5)
poly([(838, 66), (946, 66), (928, 150), (856, 150)], (196, 96, 62), INK, 5)
line([(842, 96), (942, 96)], (160, 70, 44), 6)
for ang, ln in ((-70, 92), (-40, 118), (-12, 128), (16, 120), (44, 104), (70, 84)):
    ex = 892 + ln * math.sin(math.radians(ang))
    ey = 74 - ln * math.cos(math.radians(ang)) * 0.55
    line(bez((892, 74), (892 + (ex - 892) * 0.3, 40), (ex, ey + 26), (ex, ey)),
         (74, 140, 84), 9)
    rot_ell(ex, ey, 26, 13, -ang, (92, 162, 96), (58, 116, 66), 3)

# Wooden table: front face, top surface, plank seams and grain.
poly([(0, 700), (1024, 700), (1024, 1024), (0, 1024)], (168, 112, 64))
poly([(0, 664), (1024, 664), (1024, 716), (0, 716)], (196, 138, 84))
line([(0, 664), (1024, 664)], (120, 76, 40), 5)
for yy in (768, 852, 940):
    line([(0, yy), (1024, yy + 6)], (146, 94, 52), 4)
for gx, gy, gl in ((70, 800, 190), (640, 806, 240), (180, 902, 260),
                   (760, 916, 180), (60, 976, 300), (560, 982, 320)):
    line(bez((gx, gy), (gx + gl * 0.3, gy - 5), (gx + gl * 0.7, gy + 5),
             (gx + gl, gy)), (150, 98, 54, 160), 3)
# Soft shadow pool where the action sits.
shadow = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse([60, 400, 470, 496], fill=(60, 32, 14, 92))
shadow = shadow.filter(ImageFilter.GaussianBlur(13)).resize((W * S, H * S),
                                                            Image.BICUBIC)
img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"),
          (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------- newspaper
# A broadsheet spread under the cat, already soaked through with coffee.
paper = [(36, 796), (540, 724), (972, 796), (896, 994), (104, 1006)]
poly(paper, (246, 240, 224), (150, 128, 96), 4)
poly([(36, 796), (540, 724), (972, 796), (540, 826)], (252, 247, 233))
line([(540, 724), (540, 826), (516, 1000)], (196, 178, 146), 4)
# Coffee soak bleeding through the page, out to both exposed wings.
blob(760, 892, 190, 56, 0.16, 1.7, (196, 140, 84, 150))
blob(742, 888, 132, 40, 0.18, 4.1, (168, 108, 58, 165))
blob(150, 918, 104, 44, 0.15, 2.9, (206, 154, 96, 130))
blob(120, 852, 76, 34, 0.16, 0.9, (214, 166, 106, 110))
# Masthead stacked on the exposed left wing + columns of print.
d.text(P(58, 806), "THE", font=font(24), fill=(70, 58, 44))
d.text(P(50, 840), "MORNING", font=font(20), fill=(70, 58, 44))
d.text(P(58, 870), "POST", font=font(24), fill=(70, 58, 44))
line([(56, 908), (176, 902)], (120, 104, 80), 4)
for col_x, col_y, rows in ((62, 926, 3), (352, 848, 5), (604, 806, 4)):
    for r in range(rows):
        yy = col_y + r * 22
        wdt = 128 - (r % 3) * 18
        line([(col_x, yy), (col_x + wdt, yy - 3)], (150, 138, 114), 5)
# A little printed photo box: the mug, in happier times.
poly([(620, 852), (716, 846), (712, 922), (624, 928)], (226, 216, 196),
     (150, 138, 114), 3)
poly([(648, 872), (692, 870), (688, 904), (652, 906)], (178, 84, 60), INK, 3)
line(bez((692, 878), (712, 880), (712, 898), (690, 900)), INK, 4)

# ------------------------------------------------- spill, prints, steam
# The glossy coffee lake spreading from where the mug will lie.
blob(756, 920, 214, 46, 0.14, 0.6, COFFEE)
blob(738, 914, 164, 34, 0.16, 2.2, (112, 64, 32))
blob(580, 942, 96, 24, 0.18, 5.0, COFFEE)
for dx, dy, dr in ((520, 918, 13), (486, 946, 9), (930, 884, 11),
                   (958, 922, 8), (664, 972, 10), (884, 962, 7)):
    ell(dx, dy, dr, dr * 0.62, COFFEE)
# Wet sheen so it reads as fresh liquid, not a brown rug.
line(bez((612, 902), (680, 884), (770, 884), (846, 902)),
     (232, 190, 140, 190), 9)
line(bez((640, 934), (700, 922), (764, 924), (816, 936)),
     (220, 172, 120, 150), 7)
ell(700, 898, 26, 7, (255, 226, 180, 200))


def paw_print(cx, cy, scale, angle, alpha=235):
    """One incriminating coffee paw print, rotated to its direction."""
    pad = int(70 * scale)
    layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    col = (122, 72, 36) + (alpha,)
    ld.ellipse(box(pad - 24 * scale, pad - 4 * scale,
                   pad + 24 * scale, pad + 30 * scale), fill=col)
    for tx, ty in ((-30, -16), (-11, -26), (11, -26), (30, -16)):
        ld.ellipse(box(pad + (tx - 9) * scale, pad + (ty - 12) * scale,
                       pad + (tx + 9) * scale, pad + (ty + 12) * scale),
                   fill=col)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int((cx - pad) * S), int((cy - pad) * S)), layer)


# The trail walks away from the spill, straight to the suspect.
paw_print(898, 976, 0.95, -20)
paw_print(800, 986, 1.0, 16)
paw_print(702, 976, 0.94, -14)
paw_print(612, 988, 0.88, 12, alpha=215)

# ------------------------------------------------------------------ cat
# Tail first: it curls round the front, tip suspiciously coffee-dipped.
tail = bez((630, 850), (724, 946), (500, 1000), (300, 968))
line(tail, INK, 62)
line(tail, ORANGE, 46)
for t in (0.2, 0.42, 0.64):
    i = int(t * (len(tail) - 1))
    x, y = tail[i]
    line([(x - 6, y - 22), (x + 8, y + 20)], ORANGE_D, 12)
line(tail[-2:], COFFEE, 40)          # just the dipped tip
line(tail[-2:], COFFEE_L, 24)

# Fat sitting body: wide haunches, round belly, cream chest.
ell(430, 742, 238, 208, ORANGE, INK, 7)
ell(252, 842, 96, 118, ORANGE, INK, 7)          # left haunch
ell(612, 842, 96, 118, ORANGE, INK, 7)          # right haunch
ell(430, 772, 150, 168, CREAM)                  # belly
for sx, sy, ln, ang in ((268, 700, 62, 24), (258, 776, 58, 10),
                        (596, 700, 62, -24), (606, 776, 58, -10)):
    dx = ln * math.sin(math.radians(ang))
    line([(sx - dx, sy - ln // 2), (sx + dx, sy + ln // 2)], ORANGE_D, 15)
# One tiny coffee freckle on the otherwise spotless chest.
ell(486, 700, 9, 12, COFFEE)
ell(502, 726, 5, 7, COFFEE_L)

# Front leg planted on the newspaper, beside a print that matches.
line([(372, 796), (360, 888)], INK, 104)
line([(372, 796), (360, 888)], ORANGE, 84)
ell(358, 906, 70, 38, CREAM, INK, 6)
for tx in (-36, 0, 36):
    line([(358 + tx, 888), (358 + tx, 912)], INK, 4)
line([(330, 836), (404, 828)], ORANGE_D, 13)   # leg stripe
paw_print(206, 974, 0.78, 16, alpha=200)

# The oath paw: raised high, pads to the viewer, utterly spotless.
arm = bez((566, 668), (664, 612), (700, 520), (692, 448))
line(arm, INK, 92)
line(arm, ORANGE, 74)
for t in (0.3, 0.55):
    i = int(t * (len(arm) - 1))
    x, y = arm[i]
    line([(x - 26, y - 12), (x + 24, y + 16)], ORANGE_D, 13)
ell(690, 404, 66, 78, CREAM, INK, 7)            # raised paw
ell(690, 428, 30, 24, (244, 150, 150))          # main pad
for tx, ty in ((-42, 372), (-15, 352), (15, 352), (42, 372)):
    ell(690 + tx, ty, 13, 17, (244, 150, 150))

# Ears, then the big round head tilted a degree toward innocence.
poly([(258, 330), (238, 142), (398, 224)], ORANGE, INK, 7)
poly([(602, 330), (622, 142), (462, 224)], ORANGE, INK, 7)
poly([(282, 292), (272, 196), (356, 240)], (248, 176, 168))
poly([(578, 292), (588, 196), (504, 240)], (248, 176, 168))
ell(430, 408, 222, 196, ORANGE, INK, 7)
# Forehead stripes.
for sx, ln in ((372, 54), (430, 66), (488, 54)):
    line([(sx, 226), (sx + (sx - 430) // 6, 226 + ln)], ORANGE_D, 16)

# Muzzle, nose and the smallest possible mouth.
ell(372, 512, 84, 58, CREAM)
ell(488, 512, 84, 58, CREAM)
ell(430, 540, 62, 42, CREAM)
poly([(404, 486), (456, 486), (430, 514)], (232, 110, 118), INK, 5)
line(bez((430, 514), (430, 532), (416, 542), (398, 538)), INK, 6)
line(bez((430, 514), (430, 532), (444, 542), (462, 538)), INK, 6)
ell(322, 508, 30, 17, (248, 170, 150, 130))      # blush
ell(538, 508, 30, 17, (248, 170, 150, 130))

# The eyes sell it: huge, wet, sliding sideways toward the evidence
# while the brows climb in wounded disbelief.
for ex in (348, 512):
    ell(ex, 404, 56, 66, (255, 252, 244), INK, 6)
    ell(ex + 16, 414, 36, 46, (88, 168, 96), (46, 96, 56), 4)
    ell(ex + 22, 418, 17, 30, (30, 26, 24))
    ell(ex + 10, 392, 11, 14, (255, 255, 255))
    ell(ex + 30, 438, 6, 8, (255, 255, 255, 220))
    line(bez((ex - 52, 322), (ex - 18, 296), (ex + 30, 296), (ex + 54, 320)),
         INK, 9)                                  # raised brow
    line(bez((ex - 56, 384), (ex - 20, 352), (ex + 34, 352), (ex + 56, 386)),
         INK, 7)                                  # upper lid line

# Whiskers, fanned with total composure.
for side in (-1, 1):
    for k, dy in enumerate((-16, 6, 28)):
        x0 = 430 + side * 96
        line(bez((x0, 506 + dy), (x0 + side * 90, 496 + dy + k * 8),
                 (x0 + side * 168, 500 + dy + k * 16),
                 (x0 + side * 216, 514 + dy + k * 20)),
             (255, 250, 240, 235), 5)

# ------------------------------------------------------------------ mug
# Drawn upright on its own layer, then tipped over toward the cat.
mug = Image.new("RGBA", (420 * S, 420 * S), (0, 0, 0, 0))
md = ImageDraw.Draw(mug)
md.rounded_rectangle(box(118, 108, 292, 322), radius=int(26 * S),
                     fill=(196, 64, 52), outline=INK, width=int(7 * S))
md.rectangle(box(118, 238, 292, 282), fill=(250, 240, 220))
md.ellipse(box(118, 78, 292, 140), fill=(250, 240, 220),
           outline=INK, width=int(7 * S))
md.ellipse(box(138, 90, 272, 128), fill=COFFEE)   # coffee still inside
md.ellipse(box(162, 98, 224, 112), fill=COFFEE_L)
# Handle, and a cream paw emblem on the side facing us.
md.arc(box(262, 168, 368, 278), start=-80, end=82,
       fill=INK, width=int(34 * S))
md.arc(box(262, 168, 368, 278), start=-80, end=82,
       fill=(196, 64, 52), width=int(19 * S))
md.ellipse(box(186, 176, 240, 218), fill=(250, 240, 220))
for tx, ty in ((176, 168), (200, 156), (226, 156), (250, 168)):
    md.ellipse(box(tx - 11, ty - 14, tx + 11, ty + 14), fill=(250, 240, 220))
mug = mug.rotate(102, resample=Image.BICUBIC, expand=False)
img.paste(mug, (int((828 - 210) * S), int((838 - 210) * S)), mug)
d = ImageDraw.Draw(img, "RGBA")

# The last of the coffee still escaping, plus fresh steam.
line(bez((716, 884), (676, 902), (640, 912), (606, 924)), COFFEE, 17)
line(bez((716, 884), (676, 902), (640, 912), (606, 924)), COFFEE_L, 8)
for sx, ph in ((668, 0), (726, 2.1)):
    pts = [(sx + 18 * math.sin(ph + i / 14), 884 - i * 3) for i in range(42)]
    line(pts, (255, 252, 244, 120), 9)

# ----------------------------------------------------------------- save
out = img.resize((W, H), Image.LANCZOS)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
try:
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    out.save(path, optimize=True)
except OSError:
    os.makedirs("output", exist_ok=True)
    path = os.path.join("output", "entry.png")
    out.save(path, optimize=True)
print(path, os.path.getsize(path))
