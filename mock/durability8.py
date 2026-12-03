# Armor display, round 10 (user Dec 2 17:43-17:44: calmer flames, each piece's
# outline readable, worn pieces just glow, "keep the flames contained within
# the borders"). Damaged and broken pieces burn inside their own shape only:
# no flames, glow or embers outside it. Every lit piece is outlined dark with
# a fine bright line just inside, drawn over the fire. Worn pieces glow a
# steady soft gold. The loop is four times as long (8 s), so the flames drift slowly (user 17:44 "slow them down").
import importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('d7', R + 'mock/durability7.py'); d7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d7)
d6, d4 = d7.d6, d7.d6.d4
src = d7.src
def rep(a, b):
    global src
    assert a in src, a; src = src.replace(a, b)
rep('add(cv2.GaussianBlur(lit, (0, 0), 2.5 * S) * 0.9 * (0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)), FIELD)', 'pass')
rep('add(np.clip(fire2 * 1.6, 0, 1), FIELD * (1 - heat[..., None] * 0.3) + (0.55 * FIELD + 0.45 * 255) * heat[..., None] * 0.3)', 'pass')
rep('add(np.asarray(el, np.float32) / 255 * (WT > 0.3), FIELD * 0.6 + 100)', 'pass')
rep("if cnd != 'broken': continue", 'continue')                                 # no shards round broken pieces
rep('over(edge * 0.9, STEELC[None, None] * (1 - WT[..., None]) + FIELD * WT[..., None])', 'over(edge * 0.9, STEELC[None, None] + 0 * WT[..., None])')
# worn: a steady soft glow; damaged/broken: the flame fill, calmer contrast
rep('fl = np.clip(0.40 + 0.6 * _fn + 0.25 * n2 + 0.35 * _g - 0.15, 0, 1)',
    'fl = np.clip(0.40 + 0.42 * _fn + 0.15 * n2 + 0.3 * _g - 0.12, 0, 1) if w_ >= 1 else np.full((Hp, Wp), 0.5 + 0.06 * math.sin(2 * math.pi * t), np.float32)')
rep('over(rim * w_ * pulse, 0.7 * c + 0.3 * 255)',
    '_k1 = np.ones((int(0.55 * S) * 2 + 1,) * 2, np.uint8); _k2 = np.ones((int(0.85 * S) * 2 + 1,) * 2, np.uint8)\n'
    '        _in1 = cv2.erode(m, _k1)\n'
    '        if _in1.sum() < 0.35 * m.sum(): over(m * (0.85 + 0.15 * pulse), 0.8 * c + 0.2 * 255)   # thin pieces (bow, blades): solid, no dark ring\n'
    '        else: over(np.clip(m - _in1, 0, 1), (8, 9, 12)); over(np.clip(_in1 - cv2.erode(m, _k2), 0, 1) * 0.9, 0.55 * c + 0.45 * 255)')
exec(src, d4.__dict__); render = d4.render
if __name__ == '__main__':
    ok = {k: 90 for _, k in d6.SLOTS}
    pct = dict(ok, shoulders=0, chest=18, legs=12, ranged=0, hands=40, mainhand=20, feet=45)
    CARD = d6.card(pct); du, CW, CH, PAD, S, Wp, Hp = d4.du, d4.CW, d4.CH, d4.PAD, d4.S, d4.Wp, d4.Hp
    small = ImageFont.truetype(d4.FB, 15); frames = []
    for i in range(96):
        t = i / 96
        fig = render(t, pct)
        big = fig.crop((PAD * S - 60, 0, Wp - PAD * S + 60, Hp - 4 * S)).resize((390, 520), Image.LANCZOS)
        g = du.BASE.copy(); spr = fig.resize((round(CW * 1.2), round(CH * 1.2)), Image.LANCZOS)
        g.alpha_composite(spr, (154 - round(PAD * 1.2), 140 - spr.height + round(PAD * 1.2)))
        gz = g.convert('RGB'); z = gz.crop((90, 0, 420, 205)).resize((660, 410), Image.LANCZOS)
        sheet = Image.new('RGB', (390 + 20 + 660 + 20 + CARD.width + 20, 560), (12, 13, 17))
        tl = Image.new('RGBA', big.size, (16, 18, 24, 255)); tl.alpha_composite(big); sheet.paste(tl.convert('RGB'), (10, 34))
        sheet.paste(z, (420, 34))
        sheet.paste(Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (1100, 34))
        d = ImageDraw.Draw(sheet)
        d.text((10, 8), 'Close up', font=small, fill=(220, 222, 230)); d.text((420, 8), 'In game, 2x', font=small, fill=(220, 222, 230))
        d.text((1100, 8), 'Hover card', font=small, fill=(220, 222, 230))
        frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_contained.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[20].save('/tmp/d8.png'); print(frames[0].size)
