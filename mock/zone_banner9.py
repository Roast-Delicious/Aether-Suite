# Zone level markers, take 9 (user Dec 23 04:12, four new references: crossed
# axes, shields with axes behind them: "we can use the horde ones with the
# flag, with the flag indicating the zone color, or something like it").
# Our own drawings, no game emblems. The flag carries the level color:
#   5  War banner: crossed axes behind a flag, beside the quest shield
#   6  All in one: axes behind the quest shield, the flag hanging from it;
#      zones without quests get 5; cities (no level range) keep a navy flag
#   python3 mock/zone_banner9.py <shot.png> <outdir>
import sys, os, math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import quest_shield8 as S, zone_axes8 as X
from zone_axes6 import scene, GRAY, GREEN, GOLD, RED, FONT
INK, AG, lin, mix, mul, ink, pts, FILL, K = S.INK, S.AG, X.lin, X.mix, X.mul, X.ink, X.pts, X.FILL, 8
CITY = "city"

def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * K, h * K); c = cairo.Context(s); c.scale(K, K); return s, c
def done(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_width(), 4).astype(np.float32) / 255; al = a[..., 3]
    return Image.fromarray((np.dstack([np.clip(np.where(al[..., None] > 1e-4, a[..., [2, 1, 0]] / np.maximum(al[..., None], 1e-4), 0), 0, 1), al]) * 255 + .5).astype(np.uint8), 'RGBA')

def flag(c, P, horde, hw, y0, y1):
    """A hanging flag: hw half its width. Swallow-tailed point, or torn."""
    L = y1 - y0
    if horde: p = [(-hw, y0), (hw, y0), (hw * .94, y0 + L * .62), (hw * .98, y0 + L * .80), (hw * .62, y0 + L * .72), (hw * .50, y0 + L * .92), (hw * .22, y0 + L * .80), (-hw * .04, y1), (-hw * .30, y0 + L * .78), (-hw * .56, y0 + L * .94), (-hw * .68, y0 + L * .70), (-hw, y0 + L * .82), (-hw * .94, y0 + L * .55)]
    else: p = [(-hw, y0), (hw, y0), (hw, y0 + L * .70), (0, y1), (-hw, y0 + L * .70)]
    pts(c, p); ink(c, lin(0, y0, 0, y1, ((0, mul(P, .62)), (.22, P), (.6, mix(P, (1, 1, 1), .10)), (1, mul(P, .80)))), 4.5)
    c.save(); pts(c, p); c.clip()
    for x, w, a in ((-.55, .16, .20), (.10, .14, .16), (.66, .16, .20)):      # soft folds
        c.rectangle(hw * (x - w), y0, hw * w * 2, L); c.set_source_rgba(0, 0, 0, a); c.fill()
    c.set_source_rgba(*mix(P, (1, 1, 1), .55), .95)                             # a light hem
    pts(c, p); c.set_line_width(5.5 if not horde else 3); c.stroke(); c.restore()
    c.set_source_rgba(*INK, .55)
    if not horde:
        pts(c, [(0, y0 + L * .42), (hw * .26, y0 + L * .58), (0, y0 + L * .74), (-hw * .26, y0 + L * .58)]); c.fill()
    else:
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(3)
        for x in (-.34, 0, .34): c.move_to(hw * (x + .12), y0 + L * .38); c.line_to(hw * (x - .10), y0 + L * .64); c.stroke()

def axes(c, horde, reach, k, ang, tail, panel=None):
    """The crossed pair: blades out at the top, butts at the bottom."""
    P = panel or ((.30, .07, .06) if horde else (.10, .20, .52))
    for sd in (-1, 1):
        c.save(); c.scale(sd, 1); c.rotate(math.radians(ang)); c.translate(0, -reach); c.scale(k, k)
        X.haft(c, horde, -30, (reach + tail) / k, 6.5); c.scale(1.12, 1.12); X.blade(c, P, horde, 1); c.restore()

def banner(col, horde):                                   # 5, 128 x 128
    s, c = surf(128, 128); c.translate(64, 66); c.scale(.89, .89); P = FILL[col]
    axes(c, horde, 45, .50, 40, 50)
    flag(c, P, horde, 25, -22, 62)
    m = AG if not horde else (.58, .58, .64)              # the bar it hangs from
    pts(c, [(-33, -29), (33, -29), (37, -23), (33, -17), (-33, -17), (-37, -23)]); ink(c, lin(0, -29, 0, -17, ((0, mix(m, (1, 1, 1), .4)), (.5, m), (1, mul(m, .5)))), 4)
    c.translate(0, -27); X.skull(c, .92, True) if horde else X.gem(c, .88)
    return done(s)

