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
# Masthead stacked on the exposed left wing, sized to sit wholly clear
# of the haunch so no letter is clipped, + columns of print.
d.text(P(56, 802), "THE", font=font(21), fill=(70, 58, 44))
d.text(P(52, 832), "MORNING", font=font(16), fill=(70, 58, 44))
d.text(P(56, 858), "POST", font=font(21), fill=(70, 58, 44))
line([(56, 894), (150, 889)], (120, 104, 80), 4)
for col_x, col_y, rows, w0 in ((86, 918, 3, 68), (352, 848, 5, 128),
                               (604, 806, 4, 128)):
    for r in range(rows):
        yy = col_y + r * 22
        wdt = w0 - (r % 3) * 14
        # Indent the left column row by row, following the paper's
        # slanted left edge so no print line spills onto the table.
        x0 = col_x + (r * 9 if w0 < 100 else 0)
        line([(x0, yy), (x0 + wdt, yy - 3)], (150, 138, 114), 5)
# A little printed photo box: the mug, in happier times.
poly([(620, 852), (716, 846), (712, 922), (624, 928)], (226, 216, 196),
     (150, 138, 114), 3)
poly([(648, 872), (692, 870), (688, 904), (652, 906)], (178, 84, 60), INK, 3)
line(bez((692, 878), (712, 880), (712, 898), (690, 900)), INK, 4)

# ------------------------------------------------- spill, prints, steam
# The glossy coffee lake spreading in FRONT of where the mug will lie,
# wide and low so it stays visible instead of hiding under mug and cat.
# A flat tongue of coffee runs along the table from the mug's mouth
# (left, around x=715) into the lake: a puddle, never a floating stick.
blob(648, 930, 104, 22, 0.16, 5.0, COFFEE)
blob(800, 910, 178, 35, 0.13, 0.6, COFFEE)
blob(788, 904, 140, 27, 0.16, 2.2, (112, 64, 32))
blob(716, 932, 118, 20, 0.15, 3.4, (104, 60, 30))
for dx, dy, dr in ((540, 922, 12), (506, 946, 8), (950, 888, 9)):
    ell(dx, dy, dr, dr * 0.62, COFFEE)
# Wet sheen so it reads as fresh liquid, not a brown rug.
line(bez((668, 900), (736, 886), (824, 886), (898, 900)),
     (232, 190, 140, 190), 9)
line(bez((640, 934), (706, 924), (778, 926), (840, 936)),
     (220, 172, 120, 150), 7)
ell(758, 896, 28, 7, (255, 226, 180, 200))
ell(676, 928, 20, 5, (255, 226, 180, 170))


def paw_print(cx, cy, scale, angle, alpha=235):
    """One incriminating coffee paw print, rotated to its direction.

    A wide main pad with four clearly separated toes, so it reads as a
    paw print even at thumbnail size and never as scattered beans.
    """
    pad = int(78 * scale)
    layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    col = (94, 50, 22) + (alpha,)
    # Main pad: a broad bean, wider than it is tall.
    ld.ellipse(box(pad - 27 * scale, pad + 2 * scale,
                   pad + 27 * scale, pad + 38 * scale), fill=col)
    ld.ellipse(box(pad - 18 * scale, pad - 6 * scale,
                   pad + 18 * scale, pad + 20 * scale), fill=col)
    # Four toes fanned above the pad with real gaps between them.
    for tx, ty in ((-36, -14), (-13, -28), (13, -28), (36, -14)):
        ld.ellipse(box(pad + (tx - 10) * scale, pad + (ty - 13) * scale,
                       pad + (tx + 10) * scale, pad + (ty + 13) * scale),
                   fill=col)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int((cx - pad) * S), int((cy - pad) * S)), layer)


