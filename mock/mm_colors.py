# Minimap ring color options (user, Nov 30 17:01: "not crazy about how the
# mini map looks ... give me some different color options"). Repaints the
# ring on the user's screenshot and recolors the blue button rims and pills.
import sys, math
import numpy as np
from PIL import Image, ImageDraw
SRC = sys.argv[1]
base = Image.open(SRC).convert('RGB')
A = np.asarray(base).astype(float)
H, W = A.shape[:2]
CX, CY, RIN, ROUT = 192.0, 211.5, 148.6, 159.6        # ring band (measured)
BLUE = np.array([77, 166, 255.]); NAVY = np.array([19, 40, 74.]); GOLD = np.array([255, 176, 0.])
BUTTONS = [(85, 103), (298, 103), (80.5, 317.5)]     # magnifier, sun, logo (measured; disc + rim r ~20)

yy, xx = np.mgrid[0:H, 0:W]
rr = np.hypot(xx - CX, yy - CY)
inbtn = np.zeros((H, W), bool)
for bx, by in BUTTONS: inbtn |= np.hypot(xx - bx, yy - by) <= 20.5
gold = (np.abs(A - GOLD).sum(-1) < 140) & (A[..., 0] > 150)          # chevrons and the logo
mx = A.max(-1); mn = A.min(-1)
sat = (mx - mn) / np.maximum(mx, 1)
hue_blue = (A[..., 2] > A[..., 1]) & (A[..., 1] > A[..., 0]) & (sat > 0.45)
ui = (rr >= RIN - 1) | inbtn | (yy > 385)              # outside the map itself
bluish = hue_blue & ui & ~gold & ~(((rr >= RIN - 2.5) & (rr <= ROUT + 2.5)) & ~inbtn)   # not the ring itself
navyish = (np.abs(A - NAVY).sum(-1) < 30) & (inbtn | (yy > 385))

def ring_alpha(r0, r1, ss=4):
    """anti-aliased annulus coverage r0..r1"""
    sub = np.zeros((H, W))
    for i in range(ss):
        for j in range(ss):
            r = np.hypot(xx + (i + .5) / ss - .5 - CX, yy + (j + .5) / ss - .5 - CY)
            sub += (r >= r0) & (r <= r1)
    return sub / (ss * ss)

def render(ring, lines=(), rim=BLUE, navy=NAVY, chev=GOLD, band=(RIN, ROUT)):
    out = A.copy()
    # 1. old ring out: fill the old band with what lies just outside/inside it
    old = ring_alpha(RIN - 1.2, ROUT + 1.2) * (~inbtn) * (~gold)
    # the world just outside the ring at the same angle (r = ROUT + 4)
    ang = np.arctan2(yy - CY, xx - CX)
    ox = np.clip((CX + (ROUT + 4) * np.cos(ang)).round().astype(int), 0, W - 1)
    oy = np.clip((CY + (ROUT + 4) * np.sin(ang)).round().astype(int), 0, H - 1)
    ix = np.clip((CX + (RIN - 4) * np.cos(ang)).round().astype(int), 0, W - 1)
    iy = np.clip((CY + (RIN - 4) * np.sin(ang)).round().astype(int), 0, H - 1)
    t = np.clip((rr - RIN) / (ROUT - RIN), 0, 1)[..., None]
    o_, i_ = A[oy, ox], A[iy, ix]
    og = (gold[oy, ox])[..., None]                     # a chevron just outside: use the inside
    o_ = np.where(og, i_, o_)
    fill = i_ * (1 - t) + o_ * t
    out = out * (1 - old[..., None]) + fill * old[..., None]
    # 2. new ring and its hairlines (under the buttons and chevrons)
    keep = (~inbtn) & (~gold)
    if ring is not None:
        a = ring_alpha(*band) * keep
        out = out * (1 - a[..., None]) + np.array(ring, float) * a[..., None]
    for (r0, r1, c) in lines:
        a = ring_alpha(r0, r1) * keep
        out = out * (1 - a[..., None]) + np.array(c, float) * a[..., None]
    # 3. blue rims (buttons, pills) -> rim color; navy fills -> navy; gold -> chev
    k = np.clip((A.sum(-1) / BLUE.sum()), 0, 1.3)[..., None]
    out = np.where(bluish[..., None], np.clip(np.array(rim, float) * k, 0, 255), out)
    out = np.where(navyish[..., None], np.array(navy, float) + (A - NAVY), out)
    if not np.array_equal(np.array(chev, float), GOLD):
        kg = np.clip(A[..., 0] / 255, 0, 1)[..., None]
        out = np.where((gold & (rr > RIN))[..., None], np.array(chev, float) * kg, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

NAVY2 = (24, 48, 92)
OPTS = {
    'today': None,
    'A': dict(ring=NAVY2, lines=[(ROUT - 1.4, ROUT, GOLD), (RIN, RIN + 1.4, GOLD)], rim=GOLD),
    'B': dict(ring=(18, 21, 28), lines=[(RIN, RIN + 1.6, BLUE)], rim=BLUE),
    'C': dict(ring=(74, 112, 150), band=(RIN + 2, ROUT - 1), rim=(110, 150, 190)),
    'D': dict(ring=GOLD, band=(ROUT - 3.2, ROUT), rim=GOLD),
    'E': dict(ring=NAVY2, lines=[(ROUT - 1.6, ROUT, BLUE), (RIN, RIN + 1.2, (52, 104, 160))], rim=BLUE),
}
NAMES = {'today': 'Today', 'A': 'A  Navy, gold edges', 'B': 'B  Midnight', 'C': 'C  Soft steel',
         'D': 'D  Gold hairline', 'E': 'E  Navy, blue edges'}
if __name__ == '__main__':
    from PIL import ImageFont
    f = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 30)
    ims = {}
    for k, o in OPTS.items():
        ims[k] = base if o is None else render(**o)
        ims[k].save(f'out_mm_{k}.png')
    # 3 x 2 sheet at 2x
    w, h = W * 2, H * 2; L = 48
    sheet = Image.new('RGB', (w * 3, (h + L) * 2), (10, 12, 18)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(OPTS):
        x, y = (i % 3) * w, (i // 3) * (h + L)
        sheet.paste(ims[k].resize((w, h), Image.LANCZOS), (x, y + L))
        d.text((x + 14, y + 8), NAMES[k], font=f, fill=(255, 176, 0))
    sheet.save('out_mm_compare.png')
    # actual size, side by side
    row = Image.new('RGB', (W * 6, H + 30), (10, 12, 18)); d = ImageDraw.Draw(row)
    f2 = ImageFont.truetype('../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', 18)
    for i, k in enumerate(OPTS):
        row.paste(ims[k], (i * W, 30)); d.text((i * W + 8, 4), NAMES[k], font=f2, fill=(255, 176, 0))
    row.save('out_mm_actual.png')
    print('ok')
