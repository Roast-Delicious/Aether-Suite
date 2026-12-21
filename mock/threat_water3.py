"""Water, round 2 (user Dec 21 14:19: "none of these ... the circle is
small. tiny white dots will be difficult to make out"). Only big shapes:
a handful of broad swells round the ring, two-tone color, one soft shine.
Ring 0.80R. Animated (water reads by moving), GIF at real size + zoom."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
SRC = '/home/claude/wv/f4.png'
CX, CY, R, K, RIN = 843.5, 1083.0, 47.0, 4, 0.80
X0, Y0, X1, Y1 = 780, 1020, 920, 1150
DEEP = np.array([0.02, 0.13, 0.36]); MID = np.array([0.10, 0.40, 0.78]); LIGHT = np.array([0.45, 0.78, 1.0])

base = Image.open(SRC).convert('RGB')
crop = base.crop((X0, Y0, X1, Y1))
BIG = np.array(crop.resize(((X1-X0)*K, (Y1-Y0)*K), Image.BICUBIC)).astype(np.float32) / 255
Hh, Ww = BIG.shape[:2]
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
dx, dy = xx + .5 - (CX-X0)*K, yy + .5 - (CY-Y0)*K
RR = np.hypot(dx, dy) / (R*K); TH = np.arctan2(dy, dx)          # -pi..pi
V = np.clip((RR - RIN) / (1 - RIN), 0, 1)                         # 0 inner .. 1 outer
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
sm = lambda e0, e1, x: (lambda t: t*t*(3-2*t))(np.clip((x-e0)/(e1-e0), 0, 1))

def style(name, t):                    # t in 0..1 loop
    a = TH; tw = 2*np.pi*t
    if name == 'swells':               # A: 6 big rolling swells chasing round
        w = 0.5 + 0.5*np.sin(6*a - tw*2 + 0.8*np.sin(3*a + tw))
        w2 = 0.5 + 0.5*np.sin(4*a + tw + 1.7)
        h = 0.7*w + 0.3*w2
        col = mix(DEEP*0.7, MID, sm(0.05, 0.85, h))
        crest = sm(0.70, 0.97, h) * np.clip(1 - np.abs(V - 0.5)*1.4, 0, 1)
        return mix(col, LIGHT, 0.9*crest)
    if name == 'tide':                 # B: two-tone, big soft light pools drifting
        p = (np.sin(3*a + tw) + np.sin(5*a - tw*2 + 1.1) * 0.6 + np.sin(2*a - tw + 2.3) * 0.5)
        h = sm(-0.4, 1.4, p)
        return mix(mix(DEEP*0.75, MID, h), LIGHT, 0.45*sm(0.75, 1.0, h))
    if name == 'glass':                # C: water in a glass tube: one soft shine + slow swells
        sw = 0.5 + 0.5*np.sin(5*a - tw*2) * np.sin(2*a + tw + 0.5)
        col = mix(DEEP, MID, 0.35 + 0.5*sw)
        lit = np.cos(a - (-2.25))                                  # light from top-left
        shine = sm(0.35, 1.0, lit) * np.exp(-((V - 0.62)/0.18)**2)
        col = mix(col, LIGHT, 0.85*shine)
        under = np.exp(-((V - 0.15)/0.2)**2) * 0.35                # darker inner side
        return col * (1 - under)[..., None]
    if name == 'surge':                # D: one bright wave sweeping round every loop
        ph = (a/(2*np.pi) - t) % 1
        front = np.exp(-((ph - 0.5)/0.09)**2) + 0.5*np.exp(-(((ph + 0.5) % 1 - 0.5 - 0.0)/0.09)**2)
        body = 0.5 + 0.5*np.sin(4*a + tw)
        col = mix(DEEP, MID, 0.3 + 0.35*body)
        return mix(col, LIGHT, 0.75*sm(0.25, 1.0, front) * (0.6 + 0.4*np.sin(np.pi*V)))
    raise KeyError(name)

def frame(name, t, rin=RIN):
    col = style(name, t)
    aa = 1/(R*K)
    m = np.clip((RR - rin)/aa + .5, 0, 1) * np.clip((1 - RR)/aa + .5, 0, 1)
    tube = 0.80 + 0.20*np.sin(np.pi*V)                              # rounded edges
    lip = np.clip(1 - (1 - RR)/0.04, 0, 1)
    col = col * (tube * (1 - 0.4*lip))[..., None]
    out = BIG*(1 - m[..., None]) + np.clip(col, 0, 1)*m[..., None]
    g = np.clip(1 - np.abs(RR - rin)/0.022, 0, 1)**0.7
    out = out*(1 - g[..., None]) + np.array([1.0, 0.70, 0.08])*g[..., None]
    for (bx, by, br) in ((843.5, 1129.5, 12.5), (891.5, 1083.0, 12.5)):
        bm = np.hypot(xx + .5 - (bx-X0)*K, yy + .5 - (by-Y0)*K)/K
        bm = np.clip((br - bm)*2 + .5, 0, 1)[..., None]
        out = out*(1 - bm) + BIG*bm
    hi = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8))
    return hi.resize((X1-X0, Y1-Y0), Image.LANCZOS)

if __name__ == '__main__':
    opts = [('A', 'swells', 'Rolling swells'), ('B', 'tide', 'Two-tone tide'),
            ('C', 'glass', 'Water in glass (one shine)'), ('D', 'surge', 'Surge (one wave sweeps round)')]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    Z = 3; tw, th = 140*Z, 130*Z
    N = 24; frames = []
    for i in range(N):
        t = i/N
        board = Image.new('RGB', (tw*2 + 30, (th + 36)*2 + 10), (24, 24, 28)); d = ImageDraw.Draw(board)
        for j, (k, st, nm) in enumerate(opts):
            lo = frame(st, t)
            x = 10 + (j % 2)*(tw + 10); y = 10 + (j//2)*(th + 36)
            board.paste(lo.resize((tw, th), Image.LANCZOS), (x, y + 30))
            board.paste(lo, (x + tw - 142, y + 30 + th - 132))
            d.text((x, y + 4), f'{k}  {nm}', fill=(240, 220, 150), font=F)
        frames.append(board)
    frames[0].save('/home/claude/wv/water3.png')
    frames[0].save('/home/claude/wv/water3.gif', save_all=True, append_images=frames[1:], duration=125, loop=0)
