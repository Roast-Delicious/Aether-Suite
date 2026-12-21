"""Water, round 3: the user's own references (Dec 21 14:51) mapped onto
the crest ring (0.80R..R) on their 14:13 screenshot, animated.
A: "Deep ocean water ring" GIF (top-down, 48 frames)  B: same, brighter
C: clear water ring PNG, tinted Aether blue, slowly turning
D: dark glass torus GIF (84f8674d), unwarped from its tilt to top-down.
Loops made seamless by cross-fading the end into the start."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
UP = '/mnt/user-data/uploads/'
SRC = '/home/claude/wv/f4.png'
CX, CY, R, K, RIN = 843.5, 1083.0, 47.0, 4, 0.80
X0, Y0, X1, Y1 = 780, 1020, 920, 1150

def gif_frames(p):
    G = Image.open(p); out = []
    for k in range(G.n_frames):
        G.seek(k); out.append(np.array(G.convert('RGB')).astype(np.float32) / 255)
    return out

def seamless(fr, m):
    n = len(fr); L = n - m
    return [fr[i + L] * (1 - i / m) + fr[i] * (i / m) if i < m else fr[i] for i in range(L)]

def resample(frames, n):
    return [frames[int(i * len(frames) / n)] for i in range(n)]

base = Image.open(SRC).convert('RGB')
BIG = np.array(base.crop((X0, Y0, X1, Y1)).resize(((X1-X0)*K, (Y1-Y0)*K), Image.BICUBIC)).astype(np.float32) / 255
Hh, Ww = BIG.shape[:2]
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
dx, dy = xx + .5 - (CX-X0)*K, yy + .5 - (CY-Y0)*K
RR = np.hypot(dx, dy) / (R*K); TH = np.arctan2(dy, dx)
T = np.clip((RR - RIN) / (1 - RIN), 0, 1)

def bilinear(img, x, y):
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    a = img[y0, x0]; b = img[y0, x0+1]; c = img[y0+1, x0]; d = img[y0+1, x0+1]
    return (a*(1-fx) + b*fx)*(1-fy) + (c*(1-fx) + d*fx)*fy

def ringmap(img, inner, outer, t0=0.06, t1=0.94, rot=0.0):
    """inner/outer = (cx, cy, rx, ry) of the source ring's hole and rim"""
    t = t0 + (t1 - t0) * T
    cx = inner[0] + (outer[0]-inner[0])*t; cy = inner[1] + (outer[1]-inner[1])*t
    rx = inner[2] + (outer[2]-inner[2])*t; ry = inner[3] + (outer[3]-inner[3])*t
    a = TH + rot
    return bilinear(img, cx + rx*np.cos(a), cy + ry*np.sin(a))

def compose(col):
    aa = 1/(R*K)
    m = np.clip((RR - RIN)/aa + .5, 0, 1) * np.clip((1 - RR)/aa + .5, 0, 1)
    out = BIG*(1 - m[..., None]) + np.clip(col, 0, 1)*m[..., None]
    g = np.clip(1 - np.abs(RR - RIN)/0.022, 0, 1)**0.7
    out = out*(1 - g[..., None]) + np.array([1.0, 0.70, 0.08])*g[..., None]
    for (bx, by, br) in ((843.5, 1129.5, 12.5), (891.5, 1083.0, 12.5)):
        bm = np.hypot(xx + .5 - (bx-X0)*K, yy + .5 - (by-Y0)*K)/K
        bm = np.clip((br - bm)*2 + .5, 0, 1)[..., None]
        out = out*(1 - bm) + BIG*bm
    hi = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8))
    return hi.resize((X1-X0, Y1-Y0), Image.LANCZOS)

N = 36
ocean = resample(seamless(gif_frames(UP + '8f08389a-image.gif'), 10), N)
O_IN, O_OUT = (89.5, 90.5, 28.5, 28.5), (89.5, 90.5, 50.0, 47.0)
torus = resample(seamless(gif_frames(UP + '84f8674d-image.gif'), 8), N)
T_IN, T_OUT = (312, 206, 78, 48), (320, 189, 166, 150)
clear = np.array(Image.open(UP + '331845fe-image.png').convert('L')).astype(np.float32) / 255
C_IN, C_OUT = (512, 512, 252, 252), (512, 512, 384, 384)
DEEP = np.array([0.03, 0.15, 0.40]); PALE = np.array([0.62, 0.84, 1.0])

def opt(k, i):
    if k == 'A': return ringmap(ocean[i], O_IN, O_OUT)
    if k == 'B': return ringmap(ocean[i], O_IN, O_OUT) ** 0.75 * 1.25
    if k == 'C':
        L = ringmap(clear[..., None], C_IN, C_OUT, rot=2*np.pi*i/N/6)[..., 0]
        L = np.clip((L - 0.55) / 0.45, 0, 1)
        return DEEP + (PALE - DEEP) * L[..., None]
    if k == 'D':
        c = ringmap(torus[i], T_IN, T_OUT)
        lum = c.mean(-1, keepdims=True)
        return (c * 0.4 + lum * np.array([0.55, 0.85, 1.25]) * 0.6) * 1.35

if __name__ == '__main__':
    names = [('A', 'Your deep ocean ring, as is'), ('B', 'Deep ocean ring, brighter'),
             ('C', 'Your clear ring, in Aether blue'), ('D', 'Your dark glass torus, top-down')]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    Z = 3; tw, th = 140*Z, 130*Z; frames = []
    for i in range(N):
        board = Image.new('RGB', (tw*2 + 30, (th + 36)*2 + 10), (24, 24, 28)); d = ImageDraw.Draw(board)
        for j, (k, nm) in enumerate(names):
            lo = compose(opt(k, i))
            x = 10 + (j % 2)*(tw + 10); y = 10 + (j//2)*(th + 36)
            board.paste(lo.resize((tw, th), Image.LANCZOS), (x, y + 30))
            board.paste(lo, (x + tw - 142, y + 30 + th - 132))
            d.text((x, y + 4), f'{k}  {nm}', fill=(240, 220, 150), font=F)
        frames.append(board)
    frames[0].save('/home/claude/wv/water4.png')
    frames[0].save('/home/claude/wv/water4.gif', save_all=True, append_images=frames[1:], duration=140, loop=0)
