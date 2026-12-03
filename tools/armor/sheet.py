import sys; sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import figs, numpy as np, pickle, os
from PIL import Image, ImageDraw, ImageFont
RACES = [('Troll', 'troll'), ('Orc', 'orc'), ('Undead', 'scourge'), ('Tauren', 'tauren'), ('Human', 'human'), ('Dwarf', 'dwarf'), ('Night Elf', 'nightelf'), ('Gnome', 'gnome'), ('Skyborne', 'skyborne')]
def path(k, sx):
    for p in (f'{k}{sx}_hd.glb', f'{k}{sx}.glb'):
        if os.path.exists(p): return p
CACHE = {}
for name, k in RACES:
    for sx in ('male', 'female'):
        fn = f'/tmp/fig_{k}{sx}.pkl'
        if not os.path.exists(fn): pickle.dump(figs.build(path(k, sx)), open(fn, 'wb'))
        CACHE[(k, sx)] = pickle.load(open(fn, 'rb'))
ok = {k: 90 for k in ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands', 'mainhand', 'offhand', 'ranged']}
PCT = dict(ok, shoulders=0, chest=18, legs=12, ranged=0, hands=40, mainhand=20, feet=45)
FB = figs.d4.FB; font = ImageFont.truetype(FB, 16); small = ImageFont.truetype(FB, 15)
TW, TH = 180, 238
def frame(t, pct=PCT):
    sheet = Image.new('RGB', (TW * 9 + 20, TH * 2 + 80), (12, 13, 17)); d = ImageDraw.Draw(sheet)
    d.text((10, 6), 'Every race and sex, from your exports. Example damage: broken shoulders and bow; damaged chest, legs, sword; worn gloves and boots.', font=small, fill=(220, 222, 230))
    for c, (name, k) in enumerate(RACES):
        for r, sx in enumerate(('male', 'female')):
            figs.use(*CACHE[(k, sx)]); im = figs.render(t, pct)
            im = im.crop((0, 4 * figs.S, figs.Wp, figs.Hp)).resize((TW - 6, round((TW - 6) * (figs.Hp - 4 * figs.S) / figs.Wp)), Image.LANCZOS)
            tile = Image.new('RGBA', (TW - 6, TH - 26), (16, 18, 24, 255)); tile.alpha_composite(im, (0, TH - 26 - im.height))
            x, y = 10 + c * TW, 30 + r * (TH + 10); sheet.paste(tile.convert('RGB'), (x, y))
            lab = f'{name} {"M" if sx == "male" else "F"}'; w = d.textlength(lab, font=font); d.text((x + (TW - 6 - w) / 2, y + TH - 24), lab, font=font, fill=(235, 236, 240))
    return sheet
if __name__ == '__main__':
    frame(0.2).save('/tmp/all18.png'); print('ok')
