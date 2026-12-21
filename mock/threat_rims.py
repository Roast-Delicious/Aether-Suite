# Threat, reworked (user Dec 21 13:04): unit frames stay solid (no fading),
# and threat gets its own signal. Options, on the user's Ironforge shot
# (Sauce, Johnson, a target):
#   A  rim only: the dark rim between the gold and blue rings takes the state
#   B  gem only: rims stay plain; a threat gem on the target (1 o'clock, away
#      from the bars and the noon crown/wings) shows your % in its color
#   C  both (pick): your rim (and Johnson's, party's) shows the state at a
#      glance, the target's gem gives the number
# States: safe; close (80%+ of the tank, slow amber pulse); about to pull
# (out-threatened the tank, fast amber->red pulse); pulled (one bright red
# flash); has aggro (solid red); losing it (fast red pulse); lost it (one
# blue flash, then plain). A hidden % (secret) shows the color only.
# Writes /mnt/user-data/outputs/threat_options.png and threat_states.gif.
import math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SHOT = sys.argv[1]
DARK = (14, 16, 24)
AMBER = (255, 128, 30)
RED = (235, 50, 45)
BLUE = (77, 166, 255)
GOLDC = (255, 176, 0)
# crests on the shot (real px): centre, gold ring radius, blue ring radius
PLAYER = (939, 1204, 37, 50)
TARGET = (1611, 1204, 37, 50)
PET = (1004, 1329, 27, 37)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# badges and side icons that sit over the rim in game (centre, radius)
ON_TOP = [(939, 1255, 15), (991, 1203, 15), (1004, 1371, 13), (1033, 1328, 14), (1611, 1255, 15)]

def mix(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))

def rim(img, crest, color, glow=0.0, ss=4):
    """Paint the rim band solid, in `color`; glow > 0 adds a soft halo of it outside."""
    cx, cy, rg, rb = crest
    R = rb + 14
    x0, y0 = cx - R, cy - R
    patch = img[y0:y0 + 2 * R, x0:x0 + 2 * R].astype(np.float32)
    big = cv2.resize(patch, (2 * R * ss, 2 * R * ss), interpolation=cv2.INTER_NEAREST)
    yy, xx = np.mgrid[0:2 * R * ss, 0:2 * R * ss] / ss - R + 0.5 / ss
    r = np.hypot(xx, yy)
    if glow > 0:
        g = np.clip(1 - (r - rb) / 12, 0, 1) * (r > rb - 1) * glow
        big = big * (1 - g[..., None] * 0.8) + np.array(color) * g[..., None] * 0.8
    band = (r > rg + 1.2) & (r < rb - 2.8)
    big[band] = color
    # the gold ring and the blue ring drawn again on top
    big[(r >= rg - 0.6) & (r <= rg + 1.2)] = (205, 150, 40)
    big[(r >= rb - 2.8) & (r <= rb)] = (80, 130, 180) if crest != TARGET else (220, 45, 45)
    img[y0:y0 + 2 * R, x0:x0 + 2 * R] = cv2.resize(big, (2 * R, 2 * R), interpolation=cv2.INTER_AREA)

