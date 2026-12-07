# Hearthstone in directions (user, Dec 7 14:25-14:32): suggest the hearth
# whenever it makes sense, even on cooldown ("I can decide to wait"), and
# offer the other route, selectable. Mockup of the AetherLedger directions
# window (real trim from AetherHub's AetherDecorate, real fonts, over the
# reference game frame) at actual size (1.55 px per UI unit) plus a zoom.
# Example trip, Westfall -> Darkshire, hearth set at Darkshire, stone with
# 25 min left. Times and NPC coordinates are illustrative.
import math, numpy as np
from lupa.lua51 import LuaRuntime
from PIL import Image, ImageDraw, ImageFont

R = '/home/claude/aether-suite/'
FD = R + 'AetherHub/Media/Fonts/FiraSans-'
PX = 1.55            # screen px per UI unit (the user's screenshots)
UP = 3               # draw at 3x, shrink for actual size
SC = PX * UP
GOLD = (255, 176, 0); BLUE = (77, 166, 255); WHITE = (255, 255, 255)
TXT = (186, 186, 186); DONE = (135, 135, 135); DIM = (150, 156, 171)
NAVY = (18, 43, 82); NAVY_D = (8, 23, 48)
def F(size, w='Regular'): return ImageFont.truetype(FD + w + '.ttf', int(round(size * SC)))

def trim(W, H, TH):
    L = LuaRuntime(unpack_returned_tuples=True)
    L.execute(r'''
    TEX={} M={} M.__index=M
    function M:SetTexture(f) self.file=f end
    function M:SetVertexColor(r,g,b,a) self.c={r,g,b,a or 1} end
    function M:SetColorTexture(r,g,b,a) self.file="WHITE"; self.c={r,g,b,a or 1} end
    function M:SetSnapToPixelGrid() end function M:SetTexelSnappingBias() end
    function M:SetTexCoord(l,r,t,b) self.tc={l,r,t,b} end
    function M:SetRotation(r) self.rot=r end
    function M:SetSize(w,h) self.w=w; self.h=h end
    function M:SetWidth(w) self.w=w end function M:SetHeight(h) self.h=h end
    function M:SetPoint(p,rel,rp,x,y) self.pts=self.pts or {}; self.pts[#self.pts+1]={p,rp or p,x or 0,y or 0} end
    function M:SetShown() end
    FRAME={}
    function FRAME:CreateTexture(_,layer,_,sub) local t=setmetatable({layer=layer,sub=sub or 0},M); TEX[#TEX+1]=t; return t end
    function FRAME:GetBackdrop() return {} end
    function FRAME:GetBackdropColor() return 0.05,0.06,0.09,0.88 end
    function FRAME:GetBackdropBorderColor() return 0.3,0.65,1,0.8 end
    function FRAME:SetBackdrop() end
    ''')
    src = open(R + 'AetherHub/AetherHub.lua').read()
    a = src.index("local function AetherDecorate(frame, titleHeight)"); e = src.index("\nend\n", a) + 5
    L.execute('FRAME.W=%d FRAME.H=%d' % (W, H))
    L.execute(src[a:e] + "\nAetherDecorate(FRAME,%d)" % TH)
    n = L.eval('#TEX')
    return [L.eval('TEX')[i] for i in range(1, n + 1)]

def anchor(pt, W, H):
    ax = 0 if 'LEFT' in pt else (W if 'RIGHT' in pt else W / 2)
    ay = 0 if 'TOP' in pt else (H if 'BOTTOM' in pt else H / 2)
    return ax, ay

def blend(canvas, l, tp, w, h, alpha, col):
    pw, ph = max(1, int(round(w * SC))), max(1, int(round(h * SC)))
    if alpha is None: alpha = np.ones((ph, pw), np.float32)
    x0, y0 = int(round(l * SC)), int(round(tp * SC))
    sl = canvas[max(0, y0):y0 + ph, max(0, x0):x0 + pw]
    aa = alpha[max(0, -y0):max(0, -y0) + sl.shape[0], max(0, -x0):max(0, -x0) + sl.shape[1]][..., None]
    sl[...] = sl * (1 - aa) + np.array(col, np.float32) * aa

