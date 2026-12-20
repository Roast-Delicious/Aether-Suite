# Moonlight on bright ground (user Dec 19 22:03, clip 22-02-40, Darnassus at
# night: "moonglow disappears in front of some backgrounds"). The moon's
# glow and beams are added light (ADD): over bright purple bark, gray mist
# or a lit sky there's little left to brighten, and tonight's 35% dimming
# made it fainter still. Drawn over three frames of the clip as they are
# (today's faint glow left in), each option adding what it would add.
#   Now   as in game (Skins 1.26.0)
#   N1    Deeper sky: a wider, darker night-sky shadow (BLEND navy) behind the
#         moonlight, so the added light has dark to show against
#   N2    Moon mist: part of the moonlight painted on (BLEND pale silver)
#         instead of added: the glow and beams show on any ground
#   N3    Both: a thin shadow at the ring, then the silver mist beyond it
# Usage: python3 -I minimap_moon_backing.py out.png
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/aether-suite/'
OUT_M = sys.argv[1]
sys.argv = ['x', R + 'refs/minimap_night_gray_src.png', '/dev/null']
exec(open(R + 'mock/minimap_twilight.py').read().split("T3 = OPTS[3][1]")[0])
CX, CY = 2134.0 - X0, 209.0 - Y0
ang = np.arctan2(-(yy - CY), xx - CX)
MOONC = np.array([0.84, 0.91, 1.0])
beams = sum(place(art('mm_beams_soft_%d' % k), 2.0, 1.0, r) * e for k, r, e in ((1, 0.4, 0.9), (2, 2.5, 0.6), (3, 4.6, 0.8))) * outm
halo2 = place(art('mm_night_halo'), 2.2, 1.35)
def opt(fr, kind):
    img = fr.copy()
    if kind in ('N1', 'N3'):
        # wider by a softer falloff of the same art (no new edge)
        h = (np.clip(halo ** 0.6 * 1.5, 0, 0.8) if kind == 'N1' else np.clip(halo * 0.9, 0, 1)) * vis * outside
        img = img * (1 - h[..., None]) + NAVY * h[..., None]
    if kind in ('N2', 'N3'):
        m = np.clip(cnight * 0.22 + beams * 0.20, 0, 1) * vis * outside
        img = img * (1 - m[..., None]) + MOONC * 255 * m[..., None]
        img = img + 255 * (cnight * 0.04 + beams * 0.10)[..., None] * MOONC * vis[..., None] * outside[..., None]
    return np.clip(img * (1 - btn[..., None]) + fr * btn[..., None], 0, 255)
font = ImageFont.truetype(R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf', 19)
rows = []
for src in ('purple', 'gray', 'sky'):
    full = np.asarray(Image.open(R + 'refs/minimap_night_%s_src.png' % src).convert('RGB')).astype(np.float32)
    fr = full[Y0:Y0 + SH_, X0:X0 + SW_]
    tiles = []
    for name, kind in (('Now', None), ('N1 Deeper sky', 'N1'), ('N2 Moon mist (my pick)', 'N2'), ('N3 Shadow + mist', 'N3')):
        tl = Image.fromarray((fr if kind is None else opt(fr, kind)).astype(np.uint8))
        d = ImageDraw.Draw(tl); d.rectangle((0, 0, SW_, 27), fill=(8, 16, 34)); d.text((8, 3), name, font=font, fill=(255, 176, 0))
        tiles.append(np.asarray(tl))
    rows.append(np.concatenate([np.pad(t, ((0, 0), (0, 6), (0, 0))) for t in tiles], 1))
sheet = np.concatenate([np.pad(r_, ((0, 6), (0, 0), (0, 0))) for r_ in rows], 0)
Image.fromarray(sheet.astype(np.uint8)).save(OUT_M)
