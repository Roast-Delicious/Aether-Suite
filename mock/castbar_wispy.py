# Thinner, wispier flame cast strips (user Dec 15 15:46: "Do you have any other
# flame designs? Something thinner and more wispy?"). Three designs on your
# frame, same cast (Aimed Shot, physical gold), then each in other colors.
import os, sys, math, subprocess, numpy as np, cv2
os.environ['STYLE'] = 'flame'
sys.argv = sys.argv[:1] + ['-']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'castbar_frames.py')).read().split("if __name__")[0])
from PIL import Image, ImageDraw, ImageFont
CAP = ImageFont.truetype(FD + 'SemiBold.ttf', 26)
fr = FRAMES['player']; _, UX = M['player']
UY = (np.arange(H, dtype=np.float32)[:, None] - fr['cy']) / U * np.ones((1, W), np.float32)
MID = CAP_TOP - LIFT - 3.5              # the thin designs ride low, just above the capsule,
TXT = CAP_TOP - LIFT - 10.5             # with the name and time over them (flames rise behind the text)
FONT_S = ImageFont.truetype(FD + 'SemiBold.ttf', int(9.5 * U))
def text2(img, s, at_end, a):
    if a <= 0: return img
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = fr['cx'] + ((END - 9) if at_end else (X0 + 4)) * U
    d.text((x, fr['cy'] + TXT * U), s, font=FONT_S, anchor=('r' if at_end else 'l') + 'm', fill=(255, 255, 255, 255), stroke_width=K, stroke_fill=(0, 0, 0, 255))
    t = np.array(L).astype(np.float32)
    return img * (1 - t[..., 3:4] / 255 * a) + t[..., :3] * (t[..., 3:4] / 255 * a)
INSIDE = (np.hypot(UX, UY) >= GAP + 5) & (UX >= 0) & (UX <= END)
def tex(ux, uy, sxk, syk, vx, vy, t, src=SMOKE):
    sx = ((ux - t * vx) * sxk).astype(np.int32) % 128; sy = ((uy + t * vy) * syk).astype(np.int32) % 128
    return src[sy, sx]
def glow_add(img, al, color, k=0.9, blur=3.0):
    return img + np.array(color, np.float32) * (cv2.GaussianBlur(al, (0, 0), blur * U) * k)[..., None]
def over(img, al, col):
    return img * (1 - al[..., None]) + col * al[..., None]
def wisp_shadow(img, head, t, h, a, chan=False):
    ahead = UX - head
    n = tex(UX, UY, 0.9, 5.0, 14, 1.5, t)
    reach = 30 * (0.55 + 0.9 * n)
    prof = np.exp(-((UY - MID) / (h * 0.75)) ** 2)
    al = np.clip(1 - ahead / reach, 0, 1) ** 1.2 * (ahead > 0) * prof * INSIDE
    return over(img, al * 0.8 * a, np.array((6, 8, 14), np.float32))
def ribbon(img, head, t, school, a):
    """A: a thin ribbon of fire (6 units) with long licking tongues."""
    pal = SCHOOLS[school]; h = 6.0
    n = tex(UX, UY, 2.2, 2.6, 6, 22, t, FIRE_N)
    wav = 0.8 * np.sin(UX * 0.22 - t * 7)
    rag = head + 3 * (n - 0.5) * 2 - 1
    band = (np.abs(UY - MID - wav) <= h / 2) & (UX <= rag) & INSIDE
    band = cv2.GaussianBlur(band.astype(np.float32), (0, 0), 0.4 * U)
    along = np.clip((UX - 30) / max(1, head - 30), 0, 1)
    ht = 13 * np.clip(1 - (head - UX) / 55, 0, 1) ** 1.1 * np.clip(n * 2.3 - 0.35, 0, 1.6)
    top = MID + wav - h / 2
    tong = ((UY < top + 1) & (UY > top - ht) & (UX <= rag) & INSIDE).astype(np.float32)
    tong *= np.clip((UY - (top - ht)) / np.maximum(ht, .01), 0, 1) ** 0.9
    tong = cv2.GaussianBlur(tong, (0, 0), 0.6 * U)
    al = np.clip(band + tong * (1 - band), 0, 1) * a
    heat = np.clip(0.3 + 0.55 * along + 0.5 * (n - 0.5), 0, 1)
    img = glow_add(img, al, pal[2], 0.8)
    return over(img, al, ramp(np.maximum(heat, tong * 0.7), school))