def window(bg, W, H, draw_body):
    """bg: float RGB canvas already at SC for the window's box (with margin M)."""
    M = 30
    c = bg
    order = {"BACKGROUND": 0, "BORDER": 1, "ARTWORK": 2, "OVERLAY": 3}
    texs = sorted(trim(W, H, 26), key=lambda t: (order[t.layer], t.sub))
    for t in texs:
        pts = [[t.pts[i][k] for k in (1, 2, 3, 4)] for i in range(1, len(t.pts) + 1)]
        if len(pts) == 1:
            p, rp, x, y = pts[0]; ax, ay = anchor(rp, W, H); ax += x; ay -= y
            w, h = t.w, t.h; ox, oy = anchor(p, w, h); l, tp = ax - ox, ay - oy
        else:
            xs, ys = {}, {}
            for p, rp, x, y in pts:
                ax, ay = anchor(rp, W, H); ax += x; ay -= y
                for k in ('LEFT', 'RIGHT'):
                    if k in p: xs[k] = ax
                for k in ('TOP', 'BOTTOM'):
                    if k in p: ys[k] = ay
            l = xs.get('LEFT', xs.get('RIGHT', 0) - (t.w or 0)); r_ = xs.get('RIGHT', l + (t.w or 0))
            tp = ys.get('TOP', ys.get('BOTTOM', 0) - (t.h or 0)); b_ = ys.get('BOTTOM', tp + (t.h or 0))
            w, h = r_ - l, b_ - tp
        pw, ph = max(1, int(round(w * SC))), max(1, int(round(h * SC)))
        if t.file and 'WHITE' in t.file.upper():
            a = np.ones((ph, pw), np.float32)
        else:
            im = Image.open(R + 'AetherHub/Media/%s.tga' % t.file.split('\\')[-1]).convert('RGBA')
            if t.tc:
                if t.tc[1] > t.tc[2]: im = im.transpose(Image.FLIP_LEFT_RIGHT)
                if t.tc[3] > t.tc[4]: im = im.transpose(Image.FLIP_TOP_BOTTOM)
            if t.rot: im = im.rotate(math.degrees(t.rot), resample=Image.BICUBIC)
            a = np.array(im.resize((pw, ph), Image.LANCZOS)).astype(np.float32)[..., 3] / 255
        col = t.c
        blend(c, l + M, tp + M, w, h, a * col[4], (col[1] * 255, col[2] * 255, col[3] * 255))
    img = Image.fromarray(c.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    draw_body(Painter(d, M))
    return img

class Painter:
    def __init__(s, d, M): s.d, s.M = d, M
    def P(s, x, y): return ((x + s.M) * SC, (y + s.M) * SC)
    def text(s, x, y, txt, size=10, w='Regular', col=TXT, anchor='la'):
        f = F(size, w)
        X, Y = s.P(x, y)
        s.d.text((X + SC, Y + SC), txt, font=f, fill=(0, 0, 0), anchor=anchor)    # shadow 1,-1
        s.d.text((X, Y), txt, font=f, fill=col, anchor=anchor)
    def width(s, txt, size=10, w='Regular'): return F(size, w).getlength(txt) / SC
    def box(s, x, y, w, h, fill, edge=None, r=5, ew=1):
        s.d.rounded_rectangle([*s.P(x, y), *s.P(x + w, y + h)], radius=r * SC, fill=fill,
                              outline=edge, width=int(round(ew * SC)) if edge else 0)
    def line(s, x0, y0, x1, y1, col, w=1):
        s.d.line([s.P(x0, y0), s.P(x1, y1)], fill=col, width=max(1, int(round(w * SC))))
    def check(s, x, y):   # a small check mark for done steps
        s.d.line([s.P(x + 1, y + 6), s.P(x + 4, y + 9), s.P(x + 10, y + 2)], fill=(120, 200, 120), width=int(1.6 * SC))

TITLE = "To Lord Ello Ebonlocke (Duskwood)"
WALK = ["Go to Thor, the flight master in Westfall (56, 52)",
        "Fly to Redridge Mountains (Ariena Stormfeather)",
        "Redridge Mountains: head west to Duskwood",
        "Walk to Lord Ello Ebonlocke in Duskwood (72, 47)"]
HEARTH = ["Use your Hearthstone: Darkshire (Scarlet Raven Tavern)",
          "Walk to Lord Ello Ebonlocke in Duskwood (72, 47)"]
EXTRA = "220 yards east"

def header(p, W):
    p.text(10, 8, TITLE, 12, 'SemiBold', GOLD)
    # the window's x (an Aether button)
    p.box(W - 24, 6, 18, 18, NAVY, BLUE + (230,), r=5)
    p.text(W - 15, 15, "x", 10, 'Regular', WHITE, 'mm')

def steps(p, y, lines, at=0, W=330, cd=None):
    for i, s in enumerate(lines):
        col = GOLD if i == at else (DONE if i < at else TXT)
        if i == at: p.text(10, y, ">", 10, 'Regular', GOLD)
        p.text(24, y, s, 10, 'Regular', col)
        y += 16
        if cd and i == 0:
            p.text(24, y - 2, cd, 10, 'Regular', DIM); y += 14
    return y

# ---------- A: one "Other way" line at the bottom ----------
def body_a(p, W=330):
    header(p, W)
    p.text(10, 32, "About 18 min", 10, 'Regular', DIM)
    y = steps(p, 50, WALK, 0, W)
    p.text(10, y + 2, EXTRA, 10, 'Regular', WHITE)
    y += 22
    p.box(8, y, W - 16, 22, NAVY, BLUE + (230,), r=5)
    p.text(16, y + 11, "Other way:", 10, 'Regular', DIM, 'lm')
    p.text(16 + p.width("Other way: "), y + 11, "Hearthstone, about 2 min (ready in 25 min)", 10, 'Regular', WHITE, 'lm')
A = dict(W=330, H=166, body=body_a)

# ---------- B: two tabs under the title (MY PICK) ----------
def tab(p, x, y, w, name, time, sub, on):
    p.box(x, y, w, 32, NAVY if on else NAVY_D, BLUE + ((230,) if on else (110,)), r=5)
    p.text(x + 8, y + 5, name, 10, 'SemiBold' if on else 'Regular', WHITE if on else DIM)
    p.text(x + 8, y + 18, time + ("  " + sub if sub else ""), 10, 'Regular', TXT if on else DIM)
    if on: p.line(x + 6, y + 31, x + w - 6, y + 31, GOLD, 2)
def body_b(p, W=330):
    header(p, W)
    tw = (W - 24) / 2
    tab(p, 8, 32, tw, "Walk and fly", "about 18 min", "", True)
    tab(p, 16 + tw, 32, tw, "Hearthstone", "about 2 min", "ready in 25", False)
    y = steps(p, 74, WALK, 0, W)
    p.text(10, y + 2, EXTRA, 10, 'Regular', WHITE)
B = dict(W=330, H=160, body=body_b)

# ---------- B2: the same, with the Hearthstone tab picked ----------
def body_b2(p, W=330):
    header(p, W)
    tw = (W - 24) / 2
    tab(p, 8, 32, tw, "Walk and fly", "about 18 min", "", False)
    tab(p, 16 + tw, 32, tw, "Hearthstone", "about 2 min", "ready in 25", True)
    y = steps(p, 74, HEARTH, 0, W, cd="Ready in 25 min (cast 10 sec)")
    p.text(10, y + 2, "Waiting for your Hearthstone...", 10, 'Regular', WHITE)
B2 = dict(W=330, H=144, body=body_b2)

# ---------- C: both routes listed, pick one (radio) ----------
def radio(p, x, y, on):
    p.d.ellipse([*p.P(x, y), *p.P(x + 10, y + 10)], outline=BLUE, width=int(1.2 * SC))
    if on: p.d.ellipse([*p.P(x + 2.5, y + 2.5), *p.P(x + 7.5, y + 7.5)], fill=GOLD)
def body_c(p, W=330):
    header(p, W)
    radio(p, 10, 34, True)
    p.text(26, 32, "Walk and fly", 10, 'SemiBold', WHITE)
    p.text(26 + p.width("Walk and fly  ", 10, 'SemiBold'), 32, "about 18 min", 10, 'Regular', DIM)
    y = steps(p, 50, WALK, 0, W)
    y += 4
    p.line(10, y, W - 10, y, (60, 80, 110), 1)
    y += 6
    radio(p, 10, y + 2, False)
    p.text(26, y, "Hearthstone", 10, 'SemiBold', DIM)
    p.text(26 + p.width("Hearthstone  ", 10, 'SemiBold'), y, "about 2 min, ready in 25 min", 10, 'Regular', DIM)
C = dict(W=330, H=150, body=body_c)

# ---------- render ----------
GAME = Image.open('/tmp/v4/f_057.png').convert('RGB')
def render(opt, spot):
    W, H = opt['W'], opt['H']; M = 30
    bw, bh = W + 2 * M, H + 2 * M
    crop = GAME.crop((spot[0], spot[1], spot[0] + int(bw * PX), spot[1] + int(bh * PX)))
    big = np.array(crop.resize((int(round(bw * SC)), int(round(bh * SC))), Image.LANCZOS), np.float32)
    # the window's backdrop (0.05, 0.06, 0.09 at 0.88)
    y0, x0 = int(M * SC), int(M * SC)
    big[y0:int((M + H) * SC), x0:int((M + W) * SC)] = big[y0:int((M + H) * SC), x0:int((M + W) * SC)] * 0.12 + np.array((13, 15, 23)) * 0.88
    img = window(big, W, H, lambda p: opt['body'](p, W))
    return img

opts = [('A', 'One "Other way" line at the bottom', A),
        ('B', 'Two tabs: Walk and fly | Hearthstone  (my pick)', B),
        ('B2', 'B with the Hearthstone tab picked', B2),
        ('C', 'Both routes listed, pick one', C)]
spots = [(1150, 880)] * 4
actual, zoom = [], []
for (k, label, o), sp in zip(opts, spots):
    big = render(o, sp)
    actual.append((k, label, big.resize((big.width // UP, big.height // UP), Image.LANCZOS)))
    zoom.append((k, label, big))

LAB = ImageFont.truetype(FD + 'SemiBold.ttf', 30)
def sheet(items, name, gap=40):
    w = max(max(i[2].width for i in items), max(int(LAB.getlength(i[0] + ': ' + i[1])) for i in items)) + 2 * gap
    h = sum(i[2].height + 60 for i in items) + gap
    S = Image.new('RGB', (w, h), (24, 26, 32)); d = ImageDraw.Draw(S); y = gap // 2
    for k, label, im in items:
        d.text((gap, y), k + ': ' + label, font=LAB, fill=(235, 235, 235)); y += 48
        S.paste(im, (gap, y)); y += im.height + 12
    S.save(name); return S
sheet(actual, '/mnt/user-data/outputs/hearth_directions_actual.png')
sheet(zoom, '/mnt/user-data/outputs/hearth_directions_zoom.png')
print('ok')
