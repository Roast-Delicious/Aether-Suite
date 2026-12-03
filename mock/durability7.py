# Armor display, round 9 (user Dec 2 17:39: "can the whole item be on fire
# instead of just the outline? Show me one example where you have multiple
# pieces damaged or destroyed"). Same figure as round 8 (durability6); a lit
# piece now burns across its whole surface: rising flame noise fills it, dark
# embers of its color at the bottom, a hot near-white core where the flame
# is brightest, and the rim on top.
import importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/Aether-Suite/'
spec = importlib.util.spec_from_file_location('d6', R + 'mock/durability6.py'); d6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d6)
d4 = d6.d4
FILL = '''_ys = np.where(m.max(axis=1) > 0.5)[0]; _yt, _yb = (_ys.min(), _ys.max()) if len(_ys) else (0, Hp)
        _g = np.clip((yy - _yt) / max(1, _yb - _yt), 0, 1)                 # 0 at the piece's top, 1 at its base
        _fn = N1[((yy * 0.33 + t * N1.shape[0]) % N1.shape[0]).astype(int), xx.astype(int)]   # tall tongues, rising
        fl = np.clip(0.40 + 0.6 * _fn + 0.25 * n2 + 0.35 * _g - 0.15, 0, 1)
        dark = c * 0.28; core = np.clip(c + np.array([20., 0.25 * (255 - c[1]), 0.1 * (255 - c[2])]), 0, 255)
        f3 = fl[..., None]
        fillc = np.where(f3 < 0.6, dark + (c - dark) * (f3 / 0.6), c + (core - c) * np.clip((f3 - 0.6) / 0.4, 0, 1))
        over(cv2.erode(m, np.ones((3, 3), np.uint8)) * (0.6 + 0.38 * w_), fillc)'''
src = d6.src.replace('over(m * 0.28 * w_ * pulse, c * 0.6)', FILL)
assert FILL in src
exec(src, d4.__dict__); render = d4.render
if __name__ == '__main__':
    ok = {k: 90 for _, k in d6.SLOTS}
    pct = dict(ok, shoulders=0, chest=18, legs=12, ranged=0, hands=40, mainhand=20, feet=45)
    CARD = d6.card(pct); du, CW, CH, PAD, S, Wp, Hp = d4.du, d4.CW, d4.CH, d4.PAD, d4.S, d4.Wp, d4.Hp
    small = ImageFont.truetype(d4.FB, 15); frames = []
    for i in range(24):
        t = i / 24
        fig = render(t, pct)
        big = fig.crop((PAD * S - 60, 0, Wp - PAD * S + 60, Hp - 4 * S)).resize((390, 520), Image.LANCZOS)
        g = du.BASE.copy(); spr = fig.resize((round(CW * 1.2), round(CH * 1.2)), Image.LANCZOS)
        g.alpha_composite(spr, (154 - round(PAD * 1.2), 140 - spr.height + round(PAD * 1.2)))
        gz = g.convert('RGB'); z = gz.crop((90, 0, 420, 205)).resize((660, 410), Image.LANCZOS)
        sheet = Image.new('RGB', (390 + 20 + 660 + 20 + CARD.width + 20, 560), (12, 13, 17))
        tl = Image.new('RGBA', big.size, (16, 18, 24, 255)); tl.alpha_composite(big); sheet.paste(tl.convert('RGB'), (10, 34))
        sheet.paste(z, (420, 34)); sheet.paste(gz.crop((120, 40, 440, 190)), (420, 34 + 410 + 4)) if False else None
        sheet.paste(Image.alpha_composite(Image.new('RGBA', CARD.size, (12, 13, 17, 255)), CARD).convert('RGB'), (420 + 660 + 20, 34))
        d = ImageDraw.Draw(sheet)
        d.text((10, 8), 'Close up', font=small, fill=(220, 222, 230)); d.text((420, 8), 'In game, 2x', font=small, fill=(220, 222, 230))
        d.text((1100, 8), 'Hover card', font=small, fill=(220, 222, 230))
        frames.append(sheet)
    frames[0].save(R + 'mock/out_durability_burning.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
    frames[5].save('/tmp/d7.png'); print(frames[0].size)
