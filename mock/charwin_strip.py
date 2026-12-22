# The gray strip above the character (user Dec 22 07:54: "anything we can do
# about the gray area above my character's head in the character window?").
# It is Blizzard's PaperDollFrame.TopBackgroundStripHost: TopBackgroundStrip
# (Interface\FrameGeneral\UI-Background-Rock, tiled) and its bottom edge
# (_UI-Frame-InnerTopTile), behind "Level 34 Hunter". Options, on the user's
# screenshot (mock/ref/shot_1222_0754_charwin.png, 2560 x 1600).
#   python3 mock/charwin_strip.py <outdir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf')
shot = np.asarray(Image.open(os.path.join(HERE, 'ref', 'shot_1222_0754_charwin.png')).convert('RGB')).astype(np.float32)
X0, X1, Y0, Y1, E1 = 24, 619, 207, 254, 259          # the strip; its bottom edge runs to E1
ROCK = np.array([52, 48, 43], np.float32)
GOLD = np.array([245, 176, 0], np.float32)
NAVY = np.array([19, 40, 74], np.float32)
BODY = np.array([3, 3, 3], np.float32)               # the model scene's black just below


def strip(kind):
    im = shot.copy()
    band = im[Y0:Y1, X0:X1]
    rows = Y1 - Y0
    t = np.linspace(0, 1, rows)[:, None, None]
    if kind == 'A':   # navy, like the title strip, with its gold hairline
        new = np.broadcast_to(NAVY, band.shape)
    elif kind == 'B': # gone: the character's dark scene runs up to the title strip
        new = np.broadcast_to(BODY, band.shape)
    else:             # C: navy at the top fading into the scene
        new = NAVY * (1 - t) + BODY * t
        new = np.broadcast_to(new, band.shape)
    # keep the level text: carry each pixel's difference from the rock over
    keep = band - ROCK
    keep[np.abs(keep).max(-1) < 14] = 0               # the rock's own grain goes
    # only the rock and the level text change (the portrait crest overlaps the strip's left end)
    rock = np.abs(band - ROCK).max(-1) < 14
    xs = np.arange(X0, X1)[None, :]
    textbox = (xs >= 200) & (xs <= 420)
    m = (rock | np.broadcast_to(textbox, rock.shape))[..., None]
    im[Y0:Y1, X0:X1] = np.where(m, np.clip(new + keep, 0, 255), band)
    # the bottom edge
    PX = 112                                          # clear of the portrait crest
    im[Y1:E1, PX:X1] = BODY
    if kind == 'A':
        im[Y1:Y1 + 1, PX + 6:X1 - 6] = NAVY * 0.5 + GOLD * 0.5
    return Image.fromarray(im.astype(np.uint8))


NAMES = {'now': 'Now: Blizzard\'s gray rock strip', 'A': 'A  Navy, like the title strip, gold hairline',
         'B': 'B  Gone: the dark scene runs up to the title', 'C': 'C  Navy fading into the scene'}
CROP = (0, 150, 660, 440)
f = ImageFont.truetype(FONT, 22)
tiles = []
for k in ('now', 'A', 'B', 'C'):
    im = Image.fromarray(shot.astype(np.uint8)) if k == 'now' else strip(k)
    z = im.crop(CROP).resize(((CROP[2] - CROP[0]) * 2, (CROP[3] - CROP[1]) * 2), Image.LANCZOS)
    a = im.crop((0, 150, 960, 880))
    a.thumbnail((480, 365))
    t = Image.new('RGB', (z.width + a.width + 20, max(z.height, a.height) + 40), (14, 16, 20))
    ImageDraw.Draw(t).text((10, 8), NAMES[k], font=f, fill=(250, 214, 110))
    t.paste(z, (0, 40)); t.paste(a, (z.width + 20, 40))
    tiles.append(t)
sheet = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles)), (14, 16, 20))
y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height
sheet.save(os.path.join(OUT, 'charwin_strip.png'))
print('ok', sheet.size)