def gem(pil, crest, color, text, pulse=1.0, ang=60):
    """The threat gem at about 1 o'clock on the target: dark disc, colored rim, the %."""
    cx, cy, rg, rb = crest
    a = math.radians(ang)
    gx, gy = cx + (rb + 3) * math.cos(a), cy - (rb + 3) * math.sin(a)
    ss = 6; Rg = 19
    big = Image.new('RGBA', (Rg * 2 * ss, Rg * 2 * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    if pulse > 0.6:      # bright phase: a halo
        d.ellipse((0, 0, Rg * 2 * ss - 1, Rg * 2 * ss - 1), fill=tuple(int(c) for c in color) + (int(110 * (pulse - 0.6) / 0.4),))
    inner = (10, 12, 18) if text else tuple(int(c) for c in mix((10, 12, 18), color, 0.55 + 0.4 * pulse))
    d.ellipse((3 * ss, 3 * ss, (2 * Rg - 3) * ss, (2 * Rg - 3) * ss), fill=inner + (255,))
    col = tuple(int(c) for c in mix((60, 60, 70), color, max(0.35, pulse)))
    d.ellipse((3 * ss, 3 * ss, (2 * Rg - 3) * ss, (2 * Rg - 3) * ss), outline=col + (255,), width=int(2.2 * ss))
    if text:
        f = ImageFont.truetype(FONT, int((11.5 if len(text) <= 3 else 10) * ss))
        w = d.textlength(text, font=f)
        d.text((Rg * ss - w / 2, Rg * ss - 7 * ss), text, font=f, fill=(255, 255, 255, 255), stroke_width=int(0.8 * ss), stroke_fill=(0, 0, 0, 255))
    sm = big.resize((Rg * 2, Rg * 2), Image.LANCZOS)
    pil.alpha_composite(sm, (int(gx - Rg), int(gy - Rg)))

# the states: (name, rim color, rim glow, gem color, gem text, gem pulse)
def state(name, phase):
    slow = 0.5 + 0.5 * math.sin(phase * 2 * math.pi / 1.6)
    fast = 0.5 + 0.5 * math.sin(phase * 2 * math.pi / 0.5)
    if name == "safe":    return DARK, 0, (120, 130, 150), "42", 0.5
    if name == "close":   return mix(DARK, AMBER, 0.25 + 0.55 * slow), 0.4 * slow, AMBER, "87", slow
    if name == "pull":    return mix(AMBER, RED, fast), 0.8 * fast, mix(AMBER, RED, fast), "108", fast
    if name == "pulled":  return mix(RED, (255, 230, 220), max(0, 1 - phase / 0.35)), max(0, 1 - phase / 0.6), RED, "100", 1
    if name == "aggro":   return RED, 0.15, RED, "100", 0.8
    if name == "losing":  return mix((90, 20, 20), RED, fast), 0.7 * fast, mix((90, 20, 20), RED, fast), "96", fast
    if name == "lost":    return mix(DARK, BLUE, max(0, 1 - phase / 0.5)), max(0, 1 - phase / 0.5), (120, 130, 150), "71", 0.5
    if name == "hidden":  return RED, 0.15, RED, "", 0.8

LABEL = {"safe": "Safe", "close": "Getting close (80%+)", "pull": "About to pull", "pulled": "Pulled (one flash)",
         "aggro": "You have aggro", "losing": "Losing it", "lost": "Lost it (one flash)", "hidden": "% hidden: color only"}

def scene(option, s_you, s_pet, phase=0.35):
    orig = np.array(Image.open(SHOT).convert('RGB')).astype(np.float32)
    img = orig.copy()
    # everything solid: every rim painted dark first
    for c in (PLAYER, TARGET, PET):
        rim(img, c, DARK)
    ry, gy_, gc, gt, gp = state(s_you, phase)
    rp, gp_, _, _, _ = state(s_pet, phase)
    if option in ("A", "C"):
        rim(img, PLAYER, ry, gy_)
        rim(img, PET, rp, gp_)
    if option == "A":
        rim(img, TARGET, ry, gy_)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for bx, by, br in ON_TOP:               # badges and side icons stay on top
        y0, y1, x0, x1 = by - br, by + br + 1, bx - br, bx + br + 1
        m = np.hypot(xx[y0:y1, x0:x1] - bx, yy[y0:y1, x0:x1] - by) <= br
        img[y0:y1, x0:x1][m] = orig[y0:y1, x0:x1][m]
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    if option in ("B", "C"):
        gem(pil, TARGET, gc, gt, gp)
    return pil

if __name__ == "__main__":
    crop = (840, 1080, 1720, 1400)
    ft = ImageFont.truetype(FONT, 26); fs = ImageFont.truetype(FONT, 18)
    names = {"A": "A  Rim only", "B": "B  Gem only", "C": "C  Both (my pick)"}
    panels = [(Image.open(SHOT).convert('RGBA').crop(crop), "Now")]
    for o in "ABC":
        panels.append((scene(o, "close", "aggro").crop(crop), names[o]))
    # zoom strip: every state, your crest + the target's gem (option C)
    states = ["safe", "close", "pull", "pulled", "aggro", "losing", "lost", "hidden"]
    Z = 3
    strip = []
    for st in states:
        sc = scene("C", st, "safe", phase=0.1 if st in ("pulled", "lost") else 0.35)
        a = sc.crop((PLAYER[0] - 58, PLAYER[1] - 58, PLAYER[0] + 58, PLAYER[1] + 58)).resize((116 * Z // 2, 116 * Z // 2), Image.LANCZOS)
        b = sc.crop((TARGET[0] - 20, TARGET[1] - 75, TARGET[0] + 75, TARGET[1] + 20)).resize((95 * Z // 2, 95 * Z // 2), Image.LANCZOS)
        strip.append((st, a, b))
    pw, ph = panels[0][0].size
    cell = 116 * Z // 2 + 95 * Z // 2 + 20
    cols = 4
    rows = (len(strip) + cols - 1) // cols
    W = max(2 * pw + 30, cols * cell + 20)
    H = 50 + 2 * (ph + 50) + 30 + rows * (116 * Z // 2 + 50)
    out = Image.new('RGB', (W, H), (16, 20, 32)); d = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(panels):
        x = 10 + (i % 2) * (pw + 10); y = 50 + (i // 2) * (ph + 50)
        out.paste(im.convert('RGB'), (x, y)); d.text((x, y - 36), lab, fill=GOLDC, font=ft)
    y0 = 50 + 2 * (ph + 50) + 10
    d.text((10, y0 - 30), "Scene: you at 87% (getting close), Johnson tanking (has aggro). Zoom below: C, every state.", fill=(200, 205, 215), font=fs)
    for k, (st, a, b) in enumerate(strip):
        x = 10 + (k % cols) * cell; y = y0 + 20 + (k // cols) * (116 * Z // 2 + 50)
        out.paste(a.convert('RGB'), (x, y + 22)); out.paste(b.convert('RGB'), (x + a.width + 8, y + 22))
        d.text((x, y), LABEL[st], fill=GOLDC, font=fs)
    out.save('/mnt/user-data/outputs/threat_options.png')
    # the pulses in motion: C, your crest and the target gem through each state
    frames = []
    seq = [("safe", 1.0), ("close", 3.2), ("pull", 2.0), ("pulled", 0.8), ("aggro", 1.5), ("losing", 2.0), ("lost", 1.2), ("safe", 0.8)]
    fps = 15
    for st, dur in seq:
        for i in range(int(dur * fps)):
            ph_ = i / fps
            sc = scene("C", st, "safe", ph_)
            a = sc.crop((PLAYER[0] - 58, PLAYER[1] - 58, PLAYER[0] + 58, PLAYER[1] + 58)).resize((232, 232), Image.LANCZOS)
            b = sc.crop((TARGET[0] - 20, TARGET[1] - 75, TARGET[0] + 75, TARGET[1] + 20)).resize((190, 190), Image.LANCZOS)
            fr = Image.new('RGB', (450, 280), (16, 20, 32)); dd = ImageDraw.Draw(fr)
            fr.paste(a.convert('RGB'), (6, 40)); fr.paste(b.convert('RGB'), (250, 60))
            dd.text((8, 8), LABEL[st], fill=GOLDC, font=ft)
            frames.append(fr)
    frames[0].save('/mnt/user-data/outputs/threat_states.gif', save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
    print(len(frames), "frames")