# The paw-print trail itself is stamped later, in the foreground after
# cat and mug, so nothing covers it and it never touches the frame edge.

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
# Belly shifted right so its left edge hides behind the planted leg:
# no cream sliver left of the leg and no straight panel edge.
ell(478, 782, 132, 158, CREAM)                  # belly
for sx, sy, ln, ang in ((268, 700, 62, 24), (258, 776, 58, 10),
                        (596, 700, 62, -24), (606, 776, 58, -10)):
    dx = ln * math.sin(math.radians(ang))
    line([(sx - dx, sy - ln // 2), (sx + dx, sy + ln // 2)], ORANGE_D, 15)
# One tiny coffee freckle on the otherwise spotless chest.
ell(486, 700, 9, 12, COFFEE)
ell(502, 726, 5, 7, COFFEE_L)

# Front leg planted on the newspaper: a long column running from
# under the chin, in front of the cream belly, straight down to a wide
# paw fused to its base. No rounded top cap anywhere -- the leg simply
# disappears behind the head/chest at the top and bears weight on the
# paw at the bottom, so it cannot read as a capsule stuck on the belly.
ell(360, 928, 88, 20, (120, 72, 36, 90))        # contact shadow
# Leg and its side lines run up under the head (drawn later), so the
# lines emerge from beneath the chin with no abrupt visible ends.
poly([(334, 560), (392, 560), (402, 904), (320, 904)], ORANGE)
line(bez((334, 576), (324, 760), (320, 840), (322, 902)), INK, 6)
line(bez((392, 592), (400, 760), (402, 840), (400, 902)), INK, 6)
line([(328, 838), (396, 830)], ORANGE_D, 12)   # one leg stripe
# The planted paw: wide, flat on the paper, fused to the leg above it.
ell(360, 912, 78, 40, CREAM, INK, 6)
ell(360, 896, 60, 26, CREAM)                    # fuse paw into leg
line(bez((296, 898), (326, 878), (394, 878), (424, 898)), INK, 5)
for tx in (-38, 0, 38):
    line([(360 + tx, 904), (360 + tx, 930)], INK, 4)
paw_print(196, 958, 0.66, 12, alpha=205)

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

# The eyes sell it: the head faces the viewer dead-on, but both pupils
# slide hard sideways and down toward the mug on the right -- the one
# place an innocent cat would never look. Brows climb high in wounded
# disbelief, inner ends lifted highest, without turning uncanny.
for ex in (348, 512):
    ell(ex, 404, 56, 66, (255, 252, 244), INK, 6)
    ell(ex + 21, 420, 34, 44, (88, 168, 96), (46, 96, 56), 4)
    ell(ex + 29, 426, 16, 29, (30, 26, 24))
    ell(ex + 15, 396, 11, 14, (255, 255, 255))
    ell(ex + 36, 446, 6, 8, (255, 255, 255, 220))
    # Raised brow: one clean high arch, no ticks or angles that could
    # read as anger -- pure wounded innocence.
    line(bez((ex - 54, 318), (ex - 20, 284), (ex + 28, 282),
             (ex + 56, 314)), INK, 9)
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
# Drawn directly in its fallen pose (no rotated upright mug, which left
# the handle floating detached above the body): mouth open toward the
# cat on the left, base on the right, handle loop rising from the top
# side of the body with both ends buried behind it, so the handle is
# unmistakably attached.
RED = (196, 64, 52)
RED_D = (164, 46, 38)
# Handle first: a thick loop whose lower half the body will cover.
# PIL ellipse outlines grow inward from the box, so the red stroke is
# inset 4px inside the ink stroke, leaving a thin outline on BOTH
# sides instead of a heavy dark ring inside the loop.
d.ellipse(box(832 - 68, 780 - 48, 832 + 68, 780 + 48),
          outline=INK, width=int(34 * S))
d.ellipse(box(832 - 64, 780 - 44, 832 + 64, 780 + 44),
          outline=RED, width=int(26 * S))
# Body: a slightly downhill cylinder from mouth (left) to base (right).
body = [(734, 788), (884, 806), (912, 826), (922, 898), (906, 928),
        (744, 940), (722, 864)]
poly(body, RED, INK, 7)
# Underside shading and a top highlight for roundness.
poly([(744, 940), (906, 928), (912, 898), (750, 910)], RED_D)
line(bez((748, 800), (812, 808), (872, 816), (900, 828)),
     (232, 120, 96, 200), 10)
# Cream band near the base, then the body outline back over its edges.
poly([(848, 800), (890, 806), (900, 932), (858, 938)], (250, 240, 220))
poly(body, None, INK, 7)
# Cream paw emblem on the side facing us, toes up.
ell(792, 878, 27, 21, (250, 240, 220))
for tx, ty in ((758, 852), (782, 842), (808, 842), (830, 852)):
    ell(tx, ty, 11, 14, (250, 240, 220))
# Open mouth: cream rim, dark interior, last coffee pooled at its lip.
ell(728, 864, 35, 77, (250, 240, 220), INK, 7)
ell(724, 864, 25, 63, (66, 38, 22))
ell(724, 898, 19, 30, COFFEE)
ell(720, 910, 12, 15, COFFEE_L)
line(bez((706, 818), (700, 852), (700, 888), (708, 918)),
     (255, 248, 232, 220), 6)

# The last of the coffee escaping: a flat glossy tongue lying ON the
# table, running from the mouth's lower lip into the lake in front.
blob(676, 934, 78, 19, 0.14, 1.2, COFFEE)
blob(700, 930, 52, 14, 0.16, 4.4, (112, 64, 32))
line(bez((634, 930), (672, 922), (712, 924), (742, 932)),
     (232, 190, 140, 180), 7)
ell(606, 946, 10, 6, COFFEE)
ell(572, 932, 8, 5, COFFEE)
# No steam: thin white curls read as stray sticks at thumbnail size,
# and the glossy spill already says the coffee was fresh.

# The trail of coffee paw prints, stamped in the foreground on the
# pale newspaper below the lake, where nothing can cover it and the
# dark print contrasts with the paper: fully inside the frame, toes
# up and tilted alternately, walking away from the spill to the cat.
paw_print(918, 968, 0.62, -14)
paw_print(822, 974, 0.66, 12)
paw_print(726, 968, 0.62, -12)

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