def comet(img, head, t, school, a):
    """B: no solid bar: streaky wisps that trail back toward the crest, brightest at the head."""
    pal = SCHOOLS[school]
    n = tex(UX, UY, 0.45, 2.2, 30, 0.8, t)                # long soft streaks, flowing back (wide, so they don't read as lines)
    n2 = tex(UX, UY, 1.3, 3.0, 18, 9, t, FIRE_N)
    wav = 1.0 * np.sin(UX * 0.12 - t * 5) + 0.6 * np.sin(UX * 0.31 + t * 3)
    w = 3.6 * (0.6 + 0.8 * n2)
    # flat-topped profile (no bright center line, user 16:00 "a line running through them")
    prof = np.exp(-(np.abs((UY - MID - wav) / w)) ** 4) * (0.55 + 0.45 * n2)
    back = np.clip((UX - 30) / max(1, head - 30), 0, 1)   # 0 at the crest .. 1 at the head
    al = prof * np.clip(0.45 + n * 1.5 - 0.5, 0, 1) * (0.35 + 0.65 * back ** 1.2) * (UX <= head + 2 * (n2 - 0.5) * 3) * INSIDE
    hb = np.exp(-(((UX - head) / 4.0) ** 2 + ((UY - MID - wav) / 4.0) ** 2))   # the bright head
    al = np.clip(al + hb, 0, 1) * a
    img = glow_add(img, al, pal[2], 1.0)
    heat = np.clip(0.35 + 0.5 * back + 0.4 * hb + 0.3 * (n - 0.5), 0, 1)
    return over(img, al * 0.95, ramp(heat, school))
