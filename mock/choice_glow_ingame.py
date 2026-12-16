# The chosen button as built (AetherHub_ChoiceGlow): lit, brighter gold lettering,
# the cast_head glow stretched behind the text (ADD, gold, alpha 1). 3x.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = 3
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
F = ImageFont.truetype(FD + 'SemiBold.ttf', int(12.6 * K))
NAVY = np.array((18, 43, 82)); EDGE = np.array((77, 166, 255)); BG = (11, 13, 18)
head = np.array(Image.open('/home/claude/aether-suite/AetherHub/Media/cast_head.tga'))[..., 3]
def btn(name, on):
    w, h = 84 * K, 22 * K
    im = Image.new('RGB', (w + 40, h + 40), BG); d = ImageDraw.Draw(im)
    fill = NAVY + (EDGE - NAVY) * 0.3 if on else NAVY
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=K * 2, fill=tuple(int(c) for c in fill), outline=tuple(EDGE), width=K)
    tw = d.textlength(name, font=F)
    a = np.array(im).astype(np.float32)
    if on:
        gw, gh = int(min(tw + 26 * K, w + 6 * K)), h + 4 * K
        g = np.array(Image.fromarray(head).resize((gw, gh), Image.BILINEAR)).astype(np.float32) / 255 * 1.0
        x0, y0 = 20 + w // 2 - gw // 2, 20 + h // 2 - gh // 2
        a[y0:y0 + gh, x0:x0 + gw] += g[..., None] * np.array((255, 189, 51))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    c = (20 + w / 2, 20 + h / 2)
    d.text((c[0] + K, c[1] + K), name, font=F, anchor='mm', fill=(0, 0, 0))
    d.text(c, name, font=F, anchor='mm', fill=(255, 227, 140) if on else (255, 176, 0))
    return im
row = [btn(n, n == "Drifting") for n in ("Drifting", "Still", "Off")]
out = Image.new('RGB', (sum(r.width for r in row), row[0].height), BG); x = 0
for r in row: out.paste(r, (x, 0)); x += r.width
out.save('/home/claude/mk/choice_glow_ingame.png')
