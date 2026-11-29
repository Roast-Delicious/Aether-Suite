# Crest for the book / letter / plaque window (ItemTextFrame), user Nov 28
# 21:52: the round crest was empty. Options on the user's video frame.
# Usage: python3 -I itemtext_crest.py <frame.png> <outdir>
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
GOLD = (255, 176, 0); W, K = 255, 0

def scroll(d, n):                    # B: a rolled scroll, text lines
    d.rounded_rectangle([n*.22, n*.20, n*.78, n*.80], radius=n*.04, fill=W)
    for y in (.20, .80):
        d.ellipse([n*.14, n*(y-.07), n*.86, n*(y+.07)], fill=W)
        d.ellipse([n*.18, n*(y-.035), n*.82, n*(y+.035)], fill=K)
        d.rectangle([n*.18, n*(y-.01), n*.82, n*(y+.01)], fill=W)
    for y in (.34, .44, .54, .64):
        d.rectangle([n*.31, n*y, n*(.69 if y != .64 else .55), n*(y+.035)], fill=K)

def open_book(d, n):                 # C: an open book, pages and spine
    d.polygon([(n*.50, n*.30), (n*.12, n*.22), (n*.12, n*.76), (n*.50, n*.84)], fill=W)
    d.polygon([(n*.50, n*.30), (n*.88, n*.22), (n*.88, n*.76), (n*.50, n*.84)], fill=W)
    d.line([(n*.50, n*.30), (n*.50, n*.84)], fill=K, width=int(n*.03))
    for k in range(4):
        y = .36 + k * .1
        d.line([(n*.18, n*y), (n*.44, n*(y + .05))], fill=K, width=int(n*.025))
        d.line([(n*.56, n*(y + .05)), (n*.82, n*y)], fill=K, width=int(n*.025))

def tga_glyph(path):
    im = Image.open(path).convert('RGBA'); a = im.split()[3]
    g = Image.new('RGBA', im.size, GOLD + (0,)); g.putalpha(a); return g

def drawn(fn, size=256):
    N = size * 4; a = Image.new('L', (N, N), 0); fn(ImageDraw.Draw(a), N)
    a = a.resize((size, size), Image.LANCZOS)
    g = Image.new('RGBA', (size, size), GOLD + (0,)); g.putalpha(a); return g

OPTS = [("A  Spellbook's book", tga_glyph('/home/claude/aether-repo/AetherHub/Media/gl_book.tga')),
        ("B  Scroll", drawn(scroll)), ("C  Open book", drawn(open_book))]
shot = Image.open(src).convert('RGBA')
CX, CY, R = 55, 187, 40                        # the empty crest on the frame
crop = (0, 120, 560, 420)
font = ImageFont.truetype('/home/claude/aether-repo/AetherHub/Media/Fonts/FiraSans-Bold.ttf', 22)
cw, ch, pad, lab = crop[2]-crop[0], crop[3]-crop[1], 14, 36
sheet = Image.new('RGB', (3*(cw+pad)+pad, ch+lab+pad+260), (24, 26, 32)); dr = ImageDraw.Draw(sheet)
for i, (name, g) in enumerate(OPTS):
    s = shot.copy(); sz = int(R * 1.15)
    s.alpha_composite(g.resize((sz, sz), Image.LANCZOS), (CX - sz//2, CY - sz//2))
    x = pad + i*(cw+pad)
    sheet.paste(s.crop(crop).convert('RGB'), (x, lab)); dr.text((x+4, 6), name, font=font, fill=(235, 235, 240))
    z = s.crop((CX-R-12, CY-R-12, CX+R+12, CY+R+12)).resize((240, 240), Image.LANCZOS).convert('RGB')
    sheet.paste(z, (x, lab+ch+12))
sheet.save(f'{out}/itemtext_crest.png'); print('ok')