def fuse(img, head, t, school, a):
    """C: a burning fuse: a thin line, a bright head with small flames and sparks drifting back."""
    pal = SCHOOLS[school]
    y0 = MID + 1.5
    n = tex(UX, UY, 2.2, 2.6, 6, 22, t, FIRE_N)
    line = (np.abs(UY - y0) <= 1.1) & (UX <= head) & INSIDE
    line = cv2.GaussianBlur(line.astype(np.float32), (0, 0), 0.3 * U)
    back = np.clip((UX - 30) / max(1, head - 30), 0, 1)
    # small flames over the last stretch of the line
    ht = 9 * np.clip(1 - (head - UX) / 22, 0, 1) * np.clip(n * 2.2 - 0.3, 0, 1.5)
    fl = ((UY < y0 + 1) & (UY > y0 - ht) & (UX <= head + 1) & INSIDE).astype(np.float32)
    fl *= np.clip((UY - (y0 - ht)) / np.maximum(ht, .01), 0, 1)
    fl = cv2.GaussianBlur(fl, (0, 0), 0.6 * U)
    # sparks: points that leave the head and drift back and up, fading
    sp = np.zeros((H, W), np.float32)
    rng2 = np.random.default_rng(int(t * 30) // 2)
    for i in range(14):
        age = ((t * 1.7 + i * 0.071) % 1.0)
        sx = head - age * 26 + 3 * math.sin(i * 7.1)
        sy = y0 - 1 - age * 9 * (0.5 + (i * 37 % 10) / 10)
        px, py = int(fr['cx'] + sx * U), int(fr['cy'] + sy * U)
        if 0 <= px < W and 0 <= py < H:
            cv2.circle(sp, (px, py), max(1, int(1.1 * U * (1 - age))), float(1 - age), -1, cv2.LINE_AA)
    al = np.clip(line * (0.55 + 0.45 * back) + fl + sp, 0, 1) * a
    img = glow_add(img, al, pal[2], 1.1, 2.5)
    heat = np.clip(0.3 + 0.6 * back + 0.5 * fl + 0.6 * sp, 0, 1)
    return over(img, al, ramp(heat, school))
def label(img, s, y):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((CW - 14, 12), s, font=CAP, anchor='ra', fill=(255, 176, 0), stroke_width=3, stroke_fill=(0, 0, 0))
    return np.array(im).astype(np.float32)
MID2 = CAP_TOP - LIFT - BH / 2           # B2 rides in the old strip's place: room to flare both ways
def smoke_band(img, head, t, a):
    """The dark wispy backdrop (user 15:54: "can B still have the dark wispy
    background we tried before?"): smoky dark behind the whole cast, its edges
    torn by drifting streaks, running a little ahead of the head."""
    n = tex(UX, UY, 0.9, 5.0, 14, 1.5, t)
    n3 = tex(UX, UY, 0.5, 2.2, 9, -2.0, t, FIRE_N)
    half = 7.5 * (0.75 + 0.5 * n3)                      # torn top and bottom edges
    prof = np.clip((half - np.abs(UY - MID2)) / 2.5, 0, 1)
    ahead = UX - head
    reach = 30 * (0.55 + 0.9 * n)
    run = np.where(ahead <= 0, 1.0, np.clip(1 - ahead / reach, 0, 1) ** 1.2)
    start = np.clip((UX - 22) / 10, 0, 1)
    al = prof * run * start * (0.7 + 0.3 * n) * INSIDE
    al = cv2.GaussianBlur(al.astype(np.float32), (0, 0), 0.5 * U)
    return over(img, np.clip(al * 0.95, 0, 1) * a, np.array((6, 8, 14), np.float32))
def comet_flare(img, head, t, school, a):
    """B2: B's wisps on the dark backdrop, with flames that shoot up and down
    off the bar (user 15:54: "let the flames shoot up and down a bit away from the bar")."""
    global MID
    keep = MID; MID = MID2
    img = smoke_band(img, head, t, a)
    pal = SCHOOLS[school]
    n2 = tex(UX, UY, 1.3, 3.0, 18, 9, t, FIRE_N)
    back = np.clip((UX - 30) / max(1, head - 30), 0, 1)
    # flares: narrow licks that leave the bar up and down, flickering, tallest near the head
    col_n = tex(UX, UX * 0, 0.8, 1, 4, 0, t, FIRE_N)       # one value per column, drifting
    flick = tex(UX, UX * 0 + 7, 0.9, 1, -3, 0, t * 3.1, FIRE_N)
    reach = 12 * np.clip(col_n * 3.2 - 1.25, 0, 1.3) * (0.3 + 0.7 * back ** 1.3) * (0.5 + 0.8 * flick)
    up_dn = np.where(tex(UX, UX * 0 + 40, 0.7, 1, 6, 0, t, SMOKE) > 0.5, -1.0, 1.0)   # some up, some down
    dy = (UY - MID2) * up_dn                                  # distance away from the bar on the flare's side
    lick = ((dy < 0) & (-dy < 2.5 + reach) & (UX <= head) & (reach > 0.5)).astype(np.float32) * INSIDE
    lick *= np.clip(1 - (-dy - 2.5) / np.maximum(reach, .01), 0, 1) ** 0.7
    lick = cv2.GaussianBlur(lick, (0, 0), 0.9 * U) * 1.5
    img = comet(img, head, t, school, a)
    MID = keep
    al = np.clip(lick, 0, 1) * a
    img = glow_add(img, al, pal[2], 0.6, 2.0)
    return over(img, al * 0.9, ramp(np.clip(0.35 + 0.45 * back + 0.3 * (n2 - 0.5), 0, 1), school))
CW = 780
DESIGNS = [('A: thin ribbon', ribbon, 6.0), ('B: wisps (no bar)', comet, 9.0), ('C: burning fuse', fuse, 3.0)]
DESIGNS_B2 = [('B as it was', comet, 9.0), ('B + dark wisps + flares', comet_flare, 13.0)]
def row(t, name, fn, h, school, spell, dur, chan, caption):
    s0 = 0.5; img = BG.copy(); loop = dur + 1.4
    tt = (t - s0) % loop if t >= s0 else -1
    if 0 <= tt < dur + 0.4:
        p = min(1, tt / dur); prog = 1 - p if chan else p
        a = min(1, tt / 0.2) * (1 if tt < dur else max(0, 1 - (tt - dur) / 0.4))
        head = X0 + (END - X0) * prog
        if fn is not comet_flare: img = wisp_shadow(img, head, t, h, a)
        img = fn(img, head, t, school, a)
        img = np.clip(img, 0, 255)
        if fn is comet_flare:                 # text on the backdrop, like the first strip
            img = text(img, fr, spell, False, (255, 255, 255), a)
            if tt < dur: img = text(img, fr, '%.1f' % (dur - tt), True, (255, 255, 255), a)
        else:
            img = text2(img, spell, False, a)
            if tt < dur: img = text2(img, '%.1f' % (dur - tt), True, a)
    return label(img[:, :CW], caption, 0)
def frame_a(t):
    return np.vstack([row(t, n, f, h, 'physical', 'Aimed Shot', 3.0, False, n) for n, f, h in DESIGNS])
SCH = [('frost', 'Frostbolt', 2.5, False), ('nature', 'Drain Life', 5.0, True), ('shadow', 'Drain Soul', 5.0, True)]
def frame_b(t):
    return np.vstack([np.hstack([row(t, n, f, h, sc, sp, d, ch, '%s  ·  %s' % (n[:1], sp))[:, 210:] for sc, sp, d, ch in SCH]) for n, f, h in DESIGNS])
def render(fn, out, secs):
    f0 = fn(0).astype(np.uint8)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f0.shape[1], f0.shape[0]), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(FPS * secs)): p.stdin.write(np.clip(fn(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
def frame_b2(t):
    rows = [row(t, n, f, h, 'physical', 'Aimed Shot', 3.0, False, n) for n, f, h in DESIGNS_B2]
    rows += [row(t, 'B2', comet_flare, 13.0, sc, sp, d, ch, 'B + flares  ·  %s' % sp) for sc, sp, d, ch in SCH]
    return np.vstack(rows)
if os.environ.get('B2'):
    if os.environ.get('STILL'):
        Image.fromarray(np.clip(frame_b2(2.0), 0, 255).astype(np.uint8)).save('/home/claude/mk/castbar_b2.png'); sys.exit()
    render(frame_b2, '/home/claude/mk/castbar_b2.mp4', 8); sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 2 or os.environ.get('STILL'):
        Image.fromarray(np.clip(frame_a(2.0), 0, 255).astype(np.uint8)).save('/home/claude/mk/castbar_wispy.png'); sys.exit()
    render(frame_a, '/home/claude/mk/castbar_wispy.mp4', 7)
    render(frame_b, '/home/claude/mk/castbar_wispy_colors.mp4', 7)
    Image.fromarray(np.clip(frame_a(2.0), 0, 255).astype(np.uint8)).save('/home/claude/mk/castbar_wispy.png')
    Image.fromarray(np.clip(frame_b(2.2), 0, 255).astype(np.uint8)).save('/home/claude/mk/castbar_wispy_colors.png')
