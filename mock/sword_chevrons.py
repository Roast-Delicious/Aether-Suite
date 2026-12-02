# The gold flame sword in place of the remaining chevrons (user Dec 1 20:04):
# the window chevron (top edge of Blizzard/Aether windows; on the user's Map &
# Quest Log shot) and the XP bar's bottom chevron (under the gold mark).
import numpy as np, importlib.util
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('fs', R + 'mock/flame_sword.py'); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
SIL0, CORE0 = fs.SIL.copy(), fs.CORE.copy()
def sword(t, scale, up=False):
    fs.SIL, fs.CORE = (SIL0[::-1].copy(), CORE0[::-1].copy()) if up else (SIL0, CORE0)
    return fs.frame(t, (round(fs.SW * scale), round(fs.SH * scale)))
# silhouette rows inside the 66-px frame: pommel top 6, tip 56 (down); up: tip 10, pommel bottom 60
def patch(a, box, dx):
    x0, x1, y0, y1 = box; f = a.astype(float)
    pt = f[y0:y1, x0 + dx:x1 + dx]; ds = f[y0:y1, x0:x1]
    w = np.ones(x1 - x0); r = np.linspace(0, 1, 5); w[:5] = r; w[-5:] = r[::-1]
    f[y0:y1, x0:x1] = pt * w[None, :, None] + ds * (1 - w[None, :, None]); return f.astype(np.uint8)
win = np.asarray(Image.open(R + 'refs/map_window_src.png').convert('RGB')).copy()
win = patch(win, (778, 817, 8, 36), -45)                 # window chevron gone (edge line kept)
PAD = 24   # room above the window's top (the shot starts just above it)
win = np.concatenate([win[:PAD][::-1], win], axis=0)
WIN = Image.fromarray(win).convert('RGBA'); WCX, EDGE = 797, 31 + PAD
xp = np.asarray(Image.open(R + 'mock/out_xp_pct_A_full.png').convert('RGB')).copy()   # the bar as built: 34% on top
xp = patch(xp, (890, 914, 320, 336), -40)                # XP bar's bottom chevron gone
XP = Image.fromarray(xp).convert('RGBA'); XCX, XBOT = 901.5, 320
def window(t, up):
    s = 0.6
    spr = sword(t, s, up)
    if up:   # standing on the edge: pommel bottom (60 of 66) on the edge
        y = EDGE - 1 - round(60 * s)
    else:    # hanging over the edge: tip (56 of 66) touching the edge
        y = EDGE - round(56 * s)
    return fs.add(WIN, spr, int(round(WCX - spr.width / 2)), y).convert('RGB')
def xpbar(t):
    s = 0.42
    spr = sword(t, s, True)
    return fs.add(XP, spr, int(round(XCX - spr.width / 2)), XBOT + 2 - round(10 * s)).convert('RGB')
labels = [('A  Window: sword hanging over the edge, pointing down', lambda t: window(t, False), (700, 0, 900, 60 + 24)),
          ('B  Window: sword standing on the edge, pointing up', lambda t: window(t, True), (700, 0, 900, 60 + 24)),
          ('C  XP bar: small sword under the gold mark, pointing up at it', xpbar, (800, 270, 1000, 345))]
font = ImageFont.truetype(FB, 16)
frames = []
for i in range(24):
    t = i / 24; tiles = []
    for lab, fn, crop in labels:
        c = fn(t).crop(crop); z = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
        tl = Image.new('RGB', (c.width + z.width + 30, max(z.height, c.height) + 36), (20, 22, 28))
        tl.paste(c, (10, 30)); tl.paste(z, (c.width + 20, 30))
        ImageDraw.Draw(tl).text((10, 6), lab + '   (actual size, then 4x)', font=font, fill=(230, 230, 235))
        tiles.append(tl)
    W = max(t_.width for t_ in tiles); H = sum(t_.height for t_ in tiles) + 20
    sh = Image.new('RGB', (W, H), (10, 10, 12)); y = 0
    for t_ in tiles: sh.paste(t_, (0, y)); y += t_.height + 10
    frames.append(sh)
frames[0].save(R + 'mock/out_sword_chevrons.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[5].save('/tmp/swc.png'); print('done')

# the whole window (user Dec 1 20:58): A and B at actual size, each with a 4x
# close-up of the top edge pasted in the top-right corner
def whole(up):
    out = []
    for i in range(24):
        im = window(i / 24, up)
        z = im.crop((717, 0, 877, 70)).resize((640, 280), Image.LANCZOS)
        cv = Image.new('RGB', (im.width, im.height + 320), (20, 22, 28))
        cv.paste(im, (0, 0)); cv.paste(z, ((im.width - 640) // 2, im.height + 30))
        ImageDraw.Draw(cv).text(((im.width - 640) // 2, im.height + 8), ('B  standing on the edge, pointing up' if up else 'A  hanging over the edge, pointing down') + '   (the top edge at 4x)', font=font, fill=(230, 230, 235))
        out.append(cv.convert('P', palette=Image.ADAPTIVE, colors=255))
    name = R + 'mock/out_window_sword_%s.gif' % ('B' if up else 'A')
    out[0].save(name, save_all=True, append_images=out[1:], duration=83, loop=0)
    out[5].convert('RGB').save('/tmp/win_%s.png' % ('B' if up else 'A'))
whole(False); whole(True); print('windows done')
