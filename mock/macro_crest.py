# Macro window crest options (user Dec 7 04:58: "missing icon").
# Usage: python3 -I macro_crest.py <shot.png> <outdir>
import sys, math
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
GOLD = (255, 176, 0); W, K = 255, 0

def slash(d, n):                     # A: a bold slash command "/"
    w = n * .17
    d.polygon([(n*.60, n*.12), (n*.60 + w, n*.12), (n*.40 + w*0 + n*.0, n*.88), (n*.40 - w, n*.88)], fill=W)

def scroll(d, n):                    # B: a rolled scroll, text lines
    d.rounded_rectangle([n*.22, n*.20, n*.78, n*.80], radius=n*.04, fill=W)
    for y in (.20, .80):
        d.ellipse([n*.14, n*(y-.07), n*.86, n*(y+.07)], fill=W)
        d.ellipse([n*.18, n*(y-.035), n*.82, n*(y+.035)], fill=K)
        d.rectangle([n*.18, n*(y-.01), n*.82, n*(y+.01)], fill=W)
    for y in (.34, .44, .54, .64):
        d.rectangle([n*.31, n*y, n*(.69 if y != .64 else .55), n*(y+.035)], fill=K)

def cog(d, n):                       # C: a cog
    c, r1, r2 = n/2, n*.30, n*.40
    for k in range(8):
        a = k * math.pi / 4
        pts = []
        for da, r in ((-.17, r1), (-.12, r2), (.12, r2), (.17, r1)):
            pts.append((c + r*math.cos(a+da), c + r*math.sin(a+da)))
        d.polygon(pts, fill=W)
    d.ellipse([c-r1, c-r1, c+r1, c+r1], fill=W)
    d.ellipse([c-n*.13, c-n*.13, c+n*.13, c+n*.13], fill=K)

def keycap(d, n):                    # D: a key with a spark (one key, many actions)
    d.rounded_rectangle([n*.16, n*.20, n*.84, n*.82], radius=n*.10, fill=W)
    d.rounded_rectangle([n*.24, n*.26, n*.76, n*.68], radius=n*.07, fill=K)
    d.polygon([(n*.54, n*.30), (n*.38, n*.50), (n*.49, n*.50), (n*.44, n*.65), (n*.62, n*.43), (n*.51, n*.43)], fill=W)

def drawn(fn, size=256):
    N = size * 4; a = Image.new('L', (N, N), 0); fn(ImageDraw.Draw(a), N)
    a = a.resize((size, size), Image.LANCZOS)
    g = Image.new('RGBA', (size, size), GOLD + (0,)); g.putalpha(a); return g

OPTS = [("A  Slash", slash), ("B  Scroll", scroll), ("C  Cog", cog), ("D  Key", keycap)]
shot = Image.open(src).convert('RGBA')
CX, CY, R = 60, 98, 58                       # the empty crest
GL = int(R * 2 * 0.60)                        # glyph 36 of a 60 disc
crop = (0, 30, 360, 200)
font = ImageFont.truetype('/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-Bold.ttf', 22)
cw, ch, pad, lab = crop[2]-crop[0], crop[3]-crop[1], 14, 36
sheet = Image.new('RGB', (4*(cw+pad)+pad, lab+ch+12+cw+pad), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (name, fn) in enumerate(OPTS):
    s = shot.copy(); g = drawn(fn).resize((GL, GL), Image.LANCZOS)
    s.alpha_composite(g, (CX - GL//2, CY - GL//2))
    x = pad + i*(cw+pad)
    sheet.paste(s.crop(crop).convert('RGB'), (x, lab)); dr.text((x+4, 6), name, font=font, fill=(235, 235, 240))
    z = s.crop((CX-R-10, CY-R-10, CX+R+10, CY+R+10)).resize((cw, cw), Image.LANCZOS).convert('RGB')
    sheet.paste(z, (x, lab+ch+12))
sheet.save(f'{out}/macro_crest.png'); print('ok')
