# The Wisp blinks (user, Dec 8 15:26: "Any way we could make him blink in a
# cute way, at least on the larger icon?"). In game the eyes would be their
# own textures over the body, squashed or swapped. Three styles, as GIFs at
# the Hub crest's real size (92 px on the user's screen) and at 3x.
import math, random
from PIL import Image, ImageDraw
import logo_ideas as L
N, GOLD, NAVY, NAVYD, BLUE, WHITE = L.N, L.GOLD, L.NAVY, L.NAVYD, L.BLUE, L.WHITE

def body(bob=0.0, squash=0.0):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = L.disc(d, NAVY, BLUE)
    im.alpha_composite(L.orbit(im, BLUE, tilt=-18, rx=0.41, ry=0.13, cut=True, front=False))
    d = ImageDraw.Draw(im)
    s = r * 0.78
    pts = []
    for k in range(181):
        t = math.radians(k * 2)
        x = math.sin(t) * s * 0.62 * (1 + squash * 0.5)
        y = -math.cos(t) * s * 0.62 * (1 - squash)
        if y < 0: y *= 1.0 + 0.9 * (-y / (s * 0.62)) ** 1.6
        x += s * 0.18 * max(0, -y / s) ** 2.2
        pts.append((c + x, c + r * 0.12 + y + bob * r + squash * s * 0.62))
    d.polygon(pts, fill=GOLD)
    return im, c, r

def eyes(im, c, r, open_=1.0, happy=False, bob=0.0, look=0.0):
    d = ImageDraw.Draw(im)
    for dx in (-0.17, 0.17):
        ex, ey = c + (dx + look) * r, c + r * 0.10 + bob * r
        if happy:            # ^ ^ : closed, smiling eyes
            w = r * 0.035
            d.arc((ex - r * 0.09, ey - r * 0.02, ex + r * 0.09, ey + r * 0.16), 200, 340, fill=NAVYD, width=int(w))
        elif open_ <= 0.12:  # shut: a soft line
            d.line((ex - r * 0.08, ey + r * 0.01, ex + r * 0.08, ey + r * 0.01), fill=NAVYD, width=int(r * 0.035))
        else:
            h = r * 0.12 * open_
            d.ellipse((ex - r * 0.085, ey - h, ex + r * 0.085, ey + h), fill=NAVYD)
            if open_ > 0.55:
                d.ellipse((ex - r * 0.005, ey - h * 0.66, ex + r * 0.055, ey - h * 0.16), fill=WHITE)
    d.arc((c - r * 0.09 + look * r, c + r * 0.22 + bob * r, c + r * 0.09 + look * r, c + r * 0.34 + bob * r), 20, 160, fill=NAVYD, width=int(r * 0.03))

def finish(im):
    im.alpha_composite(L.orbit(im, BLUE, tilt=-18, rx=0.41, ry=0.13, cut=True, front=True))
    d = ImageDraw.Draw(im)
    for (sx, sy, sr) in ((0.80, 0.33, 0.035), (0.20, 0.66, 0.025)):
        L.star(d, N * sx, N * sy, N * sr, WHITE)
    return im

FPS = 20
# a blink curve: open 1 -> 0 -> 1 over 0.16 s (fast close, a touch slower open)
BLINK = [1, 0.6, 0.15, 0.05, 0.3, 0.7, 1]
def frames(style):
    out = []
    T = 4.0                                    # one 4 s loop (in game: every 3-7 s at random)
    n = int(T * FPS)
    for k in range(n):
        t = k / FPS
        open_, happy, bob, squash, look = 1.0, False, 0.0, 0.0, 0.0
        if style == 'A':                       # a quick plain blink, twice a loop the second a double
            for b0 in (1.0, 3.0, 3.35):
                i = int((t - b0) * FPS)
                if 0 <= i < len(BLINK): open_ = BLINK[i]
        elif style == 'B':                     # a blink, then now and then a happy ^ ^ squint (my pick)
            i = int((t - 0.8) * FPS)
            if 0 <= i < len(BLINK): open_ = BLINK[i]
            if 2.4 <= t < 3.2: happy = True
            if 2.3 <= t < 2.4 or 3.2 <= t < 3.3: open_ = 0.3
        elif style == 'C':                     # a blink with a little squash-and-bob, and a glance
            i = int((t - 0.8) * FPS)
            if 0 <= i < len(BLINK):
                open_ = BLINK[i]; squash = 0.06 * (1 - BLINK[i])
            bob = 0.015 * math.sin(2 * math.pi * t / 2.0)
            if 2.4 <= t < 3.4: look = 0.05 * math.sin(math.pi * (t - 2.4) / 1.0)
        im, c, r = body(bob, squash)
        eyes(im, c, r, open_, happy, bob, look)
        out.append(finish(im))
    return out

if __name__ == '__main__':
    from PIL import ImageFont
    F = lambda s: ImageFont.truetype(L.FB, s)
    labels = {'A': 'A  Quick blink, sometimes a double', 'B': 'B  Blink, then a happy ^ ^ squint (my pick)', 'C': 'C  Blink with a squash, a bob, and a glance'}
    sets = {k: frames(k) for k in 'ABC'}
    REAL, Z = 92, 3
    gif = []
    n = len(sets['A'])
    for i in range(n):
        W = 3 * (REAL * Z + 40) + 40
        fr = Image.new('RGB', (W, REAL * Z + 150), (24, 26, 32)); d = ImageDraw.Draw(fr)
        for j, k in enumerate('ABC'):
            x = 30 + j * (REAL * Z + 40)
            d.text((x, 12), labels[k], font=F(16), fill=(255, 176, 0) if 'pick' in labels[k] else (225, 228, 236))
            big = sets[k][i].resize((REAL * Z, REAL * Z), Image.LANCZOS)
            fr.paste(big, (x, 40), big)
            small = sets[k][i].resize((REAL, REAL), Image.LANCZOS)
            fr.paste(small, (x + REAL * Z - REAL, 40 + REAL * Z + 10 - 0), small) if False else None
        gif.append(fr)
    gif[0].save(R + 'mock/out_wisp_blink_zoom.gif' if False else '/home/claude/aether-suite/mock/out_wisp_blink_zoom.gif', save_all=True, append_images=gif[1:], duration=1000 // FPS, loop=0)
    # real size on the user's Hub
    shot = Image.open('/home/claude/aether-suite/mock/ref_hub_start.png').convert('RGBA')
    (cx, cy), sz = L.CREST
    real = []
    for k in 'ABC':
        pass
    for i in range(n):
        row = Image.new('RGB', (3 * 300 + 40, 150), (24, 26, 32)); d = ImageDraw.Draw(row)
        for j, k in enumerate('ABC'):
            b = shot.copy()
            ImageDraw.Draw(b).ellipse((cx - sz // 2 - 1, cy - sz // 2 - 1, cx + sz // 2 + 1, cy + sz // 2 + 1), fill=(20, 24, 34, 255))
            lg = sets[k][i].resize((sz, sz), Image.LANCZOS); b.alpha_composite(lg, (cx - sz // 2, cy - sz // 2))
            row.paste(b.crop((40, 150, 330, 270)).convert('RGB'), (10 + j * 300, 20))
            d.text((10 + j * 300, 2), k, font=F(14), fill=(225, 228, 236))
        real.append(row)
    real[0].save('/home/claude/aether-suite/mock/out_wisp_blink_real.gif', save_all=True, append_images=real[1:], duration=1000 // FPS, loop=0)