BW, BH, OX, OY = 148, 168, 74, 72                         # 6: its canvas, and the shield's middle in it
def onepiece(col, horde):
    s, c = surf(BW, BH); c.translate(OX, OY); P = FILL[col] if col != CITY else ((.10, .20, .50) if not horde else (.36, .30, .27))
    axes(c, horde, 63, .46, 41, 62)
    flag(c, P, horde, 23, 14, 88)
    bare = S.shield("G" if not horde else "I", bare=True)
    out = done(s); pad = Image.new('RGBA', out.size, (0, 0, 0, 0)); pad.paste(bare, (round((OX - S.CX) * K), round((OY - S.CY) * K))); out.alpha_composite(pad)
    return out

if __name__ == "__main__":
    shot, clean, spots, s = scene(sys.argv[1]); OUT = sys.argv[2]; ground, Q, k, w, h = S.ground(clean, s)
    side = {False: "Alliance", True: "Horde"}
    T5 = {hd: {c: banner(c, hd) for c in FILL} for hd in side}; T6 = {hd: {c: onepiece(c, hd) for c in list(FILL) + [CITY]} for hd in side}
    SH = {hd: S.fit(S.shield("I" if hd else "G"), w, h) for hd in side}
    def beside(x, y): return next((i for i, (qx, qy, _) in enumerate(Q) if abs(x - 37 - (qx + S.CX * k)) < 14 and abs(y - 12 - (qy + S.CY * k)) < 14), None)
    def paste(p, im, x, y, gray):
        if gray: im.putalpha(im.getchannel('A').point(lambda v: int(v * .65)))
        p.alpha_composite(im, (int(round(x - im.width / 2)), int(round(y - im.height / 2))))
    def put(n, hd):
        p = ground.copy(); base = round(32 * S.U); zone = {}
        for x, y, c, _ in spots:
            i = beside(x, y)
            if i is not None: zone[i] = c
            if n == 6 and i is not None: continue
            px = base if c != GRAY else round(base * .8); paste(p, S.fit(T5[hd][c], px, px), x + (7 if i is not None else 0), y, c == GRAY)
        for i, (x, y, nums) in enumerate(Q):
            if n == 5: p.alpha_composite(SH[hd], (int(round(x)), int(round(y))))
            else: p.alpha_composite(S.fit(T6[hd][zone.get(i, CITY)], round(BW * k), round(BH * k)), (int(round(x + (S.CX - OX) * k)), max(0, int(round(y + (S.CY - OY) * k)))))
            S.numbers(p, int(round(x)), int(round(y)), k, nums)
        return p.convert('RGB')
    M = {(n, hd): put(n, hd) for n in (5, 6) for hd in side}; G = 16; bgc = (11, 14, 22); gold = (255, 176, 0); nm = {5: "5  War banner", 6: "6  All in one"}
    g = 210; gh6 = round(g * BH / BW); f = ImageFont.truetype(FONT, 32); B = Image.new('RGB', (8 * g + 10 * G, g + gh6 + 2 * 62 + G), bgc); d = ImageDraw.Draw(B)
    bg0 = ground.crop((int(400 * s), int(660 * s), int(400 * s) + 40, int(660 * s) + 40))
    for r, n in enumerate((5, 6)):
        y, gh = (0, g) if n == 5 else (g + 62, gh6)
        for j, hd in enumerate((False, True)):
            x0 = G + j * (4 * (g + G) + G); d.text((x0, y + 12), nm[n] + ", " + side[hd], font=f, fill=gold)
            for i, c in enumerate(FILL):
                bg = bg0.resize((g, gh)); bg.alpha_composite(S.fit((T5 if n == 5 else T6)[hd][c], g, gh))
                if n == 6: kk = g / BW; S.numbers(bg, (OX - S.CX) * kk, (OY - S.CY) * kk, kk, (1, 5, 3))
                B.paste(bg.convert('RGB'), (x0 + i * (g + G), y + 56))
    B.save(os.path.join(OUT, 'war_banners_close_up.png'))
    def sheet(box, z, cells, cols, name):
        bx = [int(v * s) for v in box]; bw, bh = int((bx[2] - bx[0]) * z), int((bx[3] - bx[1]) * z); f = ImageFont.truetype(FONT, 26); rows = -(-len(cells) // cols)
        I = Image.new('RGB', (cols * bw + (cols + 1) * G, rows * (bh + 56) + G), bgc); d = ImageDraw.Draw(I)
        for i, (n, im) in enumerate(cells):
            x, y = G + (i % cols) * (bw + G), (i // cols) * (bh + 56); d.text((x, y + 12), n, font=f, fill=gold); im = im.crop(bx); I.paste(im if z == 1 else im.resize((bw, bh), Image.LANCZOS), (x, y + 52))
        I.save(os.path.join(OUT, name))
    cells = [(nm[n] + ", " + side[hd], M[n, hd]) for n in (5, 6) for hd in (False, True)]
    sheet((232, 262, 672, 918), 1, cells, 4, 'war_banners_actual_size.png'); sheet((380, 580, 610, 890), 3, cells, 2, 'war_banners_map_zoom.png')
